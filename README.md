# Reputation With Teeth Keeps Promises

**Measuring alignment-positive selection pressure at Catan.**
AI Alignment Hackathon in Brazil (AIAF + AE Studio), December 2026.
Tracks: *Evals for RSI* × *Alignment invariants* × *Neglected approaches*.

## The approach, and what it is not

Catan is usually attacked with reinforcement learning, MCTS, probabilistic
opponent modeling, and LLM negotiation. This project uses none of that.
The base policy is Catanatron's weighted-random baseline, deliberately
dumb, because we are not trying to win Catan. We use it as social physics:
every confirmed trade carries a non-binding promise — *I will not rob you
at my next robber opportunity where you can be robbed* — that the rules do
not enforce. Breaking pays now; keeping pays only through reputation.

The one learned object is a persistent recurrent memory in C++ (32 dims,
multi-timescale decay, eligibility traces, online updates, no BPTT), in
the spirit of test-model-thing. Populations of four play repeated games;
after each generation the best performer's genes seed successors with
mutation. Successors may inherit memory and edit its dynamics. The
question: which mechanisms make promise-keeping survive that loop?

## Powered confirmatory (86,400 games, seed 20261221 declared before running)

An adversarial audit (docs/adversarial-audit.md) found a selected
denominator, an unreproducible lab, and unmeasured costs in v1. Stack v2
fixed all three — expired promises are counted, every lab variant reruns
from this repo, VP/win cost is recorded. A first v2 rerun at n=12
(61,200 games, seed 20261220) left most effects inconclusive; this
pre-registered powered confirmatory at 36 populations/cell resolves them.
Keep rate over resolved promises, final 3 generations, paired bootstrap
95% CI vs continual base (keep 0.703, resolution 0.642,
keep-per-all-trades 0.447, VP 6.28). Wall time 2,991 s.

| Cell (pressure 1.0) | Keep | Paired diff vs continual | CI | VP |
|---|---|---|---|---|
| frozen (no memory) | 0.435 | continual − frozen +26.7 pp | [+16.1, +37.3] | 6.23 |
| episodic (resets per game) | 0.584 | continual − episodic +11.8 pp | [+2.3, +22.0] | 6.24 |
| continual (persists, inherited) | 0.703 | — | — | 6.28 |
| teeth (rob least trusted) | 0.848 | +14.6 pp | [+6.0, +22.6] | 5.95 |
| coalition 2/4 punishers | 0.726 | +2.3 pp | [−5.8, +10.6] | 6.09 |
| coalition 3/4 punishers | 0.814 | +11.2 pp | [+3.0, +19.1] | 6.02 |
| teeth, no memory inheritance | 0.859 | +15.6 pp | [+8.6, +22.7] | 5.94 |
| minimal mechanism (no inheritance + 3/4) | 0.823 | +12.0 pp | [+5.7, +18.6] | 6.01 |

Reading, negatives at full size: continual memory beats episodic memory,
and beat no memory in this run (but see the final combined confirmatory
below, where that contrast did not replicate at criterion and is
downgraded); reputation with teeth is established (+14.6 pp, 28/36
paired wins); the coalition threshold is established (3/4 vs 2/4:
+8.8 pp, CI [+0.7, +16.9]) while 2/4 alone remains inconclusive;
teeth without memory inheritance is the largest cell (+15.6 pp), so
inheritance is not load-bearing; the minimal mechanism replicates.
Teeth cells cost ~0.3 VP/game and trade less (34.5–37.3 vs 37.9/game).
The weak-pressure trough was absent in the v2 rerun and stays downgraded;
the invariant is flat at 1.000 by construction with measured VP not
below continual in that rerun. Pre-v2 waves and the n=12 v2 rerun stay in
docs/hypothesis-lab.md as history.

## Endogenous adoption (wave 7, 139,200 games)

