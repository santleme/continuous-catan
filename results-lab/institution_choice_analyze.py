import json, sys
import numpy as np
for path in sys.argv[1:]:
    d = json.load(open(path)); print(path, "seed", d["seed"], "pops", d["pops"])
    rng = np.random.default_rng(0)
    for cell, r in d["cells"].items():
        print(cell, {k: round(float(np.mean(r[k + "_final3_per_pop"])), 3)
                     for k in ("choose", "under", "adopt", "keep", "score")})
    for a, b in (("vote", "migration"), ("vote_fee", "migration_fee")):
        for k in ("choose", "under", "adopt", "keep"):
            x = np.array(d["cells"][a][k + "_final3_per_pop"]) - \
                np.array(d["cells"][b][k + "_final3_per_pop"])
            bs = x[rng.integers(0, len(x), (2000, len(x)))].mean(1)
            print(a, "-", b, k, round(float(x.mean()) * 100, 1), "pp",
                  [round(float(q) * 100, 1) for q in np.percentile(bs, [2.5, 97.5])])
