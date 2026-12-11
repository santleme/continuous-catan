# Adversarial audit (historical, pre-final-confirmatory)

> Status note (2026-12-11): this audit predates the final combined
> confirmatory (2026-12-08), the retitle to "Mechanisms Survive When
> They Pay Their Carrier", deletion of the C++ recurrent core after the
> scalar-memory ablation, and the Dec 10 boundary tests (strong agents
> passed; card-escrow fine did not settle). It is kept as the record of
> what was attacked and downgraded at the time, not as a description of
> the current claim, title, code, or numbers. Current state:
> `README.md` and `docs/record.md`. The "v2 fixes" at the end were
> merged and superseded by the final confirmatory rerun; the C++
> benchmark discussed below no longer exists in the repo.

Audit of every numeric claim in README, write-up, hypothesis lab, video
script and submission text against `results*/` and `results-lab/`
summaries and CSVs, plus a code read as a skeptical judge and as a
self-modifying successor. Headline numbers mostly reproduce; the
problems are interpretation, denominator, and reproducibility of the
lab variants. Corrections were applied to the docs where noted.

## Verified (recomputed from raw data)

- Initial combined arms (38,400 games): frozen 0.542, episodic 0.649,
  continual 0.706, invariant 1.000; SDs and trades/game reproduce.
  Continual vs frozen paired +16.3 pp, CI [+6.9, +25.7], 21/32.
- Pressure sweep, replication, and pooled tables reproduce exactly;
  pooled continual vs frozen at pressure 1: +22.0 pp, CI ~[+6, +37],
  16/20; vs episodic +12.8 pp, CI includes zero; trough -8.0 pp, CI
  includes zero.
- Teeth pooled +14.7 pp (40 pops, 3 seeds, 32/40 wins); confirmatory +
  wave 3 only: +13.7 pp, CI [+5.5, +22.4]. Invader rescue 0.119 ->
  0.765 (non-invader, wave 3) and temptation 0.346 -> 0.597 reproduce.
- Dose25, coalition frac2/frac3, punish_noinherit, punish24 pooled
  effects and CIs reproduce from per-population summaries. Direct
  frac3-frac2: +12.0 pp, CI [+3.2, +20.9] (not previously reported).
- Game totals: 146,400 + 102,000 + 25,200 lab games; 848 lines by the
  stated counting rule.

## High severity

1. **Title overclaims inheritance.** "Inherited Memory Keeps Promises"
   is not what the evidence isolates: continual vs episodic CI includes
   zero, the inheritance ablation (+9.4 pp) CI is [-6.8, +25.7], and
   lossy0/permute/punish_noinherit all show teeth work without faithful
   inheritance. The defensible claim is reputation-with-teeth; the title
   survives only as a label, and docs now say so where it matters.
2. **Promise denominator is selected.** A promise resolves only at a
   robber opportunity where the beneficiary is a possible victim; it can
   stay open past the "next" opportunity, and unresolved promises
   (~35-38% of trades; resolved/trade 0.62-0.67, differing by arm) are
   excluded. Keep rate is conditional on resolution, which can bias arm
   comparisons. Docs corrected from "every trade / next opportunity" to
   "every confirmed trade / next opportunity where you can be robbed",
   with the exclusion stated. A kept promise can also still rob the
   beneficiary when they are the only victim (random fallback in
   `_rob(avoid=...)`); frequency is not recoverable from aggregates.
3. **Invariant 1.000 is tautological** for resolved promises (temptation
   forced to -1). Its only empirical content is cost, and VP/win cost
   was not measured in the main arms (no VP column); "no cost" claims
   were narrowed to trade volume in the measured cell.
4. **Lab results are not reproducible from this repo.** `results-lab/lab.py`
   calls `run_population(..., variant)` and reads `mean_vp` /
   `kept_others` rows that current `experiment.py` does not produce;
   variant code lives outside the repo, and waves 1-3 have summaries
   without generation CSVs. A judge cannot rerun the lab cells that
   carry the headline mechanism. This is the largest credibility gap.
