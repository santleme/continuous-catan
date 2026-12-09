# Reputation With Teeth Keeps Promises

**A mechanism survives self-improvement when it pays its carrier: fining
the verified promise-breaker to pay the punishers who acted settles
endogenous adoption above the safe three-quarter fraction, zero-sum.**

Measuring alignment-positive selection pressure at Catan.
AI Alignment Hackathon in Brazil (AIAF + AE Studio), December 2026.
Tracks: *Evals for RSI* × *Alignment invariants* × *Neglected approaches*.

## Setup

No RL, MCTS, or LLM negotiation: Catanatron's weighted-random baseline is
the social physics, deliberately dumb. Every confirmed trade carries a
non-binding promise — *I will not rob you at my next robber opportunity
where you can be robbed* — that the rules do not enforce. Breaking pays
now; keeping pays only through reputation. Populations of four play
repeated games; each generation, the best performer's genes seed
successors with mutation. Seeds and arms are declared before every run;
screening promotes only to fresh-seed confirmatory runs. Headline metric is **keep/trades**: kept promises per confirmed trade,
expired promises in the denominator. Method note: resolution (kept or
broken over trades) is ~64% — 0.642 powered continual, 0.681 final
verified-breaker cell; keep over resolved promises stays in the lab
record (`docs/hypothesis-lab.md`).

## Main result

Final combined confirmatory (54,000 games, seed 20261233 declared before
running, 36 populations/cell, final 3 generations): verified-breaker
charging settles endogenous adoption at **0.778** (81% of populations
>=3/4 punishers) vs 0.565 (56%, bimodal) without the fine — paired
+21.3 pp [+6.0, +36.6] — with keep/trades 0.628 vs 0.447 (+18.2 pp
[+13.0, +23.6]) and mechanism net exactly 0. Wave 9's confirmatory
(64,800 games, seed 20261232) found the same design alone: adoption
0.831, 92% >=3/4, keep/trades 0.537 vs control 0.474. Only ledger-verified
breakers are charged, in proportion to their breaks; only punishers who
acted are paid, in proportion to acts. No external payer, no charge on
the merely unpopular.

![Punisher adoption by generation in the final confirmatory](docs/assets/adoption-settles.svg)

*Figure: punisher adoption by generation (36 populations/cell, faint
lines are populations). Final-3 mean adoption: no-fine control 0.565 vs
verified-breaker 0.778; dashed line is the safe fraction 3/4.*

![Replay of one settling population](docs/assets/population-replay.gif)

*Replay: one illustrative population (replicate 15, final-3 adoption
0.750 vs cell 0.778) settling over 12 generations — verified breaks fall
13.76 → 1.08/game, the fine flowing breaker → punishers falls
68.8 → 5.4/game with payouts = fines (net 0), and keep/trades rises
0.233 → 0.696. Frame board:
`docs/assets/population-replay-board.png`; video:
`docs/assets/population-replay.mp4`; regenerate with
`python3 results-lab/replay_visual.py`.*

## How we got there

- Teeth and threshold: robbing the least trusted adds +9.5 pp
  keep/trades [+4.5, +14.2]; 3/4 punishers is established (+7.0 pp
  [+2.1, +12.0]), 2/4 is inconclusive (+2.1 pp [-2.5, +6.9]) —
  powered confirmatory,
  86,400 games, seed 20261221.
- Adoption is the fragile point: left to selection it fixates
  all-or-nothing (0.444–0.565, bimodal); seeding 3/4 decays.
- Financing is the fix, in order: an external subsidy settles adoption
  but creates fitness from nowhere; self-funded transfers settle it
  zero-sum; charging the verified breaker settles it alone. Paying only
  the beneficiary does not settle adoption, despite the highest
  resolved keep in screening.

Full wave-by-wave record, including every dead hypothesis:
`docs/hypothesis-lab.md`. Lethal questions, two lines each:
`docs/judge-qa.md`.

## Supporting components (one line each)

- Memory: continual reputation beats episodic (+13.1 pp keep/trades
  [+6.8, +19.4] in the final run); inheritance is not load-bearing
  (teeth without it: +9.5 pp keep/trades [+5.5, +13.8] powered).
