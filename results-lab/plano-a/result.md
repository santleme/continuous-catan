# Plano A result (2026-12-10)

Strong agents (ValueFunctionPlayer, non-social actions only), external
fitness fine. Confirmatory seed 20261241, 36 populations/cell,
12 generations x 25 games, 21,600 games. Final-3 generations.

| Cell | Adoption | Mass >=3/4 | Keep/trades | Trades/g | Resolution | Punish/g | Mean VP |
|---|---:|---:|---:|---:|---:|---:|---:|
| No fine | 0.525 | 39% | 0.259 | 21.57 | 0.427 | 5.34 | 7.05 |
| Verified-breaker fine | 0.794 | 83% | 0.350 | 22.00 | 0.423 | 9.76 | 6.97 |

Paired contrasts (bootstrap 95% CI): adoption +26.9 pp [+11.1, +42.1];
keep/trades +9.1 pp [+5.6, +12.7]; trades/game +0.44 [-2.12, +2.97];
resolution -0.4 pp [-3.2, +2.5]; mean VP -0.08 [-0.13, -0.02].
Fines 6.31/game, payouts 6.23/game, refunds 0.08/game, net 0.
Broken promises 3.15 -> 1.26/game. VP punisher vs non-punisher:
fine cell 6.96 vs 6.94; control 7.01 vs 7.03.

Criterion (declared before running): adoption >= 0.75 AND both paired
CIs above zero. PASS on all three.

Smoke gate (seed 20261240): trades/game 22.4 control / 16.4 fine,
resolution 0.42/0.45, punish acts > 0. Substrate did not collapse,
but trades/game roughly halved vs weighted-random (~40) and
resolution fell from 0.64-0.68 to ~0.42: strong agents trade less
and promises resolve less often. Keep/trades levels are therefore
not comparable to the weighted-random headline; the paired contrast
within strong agents is the evidence.

Implementation: exact fast path for VF decide (value-equal 7,502
checks; decide-equal 1,787 calls, 0 mismatches). 18 tests pass.
Nothing published; main project untouched.