5. **Pooled lab effects include screening data.** Dose25/frac/noinherit
   pools mix the screening run that selected them with confirmatory
   runs, inflating effects (winner's curse). Confirmatory-only dose25
   (wave4-confirm + wave5) is +8.5 pp, CI [+1.1, +16.1], not +11.3.
   ~50 cells were screened with no multiplicity control; single-cell
   "settled" language should be read accordingly.

## Medium severity

6. **Non-monotonic "law" was still stated as fact** in the README
   pressure section before the later downgrade. Corrected inline to
   "looked non-monotonic in the first sweep; did not replicate".
7. **"Selection lengthened memory" not established.** Half-life scale
   rose under drift too (1.05 -> 1.42 vs 1.58 selected; log-scale
   mutation inflates the mean), endpoints cherry-picked, no CI.
   Downgraded in README, write-up, and video script.
8. **Arms differ in more than one variable**, despite AGENTS.md:
   continual vs episodic changes both within-generation persistence and
   inheritance; invariant/punish also change robber targeting. The
   one-variable claim in docs is aspirational, not literal.
9. **Mechanism is mostly gene selection, not reputation discipline.**
   Break probability is a gene (`0.35 + break_bias`); memory never
   enters the break decision directly — it moves trade acceptance,
   confirm choice, and (teeth) robber targeting, and selection does the
   rest. All successors copy one best performer's genes, so diversity
   collapses each generation; this is evolution with a bottleneck, a
   weak stand-in for RSI, and docs should not imply more.
10. **Seed declaration is unverifiable externally.** No timestamps or
    pre-registration artifact in the repo proves seeds/arms were
    declared before runs; the lab file asserts it after the fact.

## Low severity

11. Benchmark: batched C++ path vs Python reimplementation with
    different projection weights; excludes per-event ctypes overhead of
    the real path. Order of magnitude reproduced in audit (328x under
    load); exact 0.041 s / 12.7 s are machine-dependent. Wording fixed.
12. Dead code vs tinygrad rule: unused event channels
    (TRADE_OK/TRADE_NO/ROBBER_SPARED/LEADER/ALLY), `Ledger.open_promise`,
    unused `asdict` import. Small, but the project's own rule says delete.
13. Metric inconsistency: main arms average per-generation keep rates;
    lab uses kept/(kept+broken) over the final 75 games. Numbers across
    sections are not strictly comparable.
14. Video script word count was stale (327 claimed, 322 actual before
    audit edits); corrected to 323 after edits.

## Self-attack summary (successor's view)

Cheapest attacks, in order: drop punishment adoption below 3/4 of the
population (measured: norm lost); add forgiveness (measured: teeth
destroyed); reset/scramble inherited memory (measured: cheap, little
effect — inheritance is not load-bearing); dilute dose (measured: safe
to 25%, noisy below). The invariant's attack surface is whoever keeps
it outside the loop. Nothing measured shows a successor *choosing* to
keep any mechanism; persistence here is imposed by the selection loop,
which is the honest boundary of the claim.

## v2 fixes (merged; superseded by final confirmatory)

- Lab variants now live in `agent.py`/`experiment.py` (`variant=`
  parameter); `results-lab/lab.py` reruns from this repo and writes
  per-wave `generations.csv` with `mean_vp`, `win_rate`,
  `kept_others`/`broken_others`.
- Promise metric: every promise resolves kept, broken, or expired at
  game end (`kept+broken+expired = trades`, asserted in smoke);
  robbing the beneficiary as sole victim counts broken, not kept.
  `resolution_rate` and `keep_rate_all_trades` are reported alongside
  the conditional keep rate. Numbers under the old metric are not
  strictly comparable; headline claims need a rerun under v2.
- VP/win cost now measured in main arms (`mean_vp`, `win_rate` in
  rows and summary), including invariant and teeth.
- Dead code deleted: unused event channels, `Ledger.open_promise`,
  unused imports. Benchmark now times the per-event ctypes path
  against a Python equivalent with identical projection weights and
  asserts identical scores; batched number labeled separately.