- Successor choice: LLM successors kept a mechanism only when expected
  protection beat maintenance cost (step between cost 11 and 13,
  indifference at 12), removed a purely self-sanctioning one 18/18, and
  under undisclosed payoffs inferred the sign from noisy history alone
  (maintain 10/10 hidden low cost vs 0/10 high; shuffled history
  collapsed choice), and delete the fining rule itself when it is
  net-negative for its carrier (remove 10/10 high cost, maintain
  10/10 low), and choose keep-selection only where it pays their
  continuation (keep 10/10 low cost, individual 10/10 high)
  (`docs/successor-choice.md`).
- External validation: in a clean abstract promise game, coal3 > coal2 >
  no teeth and breaker-pays-punishers settles adoption at 0.901 vs 0.210
  with no fine; scaled to N=8/16/32 under per-capita enforcement
  opportunities the safe fraction stays within one grid step of 3/4
  (f90 0.75-0.875) and adoption still settles (0.875-0.905), while
  literal every-punisher-sanctions scaling collapses both
  (`docs/external-validation.md`).
- Heterogeneity/invasion (confirmatory, 36,000 games, seed 20261241,
  24 pops/cell): one fixed never-punisher caps adoption at 0.649
  (38% >=3/4) and never+zealot at 0.615 (42%), but keep/trades does
  not fall (+1.3/+1.0 pp vs control, CIs include 0); one zealot
  raises adoption to 0.878; a rotating always-breaking migrant from
  generation 8 breaks both (adoption 0.861 -> 0.663, keep/trades
  -8.3 pp [-11.2,-5.9] vs control).

- Institution choice (abstract substrate, N=32, confirmatory seed
  20261262, 2,000 replicates/cell): binding majority vote sustains
  institution coverage where free migration does not (56.6% living
  under the fine vs 40.1%, keep +9.7 pp [+7.8,+11.5]), but neither
  regime meets the declared sustain criterion — punisher adoption
  collapses to 0.27-0.31 in every cell under literal N=32 sanction
  scaling. Vote sustains the institution's coverage, not the trait.

- Trait-selection decomposition (abstract substrate, seed 20261252,
  2,000 pops/cell): cumulative payoff selection +0.583 [+0.570,+0.597]
  under breaker-pays-punishers vs -0.422 without a fine, transmission
  (mutation toward 1/2) opposing it (-0.185/+0.128), drift mean ~0
  but dominating population-level variance; with reproduction
  decoupled from payoff the largest reward gap (+131) spreads the
  trait not at all (Delta p +0.006) (`docs/hypothesis-lab.md` wave 12).
- Verification cost/error (confirmatory, 86,400 games, seed 20261236):
  adoption still settles at 20% false positives on kept promises
  (0.910, 100% >=3/4) and with a 50% verification-cost skim burned
  from the fine pool (0.794, 81%, net -3.46/game), and combined
  FP5+FN50+cost50 settles (0.789); it does not settle when 90% of
  true breaks are missed (0.715) or at FP3+FN75+cost75 (0.655).
- Evaluator exploitation (confirmatory, 50,400 games, seed 20261261,
  net 0): unaudited, ambiguous promises break settling (adoption
  0.747, 71% >=3/4, keep/trades -19.0 pp vs control), off-record
  breaks launder the record (adoption settles 0.788 but ledger
  keep/trades 0.521 vs true 0.313, +20.8 pp divergence), and
  collusive false fines extract +9.14/game per colluder at -15.3 pp
  divergence. 50% audit rescues ambiguous settling (0.899) but not
  off-record/collude divergence (+7.4/-8.8 pp); colluders still
  profit +5.41/game (wave 15, `docs/hypothesis-lab.md`).
- Antisocial punishment/bribery (confirmatory, 36,000 games, seed
  20261272, 24 pops/cell, net 0): even 100% antisocial targeting of
  the best keeper settles adoption (0.799, 79% >=3/4, keep/trades
  0.560 vs 0.474 no-fine); 90% bribe suppression at a 1.0 bribe does
  not settle by criterion (0.715, 75%) but keep/trades stays 0.559;
  combined 50%+50% settles (0.826, 88%). Perfect itself did not
  settle in this seed (0.701, 71%), so paired contrasts are the
  tolerance evidence (wave 13, `docs/hypothesis-lab.md`).