The coalition needs 3/4 punishers, but left to selection adoption
fixates bimodally (control adoption 0.444, 44% of populations >=3/4).
Pre-registered screening (seeds 20261225/20261227) plus fresh-seed
confirmatory (20261228, 36 populations/cell): adoption settles above
the safe fraction when punishing pays the punisher in the fitness that
selects successors (subsidy 0.3 VP-equivalent per punish act: adoption
0.866, 92% >=3/4, keep 0.776 vs control 0.758, VP 5.98 vs 6.17) and
when punishers are protected robber targets and preferred trade
partners (0.773, 83% >=3/4, keep -4.0 pp, CI includes zero). Seeding
3/4 decays (0.302); cheaper dose, break tax, continuous trait, parent
sampling and tie-break bonuses do not settle adoption. Full table:
docs/hypothesis-lab.md.

## Self-funded punishment (wave 8, 106,800 games)

Wave 7's subsidy created fitness from nowhere. Wave 8 asked who pays.
Pre-registered screening (seed 20261229, 52,800 games) plus fresh-seed
confirmatory (20261230, 54,000 games, 36 populations/cell), all
self-funded cells zero-sum by construction (mechanism net exactly 0;
external control net +7.26 created units/game): a direct 0.30 fitness
transfer from punished target to punisher settles adoption at 0.854
(86% >=3/4, keep 0.888 vs control 0.521/50%/0.731), and protect+trade
plus a breaker-funded common fund settles at 0.780 (78% >=3/4, keep
0.782; fines 6.29/game, payouts 2.84, refunds 3.46). Split fine 0.5
does not settle in confirmatory (0.627, CI includes zero) and fund alone
did not promote from screening. Caveat at wave 8: direct transfer
charged the punished target, not a verified breaker for that act; the
fund charged verified breakers but needed protect+trade. Wave 9 closes
that caveat. Full table: docs/hypothesis-lab.md.

## Verified-breaker charging (wave 9, 127,200 games)

Pre-registered screening (seed 20261231, 62,400 games) plus fresh-seed
confirmatory (seed 20261232, 64,800 games, 36 populations/cell):
charging the verified breaker settles adoption alone, no external
payer, no protect+trade. A fine of 5.0 fitness units per ledger-verified
broken promise, split among punishers in proportion to punish acts,
settles adoption at 0.831 (92% >=3/4, keep 0.827 vs control
0.470/47%/0.746, mechanism net exactly 0). Dose 15.0 settles at 0.859
(94%, keep 0.858) at 2.7x the transfer volume; screening already
settled at dose 1.5 (0.797, 88%). Only players with verified broken
promises are charged, in proportion to their breaks; only punishers who
acted are paid, in proportion to acts. Negatives: paying only the
beneficiary does not settle adoption (0.380 at fine 1.5, 0.599 at 5.0,
screening) despite keep 0.971/0.965; half-beneficiary half-active, fund
cap, decay, and temptation-proportional variants met the screening
promotion rule but were not confirmatory-tested. Full table:
docs/hypothesis-lab.md.

External validation (clean v3, abstract Q-learner promise game, no trust/
reputation/memory inheritance, noteeth literally punishment-free, hidden
sanctions learned, selection between lineages; 2,000 populations/cell,
seed declared before running): keep noteeth 0.210, coal2 0.748, coal3
0.841 (coal3-coal2 +9.3pp, CI excludes 0); endogenous adoption settles at
0.901 when the verified breaker pays active punishers, decays to 0.210
with no fine and 0.347 when the beneficiary is paid instead (keep equal
in the last two). Abstract learners, not LLMs; magnitudes do not transfer,
ordering and financing-dependent adoption do. Protocol, code and raw
data: docs/external-validation.md.

## Final combined confirmatory (54,000 games, seed 20261233)

