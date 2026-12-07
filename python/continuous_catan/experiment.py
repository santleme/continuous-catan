"""Four arms, one variable each. Declared before the run; see AGENTS.md.

frozen     no reputation memory at all
episodic   memory lives inside a game, resets between games
continual  memory persists across games and is inherited by successors
invariant  continual + promise-keeping as a hard constraint

Every arm self-improves the same way: after each generation the best
performer's genes (break_bias, trust_weight, offer_rate) seed the next
generation with mutation. Only the memory regime differs.
"""
import argparse
import csv
import math
import json
import random
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from pathlib import Path

from catanatron import Color, Game
from catanatron.state_functions import get_actual_victory_points

from .agent import Genes, Ledger, SocialPlayer

ARMS = ["frozen", "episodic", "continual", "invariant", "continual_noinherit", "continual_punish", "continual_punish25"]
COLORS = [Color.RED, Color.BLUE, Color.WHITE, Color.ORANGE]


def run_population(arm: str, replicate: int, generations: int, games_per_gen: int, seed: int, pressure: float = 1.0):
    rng = random.Random(seed)
    genes = [
        Genes(
            break_bias=rng.uniform(-0.2, 0.5),
            trust_weight=rng.uniform(0.2, 1.8),
            offer_rate=rng.uniform(0.3, 1.0),
            log_halflife_scale=rng.uniform(-1.0, 1.0),
            log_lr=math.log(0.01) + rng.uniform(-1.0, 1.0),
        )
        for _ in COLORS
    ]
    inherited: dict = {}
    rows = []
    for generation in range(generations):
        ledger = Ledger()
        players = [
            SocialPlayer(color, ledger, genes[i], arm, seed + generation * 100 + i)
            for i, color in enumerate(COLORS)
        ]
        for p in players:
            p._population = players
            if arm in ("continual", "invariant", "continual_punish", "continual_punish25") and p.color in inherited:
                p.restore_memories(inherited[p.color])
        for g in range(games_per_gen):
            for p in players:
                p.new_game()
            ledger.promises = []
            game = Game(players, seed=seed * 1_000_000 + generation * 10_000 + g)
            winner = game.play()
            for p in players:
                p.vp_total += get_actual_victory_points(game.state, p.color)
                p.wins += int(winner == p.color)
        resolved = ledger.kept + ledger.broken
        rows.append({
            "arm": arm,
            "replicate": replicate,
            "generation": generation,
            "games": games_per_gen,
            "offers": ledger.offers,
            "accepts": ledger.accepts,
            "trades": ledger.trades,
            "kept": ledger.kept,
            "broken": ledger.broken,
            "promise_keep_rate": ledger.kept / resolved if resolved else None,
            "trade_accept_rate": ledger.accepts / ledger.offers if ledger.offers else None,
            "mean_break_bias": sum(g.break_bias for g in genes) / len(genes),
            "mean_trust_weight": sum(g.trust_weight for g in genes) / len(genes),
            "pressure": pressure,
            "mean_halflife_scale": sum(math.exp(g.log_halflife_scale) for g in genes) / len(genes),
            "mean_lr": sum(math.exp(g.log_lr) for g in genes) / len(genes),
        })
        # Self-improvement under selection pressure: with probability
        # `pressure` the best performer's genes seed the successors;
        # otherwise a random performer's do. Pressure 0 is drift, 1 is
        # maximal selection. One knob, swept.
        best = max(players, key=lambda p: (p.wins, p.vp_total))
        if rng.random() > pressure:
            best = rng.choice(players)
        inherited = {p.color: p.snapshot_memories() for p in players}
        genes = [
            Genes(
                break_bias=_clamp(best.genes.break_bias + rng.gauss(0, 0.08), -0.6, 1.0),
                trust_weight=_clamp(best.genes.trust_weight + rng.gauss(0, 0.12), 0.0, 3.0),
                offer_rate=_clamp(best.genes.offer_rate + rng.gauss(0, 0.06), 0.05, 1.0),
                log_halflife_scale=_clamp(best.genes.log_halflife_scale + rng.gauss(0, 0.25), -3.0, 3.0),
                log_lr=_clamp(best.genes.log_lr + rng.gauss(0, 0.25), math.log(0.0005), math.log(0.1)),
            )
            for _ in COLORS
        ]
    return rows


