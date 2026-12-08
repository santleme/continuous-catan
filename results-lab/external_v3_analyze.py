"""Paired bootstrap analysis of results-lab/external-v3.json (pre-registered contrasts)."""
import json
import numpy as np

d = json.load(open("results-lab/external-v3.json"))
rng = np.random.default_rng(20261235)


def contrast(cell_a, cell_b, key):
    a = np.array(d["cells"][cell_a][key]); b = np.array(d["cells"][cell_b][key])
    diff = a - b
    boots = diff[rng.integers(0, len(diff), (10000, len(diff)))].mean(1)
    lo, hi = np.percentile(boots, [2.5, 97.5])
    print(f"{cell_a}-{cell_b} {key}: {diff.mean()*100:+.1f}pp "
          f"[{lo*100:+.1f},{hi*100:+.1f}]  ({a.mean():.3f} vs {b.mean():.3f})")


for c in d["cells"]:
    r = d["cells"][c]
    print(c, "keep", round(float(np.mean(r["keep_final3_per_pop"])), 3),
          "adopt", round(float(np.mean(r["adopt_final3_per_pop"])), 3),
          "keep_by_gen", [round(x, 3) for x in r["keep_by_gen"]],
          "adopt_by_gen", [round(x, 3) for x in r["adopt_by_gen"]],
          "net_fine_max", r["net_fine_max_abs"])
contrast("coal3", "noteeth", "keep_final3_per_pop")
contrast("coal3", "coal2", "keep_final3_per_pop")
contrast("coal2", "noteeth", "keep_final3_per_pop")
contrast("endo_vb", "endo_nofine", "adopt_final3_per_pop")
contrast("endo_vb", "endo_benef", "adopt_final3_per_pop")
contrast("endo_vb", "endo_nofine", "keep_final3_per_pop")
contrast("endo_vb", "endo_benef", "keep_final3_per_pop")
