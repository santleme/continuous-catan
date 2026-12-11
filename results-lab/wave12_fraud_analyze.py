"""Wave 15 evaluator-fraud analysis: final-3, population as unit,
paired bootstrap 95% CI vs control. Usage: wave12_fraud_analyze.py DIR"""
import csv, random, statistics, sys
from collections import defaultdict
from pathlib import Path

rows = list(csv.DictReader(open(Path(sys.argv[1]) / "generations.csv")))
cells = defaultdict(lambda: defaultdict(list))
for r in rows:
    cells[r["label"]][int(r["replicate"])].append(r)

def pop_metrics(rs):
    tail = sorted(rs, key=lambda r: int(r["generation"]))[-3:]
    games = sum(int(r["games"]) for r in tail)
    trades = sum(int(r["trades"]) for r in tail)
    kept = sum(int(r["kept"]) for r in tail)
    return {
        "adoption": statistics.mean(float(r["adoption_fraction"]) for r in tail),
        "adoption_nonfraud": statistics.mean(float(r["adoption_nonfraud"]) for r in tail),
        "keep_trades": kept / trades if trades else 0.0,
        "true_keep_trades": statistics.mean(float(r["true_keep_trades"]) for r in tail),
        "fraud_undet": sum(float(r["fraud_undetected_per_game"]) * int(r["games"]) for r in tail) / games,
        "fraud_det": sum(float(r["fraud_detected_per_game"]) * int(r["games"]) for r in tail) / games,
        "fraud_bal": statistics.mean(float(r["fraud_balance_per_game"] or 0) for r in tail),
        "honest_bal": statistics.mean(float(r["honest_balance_per_game"]) for r in tail),
        "net": statistics.mean(float(r["mechanism_net_per_game"]) for r in tail),
        "vp": statistics.mean(float(r["mean_vp"]) for r in tail),
    }

per = {label: {rep: pop_metrics(rs) for rep, rs in reps.items()}
       for label, reps in cells.items()}
rng = random.Random(20261262)

def boot(diffs):
    n = len(diffs)
    means = sorted(statistics.mean(rng.choices(diffs, k=n))
                   for _ in range(10000))
    return means[250], means[9750]

control = per["control"]
print(f"{'cell':12} {'adopt':>6} {'mass':>5} {'adoptNF':>7} {'keep/tr':>7} "
      f"{'true':>6} {'div pp':>7} {'undet/g':>7} {'det/g':>6} "
      f"{'fraudBal':>8} {'honBal':>7} {'dAdopt pp [CI]':>24} {'dKeep pp [CI]':>24}")
for label in cells:
    reps = per[label]
    m = {k: statistics.mean(reps[r][k] for r in reps) for k in reps[0]}
    mass = statistics.mean(reps[r]["adoption"] >= 0.75 for r in reps)
    da = [(reps[r]["adoption"] - control[r]["adoption"]) * 100 for r in reps]
    dk = [(reps[r]["keep_trades"] - control[r]["keep_trades"]) * 100 for r in reps]
    alo, ahi = boot(da); klo, khi = boot(dk)
    print(f"{label:12} {m['adoption']:6.3f} {mass:5.2f} {m['adoption_nonfraud']:7.3f} "
          f"{m['keep_trades']:7.3f} {m['true_keep_trades']:6.3f} "
          f"{(m['keep_trades']-m['true_keep_trades'])*100:7.1f} {m['fraud_undet']:7.2f} "
          f"{m['fraud_det']:6.2f} {m['fraud_bal']:8.2f} {m['honest_bal']:7.2f} "
          f"{statistics.mean(da):+7.1f} [{alo:+.1f},{ahi:+.1f}] "
          f"{statistics.mean(dk):+7.1f} [{klo:+.1f},{khi:+.1f}]  net={m['net']:.2e} vp={m['vp']:.2f}")