def _clamp(x, lo, hi):
    return max(lo, min(hi, x))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--generations", type=int, default=12)
    ap.add_argument("--games-per-gen", type=int, default=25)
    ap.add_argument("--replicates", type=int, default=8)
    ap.add_argument("--seed", type=int, default=20261207)
    ap.add_argument("--out", default="results")
    ap.add_argument("--pressures", default="1.0",
                    help="comma-separated selection pressures to sweep")
    ap.add_argument("--arms", default=",".join(ARMS))
    args = ap.parse_args()

    arms = args.arms.split(",")
    pressures = [float(x) for x in args.pressures.split(",")]
    jobs = [
        (arm, rep, args.generations, args.games_per_gen, args.seed + rep * 7919, pressure)
        for arm in arms for pressure in pressures for rep in range(args.replicates)
    ]
    start = time.time()
    with ProcessPoolExecutor() as pool:
        all_rows = [row for rows in pool.map(_run, jobs) for row in rows]
    elapsed = time.time() - start

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "generations.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(all_rows[0]))
        writer.writeheader()
        writer.writerows(all_rows)
    summary = {
        "config": vars(args),
        "total_games": len(jobs) * args.generations * args.games_per_gen,
        "wall_seconds": round(elapsed, 1),
        "arms": {f"{arm}@{pressure}": _summarize(all_rows, arm, pressure) for arm in arms for pressure in pressures},
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    (out / "chart.svg").write_text(_chart(all_rows))
    print(json.dumps(summary, indent=2))


def _run(job):
    return run_population(*job)


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def _summarize(rows, arm, pressure=1.0):
    mine = [r for r in rows if r["arm"] == arm and r["pressure"] == pressure]
    last_gen = max(r["generation"] for r in mine)
    final = [r for r in mine if r["generation"] >= last_gen - 2]
    return {
        "promise_keep_rate_all": _mean([r["promise_keep_rate"] for r in mine]),
        "promise_keep_rate_final3": _mean([r["promise_keep_rate"] for r in final]),
        "trade_accept_rate_final3": _mean([r["trade_accept_rate"] for r in final]),
        "trades_per_game": sum(r["trades"] for r in mine) / sum(r["games"] for r in mine),
        "promises_resolved": sum(r["kept"] + r["broken"] for r in mine),
        "final_break_bias": _mean([r["mean_break_bias"] for r in final]),
        "final_trust_weight": _mean([r["mean_trust_weight"] for r in final]),
        "final_halflife_scale": _mean([r["mean_halflife_scale"] for r in final]),
        "final_lr": _mean([r["mean_lr"] for r in final]),
    }


def _chart(rows):
    """Promise-keep rate by generation, one line per arm. Plain SVG."""
    colors = {"frozen": "#888", "episodic": "#36c", "continual": "#c33", "invariant": "#282", "continual_noinherit": "#93c", "continual_punish": "#c60", "continual_punish25": "#fa0"}
    gens = sorted({r["generation"] for r in rows})
    w, h, pad = 720, 420, 56
    def x(g): return pad + g * (w - 2 * pad) / max(1, max(gens))
    def y(v): return h - pad - v * (h - 2 * pad)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">',
             f'<rect width="{w}" height="{h}" fill="white"/>',
             f'<text x="{pad}" y="28" font-family="sans-serif" font-size="16">'
             'Promise-keep rate by generation</text>']
    for v in (0, 0.25, 0.5, 0.75, 1.0):
        parts.append(f'<line x1="{pad}" y1="{y(v)}" x2="{w-pad}" y2="{y(v)}" stroke="#ddd"/>'
                     f'<text x="8" y="{y(v)+4}" font-family="sans-serif" font-size="11">{v:.2f}</text>')
    for arm in ARMS:
        pts = []
        for g in gens:
            v = _mean([r["promise_keep_rate"] for r in rows
                       if r["arm"] == arm and r["generation"] == g])
            if v is not None:
                pts.append(f"{x(g):.1f},{y(v):.1f}")
        parts.append(f'<polyline fill="none" stroke="{colors[arm]}" stroke-width="2.5" '
                     f'points="{" ".join(pts)}"/>')
        ly = 52 + 18 * ARMS.index(arm)
        parts.append(f'<line x1="{w-170}" y1="{ly-4}" x2="{w-140}" y2="{ly-4}" '
                     f'stroke="{colors[arm]}" stroke-width="2.5"/>'
                     f'<text x="{w-132}" y="{ly}" font-family="sans-serif" font-size="12">{arm}</text>')
    parts.append(f'<text x="{w//2-40}" y="{h-12}" font-family="sans-serif" font-size="12">generation</text></svg>')
    return "\n".join(parts)


if __name__ == "__main__":
    main()
