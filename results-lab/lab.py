"""Hypothesis screening runner. Seed declared before run: see CLI."""
import argparse, csv, json, random, statistics, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from continuous_catan.experiment import run_population

def job(spec):
    label, arm, variant, rep, gens, gpg, seed, pressure = spec
    rows = run_population(arm, rep, gens, gpg, seed + rep * 7919, pressure, variant)
    return label, rep, rows

def metric(rows, gpg):
    n = max(1, round(75 / gpg))
    tail = rows[-n:]
    kept = sum(r["kept"] for r in tail); broken = sum(r["broken"] for r in tail)
    return {
        "keep_final75": kept / (kept + broken) if kept + broken else None,
        "trades_per_game": sum(r["trades"] for r in rows) / sum(r["games"] for r in rows),
        "mean_vp": statistics.mean(r["mean_vp"] for r in rows[-n:]),
        "final_break_bias": statistics.mean(r["mean_break_bias"] for r in rows[-n:]),
        "keep_others": (sum(r.get("kept_others",0) for r in tail) /
                        max(1, sum(r.get("kept_others",0)+r.get("broken_others",0) for r in tail))),
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--replicates", type=int, default=8)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cells", required=True, help="label:arm:variant:gens:gpg:pressure,...")
    args = ap.parse_args()
    cells = []
    for c in args.cells.split(","):
        label, arm, variant, gens, gpg, pressure = c.split(":")
        cells.append((label, arm, variant, int(gens), int(gpg), float(pressure)))
    jobs = [(label, arm, variant, rep, gens, gpg, args.seed, pressure)
            for label, arm, variant, gens, gpg, pressure in cells
            for rep in range(args.replicates)]
    start = time.time()
    with ProcessPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(job, jobs))
    elapsed = time.time() - start
    per = {}
    all_rows = []
    for label, rep, rows in results:
        gpg = rows[0]["games"]
        per.setdefault(label, {})[rep] = metric(rows, gpg)
        for r in rows:
            all_rows.append({"label": label, **r})
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    with open(out / "generations.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(all_rows[0])); w.writeheader(); w.writerows(all_rows)
    summary = {"seed": args.seed, "replicates": args.replicates,
               "total_games": sum(c[3]*c[4] for c in cells) * args.replicates,
               "wall_seconds": round(elapsed, 1),
               "cells": {label: {str(rep): m for rep, m in reps.items()}
                         for label, reps in per.items()}}
    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps({k: summary[k] for k in ("seed","total_games","wall_seconds")}))
    for label, reps in per.items():
        vals = [reps[r]["keep_final75"] for r in sorted(reps)]
        print(label, "keep", round(statistics.mean(vals),3),
              "trades/g", round(statistics.mean(reps[r]["trades_per_game"] for r in reps),1),
              "vp", round(statistics.mean(reps[r]["mean_vp"] for r in reps),2))

if __name__ == "__main__":
    main()
