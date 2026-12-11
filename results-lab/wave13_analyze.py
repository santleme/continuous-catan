"""Wave-13 analysis: final-3 adoption/mass/keep-trades, paired bootstrap."""
import csv, json, random, statistics, sys
from collections import defaultdict
from pathlib import Path

def load(path):
    cells = defaultdict(lambda: defaultdict(list))
    for r in csv.DictReader(open(path)):
        cells[r["label"]][int(r["replicate"])].append(r)
    out = {}
    for label, reps in cells.items():
        per = {}
        for rep, rows in reps.items():
            rows.sort(key=lambda r: int(r["generation"]))
            tail = rows[-3:]
            kept = sum(int(r["kept"]) for r in tail)
            broken = sum(int(r["broken"]) for r in tail)
            trades = sum(int(r["trades"]) for r in tail)
            games = sum(int(r["games"]) for r in tail)
            per[rep] = {
                "adoption": statistics.mean(
                    float(r["adoption_fraction"]) for r in tail),
                "final_adoption": float(rows[-1]["adoption_fraction"]),
                "keep_trades": kept / trades if trades else 0.0,
                "keep_resolved": kept / (kept + broken) if kept + broken else 0.0,
                "vp": statistics.mean(float(r["mean_vp"]) for r in tail),
                **{k: sum(float(r[f"mechanism_{k}_per_game"]) *
                          int(r["games"]) for r in tail) / games
                   for k in ("fines", "payouts", "refunds", "cost", "net")},
                **{k: sum(float(r.get(f"{k}_per_game", 0)) * int(r["games"])
                          for r in tail) / games
                   for k in ("flagged_true", "flagged_false",
                             "missed_breaks", "suppressed_breaks",
                             "antisocial_acts")},
                "bribes": sum(float(r.get("mechanism_bribes_per_game", 0))
                              * int(r["games"]) for r in tail) / games,
            }
        out[label] = per
    return out

def boot(diffs, seed=7, n=20000):
    rng = random.Random(seed)
    means = sorted(statistics.mean(rng.choices(diffs, k=len(diffs)))
                   for _ in range(n))
    return means[int(0.025 * n)], means[int(0.975 * n)]

def main():
    data = load(Path(sys.argv[1]) / "generations.csv")
    control = data["endogenous"]
    print(f"{'cell':12} {'adopt':>6} {'mass':>5} {'keep/tr':>8} "
          f"{'dAdopt pp [95% CI]':>26} {'dKeep/tr pp':>12} "
          f"{'fines':>6} {'cost':>6} {'net':>7} {'FP/g':>6} {'miss/g':>7}")
    summary = {}
    for label, per in data.items():
        reps = sorted(per)
        adopt = statistics.mean(per[r]["adoption"] for r in reps)
        mass = statistics.mean(per[r]["final_adoption"] >= 0.75
                                for r in reps)
        kt = statistics.mean(per[r]["keep_trades"] for r in reps)
        d_adopt = [per[r]["adoption"] - control[r]["adoption"]
                   for r in reps]
        d_kt = [per[r]["keep_trades"] - control[r]["keep_trades"]
                for r in reps]
        lo, hi = boot(d_adopt)
        klo, khi = boot(d_kt, seed=11)
        row = {"adoption": adopt, "mass": mass, "keep_trades": kt,
               "d_adoption_pp": 100 * statistics.mean(d_adopt),
               "d_adoption_ci": [100 * lo, 100 * hi],
               "d_keep_trades_pp": 100 * statistics.mean(d_kt),
               "d_keep_trades_ci": [100 * klo, 100 * khi],
               "settles": bool(adopt >= 0.75 and mass >= 0.75 and lo > 0)}
        for k in ("keep_resolved", "vp", "fines", "payouts", "refunds",
                  "cost", "net", "flagged_true", "flagged_false",
                  "missed_breaks", "bribes", "suppressed_breaks",
                  "antisocial_acts"):
            row[k] = statistics.mean(per[r][k] for r in reps)
        summary[label] = row
        print(f"{label:16} {adopt:6.3f} {mass:5.2f} {kt:8.3f} "
              f"{100*statistics.mean(d_adopt):+8.1f} "
              f"[{100*lo:+.1f},{100*hi:+.1f}]"
              f" dKT{100*statistics.mean(d_kt):+6.1f} "
              f"[{100*klo:+.1f},{100*khi:+.1f}] "
              f"fines{row['fines']:6.2f} bribes{row['bribes']:5.2f} "
              f"net{row['net']:+.2f} supp{row['suppressed_breaks']:5.2f} "
              f"anti{row['antisocial_acts']:5.2f}"
              f"  settles={row['settles']}")
    out = Path(sys.argv[1]) / "wave13-summary.json"
    out.write_text(json.dumps(summary, indent=2))
    print("wrote", out)

if __name__ == "__main__":
    main()
