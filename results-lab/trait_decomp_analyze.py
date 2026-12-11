"""Wave 12 analysis: Price-style trait-selection decomposition.

Abstract: results-lab/trait-decomp-abstract.json (seed 20261252).
Catan: results-lab/wave12-trait-decomp/generations.csv (seed 20261253).
Cumulative components sum transitions gen 0->11 (11 transitions);
population bootstrap 95% CIs. Identity Delta p = sum(components)
checked per population.
"""
import csv, json
from collections import defaultdict
import numpy as np

rng = np.random.default_rng(20261254)


def boot(x):
    x = np.asarray(x, float)
    idx = rng.integers(0, len(x), (4000, len(x)))
    m = x[idx].mean(1)
    return float(x.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def report(name, comps, delta):
    # comps: dict name -> (pops, transitions); delta: (pops, transitions)
    print(f"\n== {name} ==")
    resid = np.abs(sum(comps.values()) - delta).max()
    print(f"identity max |resid| = {resid:.2e}")
    cum = {k: v.sum(1) for k, v in comps.items()}
    d = delta.sum(1)
    for k, v in cum.items():
        m, lo, hi = boot(v)
        print(f"cum {k:14s} {m:+.3f} [{lo:+.3f},{hi:+.3f}]  "
              f"per-gen {m/11:+.4f}  var-share {v.var()/d.var():.2f}")
    m, lo, hi = boot(d)
    print(f"cum {'delta':14s} {m:+.3f} [{lo:+.3f},{hi:+.3f}]  var {d.var():.3f}")
    return cum, d


def abstract():
    data = json.load(open("results-lab/trait-decomp-abstract.json"))
    print(f"abstract seed {data['seed']} pops {data['pops']}")
    for cell, c in data["cells"].items():
        comps = {k: np.array(c[k])[:, :11]
                 for k in ("payoff", "drift", "transmission")}
        delta = np.array(c["delta"])[:, :11]
        report(cell, comps, delta)
        gap = np.array(c["gap"])[:, :11]
        p = np.array(c["p"])[:, :11]
        interior = (p > 0) & (p < 1)
        print(f"reinforcement gap (interior gens) mean {gap[interior].mean():+.2f} "
              f"score units; frac interior {interior.mean():.2f}; "
              f"adopt final3 {np.mean(c['adopt_final3_per_pop']):.3f}")


def catan():
    rows = list(csv.DictReader(
        open("results-lab/wave12-trait-decomp/generations.csv")))
    by = defaultdict(list)
    for r in rows:
        by[(r["label"], int(r["replicate"]))].append(r)
    cells = defaultdict(lambda: defaultdict(list))
    for (label, _rep), rs in sorted(by.items()):
        rs.sort(key=lambda r: int(r["generation"]))
        for t in range(11):
            p = float(rs[t]["adoption_fraction"])
            p_next = float(rs[t + 1]["adoption_fraction"])
            z = int(rs[t]["parent_punisher"])
            z_nt = int(rs[t]["winner_no_transfer_punisher"])
            trans = 0.1 - 0.2 * z
            drift = p_next - (0.1 + 0.8 * z)
            if label == "vb_neutral":
                # random parent: selection term is drift, payoff = 0
                cells[label]["payoff"].append(0.0)
                cells[label]["drift"].append((z - p) + drift)
            else:
                cells[label]["game_payoff"].append(z_nt - p)
                cells[label]["transfer_payoff"].append(z - z_nt)
                cells[label]["drift"].append(drift)
            cells[label]["transmission"].append(trans)
            cells[label]["delta"].append(p_next - p)
            cells[label]["rep"].append(_rep)
    for label, c in cells.items():
        reps = sorted(set(c["rep"]))
        comps = {}
        for k in c:
            if k in ("delta", "rep"):
                continue
            arr = np.array(c[k]).reshape(len(reps), 11)
            comps[k] = arr
        delta = np.array(c["delta"]).reshape(len(reps), 11)
        report(f"catan {label}", comps, delta)
        if "game_payoff" in comps:
            tot = comps["game_payoff"] + comps["transfer_payoff"]
            m, lo, hi = boot(tot.sum(1))
            print(f"cum {'payoff_total':14s} {m:+.3f} [{lo:+.3f},{hi:+.3f}]")


if __name__ == "__main__":
    abstract()
    import os
    if os.path.exists("results-lab/wave12-trait-decomp/generations.csv"):
        catan()
    else:
        print("\ncatan arm: no output (abandoned under contention, see lab)")
