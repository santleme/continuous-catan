"""Wave 10 heterogeneity/invasion analysis. Usage: wave10_het_analyze.py DIR"""
import csv, json, random, statistics, sys
from collections import defaultdict
from pathlib import Path

rows = list(csv.DictReader(open(Path(sys.argv[1]) / "generations.csv")))
cells = defaultdict(lambda: defaultdict(list))
for r in rows:
    cells[r["label"]][int(r["replicate"])].append(r)

def pop_metrics(rs):
    rs = sorted(rs, key=lambda r: int(r["generation"]))
    def window(gens):
        w = [r for r in rs if int(r["generation"]) in gens]
        trades = sum(float(r["trades"]) for r in w)
        return {
            "adoption": statistics.mean(float(r["adoption_fraction"]) for r in w),
            "keep_trades": sum(float(r["kept"]) for r in w) / trades,
            "trades_per_game": trades / sum(float(r["games"]) for r in w),
            "vp": statistics.mean(float(r["mean_vp"]) for r in w),
            "net": statistics.mean(float(r["mechanism_net_per_game"]) for r in w),
        }
    m = window({9, 10, 11})
    pre = window({5, 6, 7})
    m["adopt_pre"], m["keep_pre"] = pre["adoption"], pre["keep_trades"]
    m["adopt_drop"] = m["adoption"] - pre["adoption"]
    m["keep_drop"] = m["keep_trades"] - pre["keep_trades"]
    return m

per = {label: {rep: pop_metrics(rs) for rep, rs in reps.items()}
       for label, reps in cells.items()}

def boot(diffs, seed=7, n=20000):
    rng = random.Random(seed)
    means = sorted(statistics.mean(rng.choices(diffs, k=len(diffs)))
                   for _ in range(n))
    return [means[int(0.025 * n)], means[int(0.975 * n)]]

out = {}
for label, reps in per.items():
    vals = [reps[r] for r in sorted(reps)]
    entry = {k: statistics.mean(v[k] for v in vals)
             for k in ("adoption", "keep_trades", "trades_per_game", "vp",
                       "net", "adopt_pre", "keep_pre", "adopt_drop",
                       "keep_drop")}
    entry["mass_ge_3_4"] = statistics.mean(v["adoption"] >= 0.75 for v in vals)
    entry["adopt_dist"] = sorted(round(v["adoption"], 3) for v in vals)
    if label != "control":
        for k in ("adoption", "keep_trades"):
            diffs = [reps[r][k] - per["control"][r][k] for r in sorted(reps)]
            entry[f"diff_{k}_pp"] = 100 * statistics.mean(diffs)
            entry[f"diff_{k}_ci_pp"] = [100 * x for x in boot(diffs)]
    out[label] = entry
print(json.dumps(out, indent=2))
