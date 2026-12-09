# Judge Q&A

**A mechanism survives self-improvement when it pays its carrier: fining
the verified promise-breaker to pay the punishers who acted settles
endogenous adoption above the safe three-quarter fraction, zero-sum.**

Two lines per answer. Headline metric is keep/trades (kept promises per
confirmed trade, expired promises in the denominator).

## Who pays?

The ledger-verified breaker pays, in proportion to breaks; punishers who
acted are paid in proportion to acts, mechanism net exactly 0.
Final confirmatory: adoption 0.778 vs 0.565 no-fine, keep/trades 0.628
vs 0.447 (`README.md`, Main result).

## Why three quarters?

In populations of four, 3/4 punishers is established (+7.0 pp keep/trades
[+2.1, +12.0]) while 2/4 is inconclusive (+2.1 pp [-2.5, +6.9]).
Powered confirmatory, 86,400 games, seed 20261221 (`docs/writeup.md`,
How we got there).

## Why Catan?

It is the smallest environment here where a norm is real, dense, and
countable: every confirmed trade creates a non-binding promise, measured
from the ledger, never inferred from outcomes.
Deliberately no RL/MCTS/LLM negotiation, so only the social layer can
explain differences (`README.md`, Setup; `AGENTS.md`).

## What is new?

Not punishment or reciprocity: those are established evolutionary game
theory (e.g. Sigmund et al., Nature 2010).
Measured here is which financing/targeting design makes enforcement
settle above its safe fraction under successor selection, adoption
0.778 vs 0.565 bimodal (`README.md`, What is not new).

## What failed?

Continual > frozen did not replicate at criterion in the final run
(resolved keep +8.7 pp [-1.3, +18.9]) and is downgraded.
Paying only the beneficiary does not settle adoption (0.380/0.599
screening), and selection at successor indifference was inconclusive at
the final generation (2/12 vs 0/12) (`README.md`, Negatives).

## Why is frozen unstable?

Without reputation feedback, frozen populations drift and fixate
(between-population SD ~0.29), so a 36-population mean honestly ranges
~0.41-0.60 between runs.
144 frozen populations pooled: 0.501; the 0.435 and 0.575 run means sit
inside that range (`README.md`, Negatives; `docs/hypothesis-lab.md`).

## What about resolution ~64%?

Resolution is a method note, not the headline: 0.642 powered continual,
0.681 final verified-breaker cell, expired promises counted in the
keep/trades denominator.
Headline final result on that denominator: keep/trades 0.628 vs 0.447
(+18.2 pp [+13.0, +23.6]) (`README.md`, Setup and Main result).

## Is the successor just a calculator?

Partly, and we say so: with declared payoffs it is a clean threshold
step between cost 11 and 13, indifference at 12; a purely
self-sanctioning mechanism was removed 18/18.
With payoffs undisclosed it still inferred the sign from noisy history
(maintain 10/10 hidden low cost vs 0/10 high; shuffled history collapsed
choice) (`docs/successor-choice.md`).

## Can the successor delete the fining rule itself?

Yes, when it does not pay its carrier: with informative history,
successors maintained the rule 10/10 when it paid the carrier and
removed it 10/10 when net-negative.
Naming the editable object as the financing rule itself did not change
the decision; the thesis survives one level up only where the fine
pays the carrier (`docs/successor-choice.md`).

## Who verifies the break?

In the main stack the ledger does, for free; wave 10 then made
verification imperfect and costly (confirmatory, 86,400 games, seed
20261236).
Adoption still settles at 20% false positives (0.910, 100% >=3/4) and
with half the fine pool burned as verification cost (0.794); it does
not settle when 90% of true breaks are missed (0.715) — missed breaks,
not false alarms, are the binding constraint (`README.md`, Supporting
components).

## Does it scale beyond four?

At Catan every population is four agents; scaling is measured in the
abstract external game at N=4/8/16/32 (2,000 populations/cell).
Under per-capita enforcement opportunities the safe fraction stays
within one grid step of 3/4 (f90 0.75-0.875) and adoption settles
(0.875-0.906), while literal every-punisher-sanctions scaling
collapses both — 3/4 is a property of the opportunity/cost structure,
not a universal constant (`docs/external-validation.md`).
