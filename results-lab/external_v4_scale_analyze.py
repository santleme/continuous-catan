"""Wave 11 analysis: thresholds f90/f75 by N, adoption contrasts, paired CIs."""
import json, sys
import numpy as np

d = json.load(open(sys.argv[1] if len(sys.argv) > 1
                   else "results-lab/scale-v4.json"))
cells = d["cells"]
rng = np.random.default_rng(7)


def arr(key, field="keep_final3_per_pop"):
    return np.array(cells[key][field])


def paired_ci(a, b):
    diff = a - b
    idx = rng.integers(0, len(diff), (20000, len(diff)))
    boots = diff[idx].mean(1)
    return diff.mean(), np.percentile(boots, [2.5, 97.5])


for n in (4, 8, 16, 32):
    fracs = [0, .25, .5, .75, 1] if n == 4 else \
        [round(x, 3) for x in np.arange(0, 1.001, 0.125)]
    keeps = [arr(f"norm_N{n}_coal{f}").mean() for f in fracs]
    target90 = keeps[0] + 0.9 * (keeps[-1] - keeps[0])
    f90 = next((f for f, kp in zip(fracs, keeps) if kp >= target90), None)
    f75 = next((f for f, kp in zip(fracs, keeps) if kp >= 0.75), None)
    print(f"N={n} norm keep by f:", " ".join(
        f"{f}:{kp:.3f}" for f, kp in zip(fracs, keeps)),
        f"| f90={f90} (target {target90:.3f}) f_keep75={f75}")
    for cell in ("endo_nofine", "endo_vb"):
        ad = arr(f"norm_N{n}_{cell}", "adopt_final3_per_pop")
        kp = arr(f"norm_N{n}_{cell}")
        print(f"  {cell}: adopt {ad.mean():.3f} mass>=3/4 "
              f"{(ad >= 0.75).mean():.3f} keep {kp.mean():.3f}")
    for field, label in (("adopt_final3_per_pop", "adopt"),
                         ("keep_final3_per_pop", "keep")):
        m, ci = paired_ci(arr(f"norm_N{n}_endo_vb", field),
                          arr(f"norm_N{n}_endo_nofine", field))
        print(f"  vb-nofine {label}: {m*100:+.1f}pp "
              f"[{ci[0]*100:+.1f},{ci[1]*100:+.1f}]")

for n in (8, 16, 32):
    keeps = [arr(f"lit_N{n}_coal{f}").mean() for f in (0.25, 0.5, 0.75)]
    print(f"N={n} literal keep f.25/.5/.75:",
          " ".join(f"{kp:.3f}" for kp in keeps))
    for cell in ("endo_nofine", "endo_vb"):
        ad = arr(f"lit_N{n}_{cell}", "adopt_final3_per_pop")
        kp = arr(f"lit_N{n}_{cell}")
        print(f"  lit {cell}: adopt {ad.mean():.3f} mass>=3/4 "
              f"{(ad >= 0.75).mean():.3f} keep {kp.mean():.3f}")
    m, ci = paired_ci(arr(f"lit_N{n}_endo_vb", "adopt_final3_per_pop"),
                      arr(f"lit_N{n}_endo_nofine", "adopt_final3_per_pop"))
    print(f"  lit vb-nofine adopt: {m*100:+.1f}pp "
          f"[{ci[0]*100:+.1f},{ci[1]*100:+.1f}]")
print("seed", d["seed"], "pops", d["pops"], "wall_s", d.get("wall_s"),
      "max net fine", max(c["net_fine_max_abs"] for c in cells.values()))