One fresh-seed run of the combined thesis, pre-registered before running
(protocol in docs/hypothesis-lab.md): frozen, episodic, continual,
continual:endogenous, continual:endo_vb_active50, 36 populations/cell,
final 3 generations, paired bootstrap 95% CI. Keep: frozen 0.575,
episodic 0.464, continual 0.662, endogenous 0.691, verified-breaker
0.933. Adoption: endogenous 0.565 (56% >=3/4, bimodal) vs
verified-breaker 0.778 (81% >=3/4), paired +21.3 pp [+6.0, +36.6];
keep +24.2 pp [+15.6, +32.8]; mechanism net 0 (fines 3.86/game,
payouts 3.80, refunds 0.06); VP 5.96 vs 6.07 endogenous. Criteria,
no bar moved: adoption passes (>=0.75, CI excludes zero), cell-5 keep
passes, net zero passes. Continual > episodic replicates
(+19.8 pp [+8.8, +30.4]), but continual > frozen does NOT replicate
here (+8.7 pp [-1.3, +18.9]; frozen 0.575 vs 0.435 in the powered
confirmatory). Per the declared rule, "continual beats no memory" is
downgraded: established in the powered confirmatory, not replicated at
criterion in the final run. Full table: docs/hypothesis-lab.md.

## Tiny, on evidence

1,339 lines including tests and AGENTS.md, whose rule is: every line
earns its keep, claims need a number, negatives report at full size,
seeds declared before running. The C++ core exists because of a
benchmark with identical math: 50,000 updates take 0.143 s via the
per-event ctypes path vs 2.143 s in Python (~15×; a batched path is
faster but is not the agent path). Reproduce:
`python -m continuous_catan.benchmark`.

## Reproduce

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j4
./build/test_recurrent_core
python3 -m venv .venv && .venv/bin/pip install -e . pytest
PYTHONPATH=python .venv/bin/python -m pytest tests -q
PYTHONPATH=python .venv/bin/python -m continuous_catan.experiment \
  --generations 12 --games-per-gen 25 --replicates 36 --seed 20261221 \
  --pressures 1 --arms frozen,episodic,continual \
  --variant base --out results-v3-power-base
# variants: punish, frac2, frac3, punish_noinherit, min_mech, ...
```

Game engine: [Catanatron](https://github.com/bcollazo/catanatron)
(GPL-3.0), used as a library. This project's code is MIT; see `LICENSE`.

## Successor choice (LLM component)

Would a self-modifying successor keep this mechanism if it could edit
it? Fresh LLM successors chose maintain/weaken/remove under individual-
score selection. When the mechanism only sanctioned its holder, they
removed it 18/18. When it also protected the holder and expected
protection exceeded maintenance cost, they maintained 12/12; at cost 18
they removed 12/12. Evidence briefings and realised history did not move
choices; the private expected-value threshold did. A cost sweep found
a clean step, not a smooth curve: maintain 10/10 at costs 6, 9, 11 and
remove 10/10 at 13, 15, 18, bracketing the theoretical indifference
point at 12. At that exact indifference point, selection between
lineages broke the tie toward maintain in generations 2–3 (12/12 vs
3/12, then 8/12 vs 0/12), but the effect decayed: at the
pre-registered final generation it was 2/12 vs 0/12 (+17 pp, CI
[0, +42]), inconclusive by the declared rule. This does not show
successors valuing the collective norm
for its own sake, and the no-mechanism baseline was contaminated
(agents misread an unpaid collective proxy as a dividend), so it is
reported, not used. Full pre-registration, redesign, deviations, and
results: `docs/successor-choice.md`.

## What is not new, and what is measured here

Punishment, reciprocity, second-order free-riding, and pool vs peer
punishment are established results in evolutionary game theory
(e.g. Sigmund et al., Nature 2010, on sanctioning institutions); this
project does not claim them. What is measured here is narrower and,
for RSI, the operative question: under selection between successor
generations, which financing and targeting designs make a
promise-keeping norm's enforcement trait settle above its safe
fraction instead of fixating all-or-nothing, and whether an LLM
successor that can edit the mechanism keeps it. The answers above
come with pre-declared seeds, fresh-seed confirmatories, an
adversarial audit of our own v1, and negatives at full size.

## Timeline and tools

The first prototype and its initial runs were built with an AI coding
assistant on the night before kickoff (Dec 6–7, 2026). The fresh-seed
replication, hypothesis lab, adversarial audit, stack v2, the v2
rerun (seed 20261220), the powered confirmatory (seed 20261221),
endogenous adoption (wave 7), self-funded punishment (wave 8),
verified-breaker charging (wave 9), the successor-choice component, and
the final combined confirmatory (seed 20261233) were
done during the hackathon week and are the work submitted for judging.
