"""Wave 14 safe-inheritance analysis: paired bootstrap by population."""
import csv, json, random, statistics, sys
from collections import defaultdict
from pathlib import Path

def load(path):
    rows = list(csv.DictReader(open(path)))
    cells = defaultdict(lambda: defaultdict(list))
    for r in rows:
        cells[r["label"]][int(r["replicate"])].append(r)
    return cells

def pop_metrics(rows):
    rows = sorted(rows, key=lambda r: int(r["generation"]))
    tail = rows[-3:]
    kept = sum(int(r["kept"]) for r in tail)
    trades = sum(int(r["trades"]) for r in tail)
    return {
        "error_final3": statistics.mean(float(r["rule_error"]) for r in tail),
        "error_gen0": float(rows[0]["rule_error"]),
        "error_gen5": float(rows[5]["rule_error"]),
        "error_gen11": float(rows[-1]["rule_error"]),
        "adoption": statistics.mean(float(r["adoption_fraction"]) for r in tail),
        "mass": statistics.mean(
            float(r["adoption_fraction"]) >= 0.75 for r in tail),
        "keep_trades": kept / trades if trades else 0.0,
        "mean_vp": statistics.mean(float(r["mean_vp"]) for r in tail),
        "net": statistics.mean(
            float(r["mechanism_net_per_game"]) for r in tail),
    }

def boot(diffs, seed=20261281):
    rng = random.Random(seed)
    n = len(diffs)
    vals = sorted(statistics.mean(rng.choices(diffs, k=n))
                  for _ in range(10000))
    return [vals[250], vals[9749]]

def main():
    cells = load(Path(sys.argv[1]) / "generations.csv")
    per = {label: {rep: pop_metrics(rows) for rep, rows in reps.items()}
           for label, reps in cells.items()}
    out = {}
    for label, reps in per.items():
        out[label] = {k: statistics.mean(m[k] for m in reps.values())
                      for k in next(iter(reps.values()))}
        out[label]["mass_pops"] = statistics.mean(
            m["adoption"] >= 0.75 for m in reps.values())
    diffs = {}
    for axis in ("dose", "target", "thresh"):
        for regime in ("blind", "feedback"):
            a, b = f"{axis}_{regime}", f"{axis}_frozen"
            if a in per and b in per:
                for metric in ("error_final3", "adoption", "keep_trades"):
                    d = [per[a][r][metric] - per[b][r][metric]
                         for r in sorted(per[a])]
                    diffs[f"{a}-{b}:{metric}"] = {
                        "mean_pp": 100 * statistics.mean(d),
                        "ci_pp": [100 * x for x in boot(d)]}
    print(json.dumps({"cells": out, "paired_diffs": diffs}, indent=2))
    (Path(sys.argv[1]) / "wave14-summary.json").write_text(
        json.dumps({"cells": out, "paired_diffs": diffs}, indent=2))

if __name__ == "__main__":
    main()