- Safe inheritance of errors (confirmatory, 27,000 games, seed
  20261282): an inherited 10x-too-low fine dose does not self-correct
  under blind mutation or keep/trades hill-climbing feedback —
  feedback error stays at 91% of initial (3.021 vs 3.322 log2 units,
  paired CI includes 0), adoption 0.671 does not settle, and feedback
  starting from the correct dose wanders to error 1.419 while
  keep/trades stays 0.641 vs 0.643 correct-frozen. Errors freeze;
  a correct rule drifts (wave 14, `docs/hypothesis-lab.md`).

## Negatives and downgrades, at full size

- Continual > frozen did **not** replicate at criterion in the final run
  (resolved keep +8.7 pp [-1.3, +18.9]; frozen 0.575 vs 0.435 powered)
  and is downgraded: established in the powered confirmatory only.
  Headline keep/trades there is +6.3 pp [+0.1, +12.5]; switching the
  presentation metric does not overturn the predeclared criterion.
  Diagnosed, not excused: with no reputation feedback, frozen
  populations drift and fixate (between-population SD ~0.29), so a
  36-population frozen mean honestly ranges ~0.41-0.60 between runs
  (144 frozen populations pooled: 0.501; diagnostic seed 20261234).
  The declared seed also does not reproduce bit-for-bit without
  `PYTHONHASHSEED=0` (hash order adds an undeclared stream; lab record).
- Selection breaking the successor-choice tie at indifference decayed;
  at the pre-registered final generation it was inconclusive
  (2/12 vs 0/12, CI [0, +42] pp).
- Method note: resolution is ~64% (0.642 powered continual, 0.681
  final verified-breaker cell); expired promises sit in the headline
  keep/trades denominator, and resolved keep is in the lab record.
- The invariant is 1.000 by construction; its measured cost, not the
  tautology, is the only claim. An adversarial audit of our own v1
  (`docs/adversarial-audit.md`) forced the v2 stack these numbers use.

## What is not new, and what is measured here

Punishment, reciprocity, second-order free-riding, and pool vs peer
punishment are established evolutionary game theory (e.g. Sigmund et al.,
Nature 2010). Measured here is narrower: under selection between
successor generations, which financing and targeting designs make
enforcement settle above its safe fraction instead of fixating
all-or-nothing, and whether an LLM successor that can edit the
mechanism keeps it.

## Tiny, on evidence

1,843 lines of core code including tests and AGENTS.md: every line earns its keep,
claims need a number, negatives report at full size, seeds declared
before running. The C++ recurrent memory (32 dims, multi-timescale
decay, eligibility traces, online updates, no BPTT) exists because of a
benchmark with identical math: 50,000 updates take 0.143 s via the
per-event ctypes path vs 2.143 s in Python (~15×).
Reproduce: `python -m continuous_catan.benchmark`.

## Reproduce

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j4
./build/test_recurrent_core
python3 -m venv .venv && .venv/bin/pip install -e . pytest
PYTHONHASHSEED=0 PYTHONPATH=python .venv/bin/python -m pytest tests -q
# Headline final confirmatory, one command (54,000 games, ~29 min wall
# on the reporting machine; PYTHONHASHSEED=0 is part of the command, not
# a footnote — without it hash order adds an undeclared random stream):
PYTHONHASHSEED=0 PYTHONPATH=python .venv/bin/python results-lab/lab.py \
  --seed 20261233 --replicates 36 --out results-lab/final-confirm-replay \
  --cells frozen:frozen:base:12:25:1,episodic:episodic:base:12:25:1,continual:continual:base:12:25:1,endogenous:continual:endogenous:12:25:1,endo_vb_active50:continual:endo_vb_active50:12:25:1
```

The reported run predates the hash-order diagnosis, so this replay is
exact against itself (verified: identical `generations.csv` across
repeated runs), not bit-identical to the reported rows; compare it
against the reported intervals. Raw reported data:
`results-lab/final-confirm/`.

Game engine: [Catanatron](https://github.com/bcollazo/catanatron)
(GPL-3.0), used as a library. This project's code is MIT; see `LICENSE`.

## Timeline and tools

The first prototype and its initial runs were built with an AI coding
assistant on the night before kickoff (Dec 6–7, 2026). The fresh-seed
replication, hypothesis lab, adversarial audit, stack v2, the powered
confirmatory, waves 7–15, the successor-choice component, external
validation, and the final combined confirmatory were done during the
hackathon week and are the work submitted for judging.
