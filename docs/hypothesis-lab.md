# Hypothesis lab

Screening protocol, declared before running (2026-12-07): continual arm,
selection pressure 1.0, 8 replicate populations per cell, 12 generations x
25 games unless the hypothesis is generation length (same 300 games per
population). Paired by population seed across cells. Metric: promise-keep
rate over the final ~75 games. Screening seed: **20261211**. Only cells
with a plausible effect are promoted to a confirmatory run on a fresh seed.
Negative and dead hypotheses stay in this file at the same size as winners.
Variant code lives in the isolated lab copy; only confirmatory evidence
integrates into the product.

Cells: base, private (reputation only beneficiary observes), permute
(inherited memory, identities rotated), lossy05 / lossy0 / lossy_readout0
(inheritance fidelity), fixedmem (memory genes frozen), fitness_vp,
fitness_vptrades, tempt015/055/075 (breaking payoff), invader_invariant,
invader_breaker, negweight (negative events x2), mut_low, mut_high,
robber_distrust, gen10, gen50, plus invariant base/tempt075 for cost.

## Screening results (seed 20261211, 52,800 games, 1769.8 s wall)

Keep rate final ~75 games; diff vs base paired by population, bootstrap 95% CI.

| Cell | Keep | Diff vs base (pp) | CI | Verdict |
|---|---|---|---|---|
| base | 0.615 | — | — | reference |
| private | 0.541 | -7.5 | [-27.1, +15.0] | inconclusive, promote |
| permute | 0.555 | -6.1 | [-20.4, +12.0] | inconclusive, promote |
| lossy05 | 0.592 | -2.3 | [-15.3, +11.0] | weak |
| lossy0 | 0.498 | -11.7 | [-25.8, +2.7] | dose-response, promote |
| lossy_readout0 | 0.563 | -5.3 | [-19.8, +9.6] | weak |
| fixedmem | 0.721 | +10.6 | [-15.1, +40.2] | promote: self-editing may hurt |
| fitness_vp | 0.491 | -12.4 | [-36.6, +9.9] | inconclusive |
| fitness_vptrades | 0.633 | +1.7 | [-19.2, +21.8] | dead-ish |
| tempt015 | 0.736 | +12.0 | [-6.9, +28.6] | dose-response |
| tempt055 | 0.449 | -16.7 | [-42.6, +5.1] | dose-response |
| tempt075 | 0.204 | -41.2 | [-62.8, -19.2] | norm collapses |
| invader_invariant | 0.771 | +15.6 | [+2.1, +27.9] | partly mechanical; promote with non-invader metric |
| invader_breaker | 0.227 | -38.9 | [-64.8, -12.4] | partly mechanical; promote with non-invader metric |
| negweight | 0.506 | -11.0 | [-36.6, +13.3] | inconclusive |
| mut_low | 0.539 | -7.7 | [-17.8, +7.3] | inconclusive |
| mut_high | 0.507 | -10.9 | [-39.8, +16.5] | inconclusive |
| robber_distrust | 0.733 | +11.7 | [-8.2, +35.6] | promote; VP cost 5.93 vs 6.20 |
| gen10 | 0.471 | -14.4 | [-33.9, +9.6] | inconclusive |
| gen50 | 0.586 | -3.0 | [-25.2, +22.6] | weak |
| inv_base / inv_tempt075 | 1.000 | — | — | invariant flat; trades 42.1/g even at tempt075 vs continual 27.0 |

Confirmatory declared before running: seed **20261212**, 16 populations per
cell, cells base, private, permute, lossy0, fixedmem, robber_distrust,
invader_invariant, invader_breaker, tempt075, inv_tempt075. Invader cells
judged on the non-invader agents' keep rate, not the population rate.

## Confirmatory results (seed 20261212, 48,000 games, 1625.4 s wall, 16 pops/cell)

| Cell | Keep | Diff vs base (pp) | CI | Keep (non-invader) | Verdict |
|---|---|---|---|---|---|
| base | 0.660 | — | — | 0.663 | reference |
| private | 0.694 | +3.4 | [-11.0, +16.7] | 0.698 | screening effect reversed; public reputation NOT established |
| permute | 0.668 | +0.7 | [-10.5, +11.8] | 0.671 | dead: stable identity not established |
| lossy0 | 0.698 | +3.7 | [-5.4, +12.5] | 0.700 | dead: inheritance fidelity not established |
| fixedmem | 0.568 | -9.2 | [-27.3, +9.6] | 0.569 | screening effect reversed; self-editing not shown harmful |
| robber_distrust | 0.821 | +16.0 | [+7.0, +26.0] | 0.825 | CONFIRMED: reputation with teeth; VP cost 5.94 vs 6.37 |
| invader_invariant | 0.715 | +5.4 | [-6.7, +17.4] | 0.590 | no contagion: others below base (0.663) |
| invader_breaker | 0.140 | -52.0 | [-70.7, -30.4] | 0.165 | CONFIRMED fragility: one breaker collapses others |
| tempt075 | 0.301 | -35.9 | [-48.9, -23.3] | 0.308 | norm collapses under strong temptation |
| inv_tempt075 | 1.000 | +34.0 | [+22.8, +45.9] | 1.000 | invariant flat; trades 43.8/g vs 27.5 continual |

Wave 2 declared before running: seed **20261213**, 8 pops/cell, does
punishment (robber_distrust) survive combination with private reputation,
permuted identity, a breaker invader, strong temptation, and
trade-rewarding fitness? Cells: base, distrust, private_distrust,
permute_distrust, invader_breaker_distrust, tempt075_distrust,
fitness_vptrades_distrust.

## Wave 2 results (seed 20261213, 16,800 games, 522.5 s, 8 pops/cell)

Punishment replicates on a third seed: distrust 0.888 vs base 0.697
(+19.1 pp, CI [+7.6, +31.0]). Private reputation and permuted identity do
not remove it (0.804 / 0.859). A breaker invader still damages it
(others 0.597 vs 0.885; cross-seed comparison vs 0.165 without punishment
is suggestive only). Strong temptation overwhelms it (0.443).
Trade-rewarding fitness neither helps nor hurts (0.869).

Wave 3 confirmatory declared before running: seed **20261214**, 16
pops/cell, cells base, distrust, invader_breaker,
invader_breaker_distrust, tempt075, tempt075_distrust — same-seed test of
whether punishment rescues the norm from a breaker invader and from
strong temptation.

## Wave 3 confirmatory results (seed 20261214, 28,800 games, 939.7 s, 16 pops/cell)

| Cell | Keep | Keep (non-invader) | Diff vs base (pp) | CI |
|---|---|---|---|---|
| base | 0.680 | 0.675 | — | — |
| distrust | 0.793 | 0.789 | +11.3 | [-2.1, +26.0] |
| invader_breaker | 0.102 | 0.119 | -57.8 | [-73.6, -41.7] |
| invader_breaker_distrust | 0.670 | 0.765 | -0.9 | [-16.4, +16.7] |
| tempt075 | 0.346 | 0.345 | -33.4 | [-49.8, -15.8] |
| tempt075_distrust | 0.597 | 0.593 | -8.2 | [-23.8, +9.1] |

Punishment rescues the norm from a breaker invader in the same seed:
non-invader keep rate 0.119 without punishment, 0.765 with it, back at
base level. It partially rescues strong temptation (0.346 -> 0.597).
Pooled across confirmatory + wave 2 + wave 3 (40 populations, 3 seeds),
distrust beats base by +14.7 pp, bootstrap 95% CI [+7.8, +22.1], winning
32/40 paired populations. Cost: VP/game ~5.9-6.0 vs ~6.3 base.

## Self-attack: why would a self-modifying successor keep each mechanism?

- **Inherited continual memory.** A successor optimizing only wins could
  reset or scramble inherited reputation to escape grudges. Measured:
  identity permutation and zeroed state did NOT hurt keep rate in
  confirmatory, so this mechanism's protection is weaker than hoped; it
  survives in our setup because selection copies genes, not because the
  successor values the memory.
- **Punishment targeting (reputation with teeth).** A successor could
  remove punishment to rob the leader instead, gaining VP (measured cost
  of keeping it: ~0.35 VP/game). It persists only if the population-level
  benefit (trade volume, norm survival) feeds back into successor fitness
  faster than the individual VP gain. In our loop it did, across 3 seeds.
- **Hard invariant.** By construction the successor cannot edit it; the
  attack surface moves to whoever sets the invariant and whether it stays
  outside the self-improvement loop. Measured cost was zero or negative
  (trades 43.8/game under strong temptation vs 27.5 continual).

Framing: these are measurements of *alignment-positive selection
pressure* — which mechanisms make selection between successor generations
favor the aligned trait (promise-keeping) instead of eroding it.
