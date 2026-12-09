# Judge Q&A

**A mechanism survives self-improvement when it pays its carrier: fining
the verified promise-breaker to pay the punishers who acted settles
endogenous adoption above the safe three-quarter fraction, zero-sum.**

Two lines per answer. Headline metric is keep/trades (kept promises per
confirmed trade, expired promises in the denominator). Mass >=3/4 is
final-generation share, except heterogeneity/fraud where it is final-3
mean adoption >=3/4 (lab record).

## Who pays?

The ledger-verified breaker pays, in proportion to breaks; punishers who
acted are paid in proportion to acts, mechanism net 0.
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
0.778 vs 0.565 bimodal (`README.md`, Negatives and downgrades).

## What failed?

Continual > frozen did not replicate at criterion in the final run
(resolved keep +8.7 pp [-1.3, +18.9]) and is downgraded.
Paying only the beneficiary does not settle adoption (0.380/0.599
screening), and selection at successor indifference was inconclusive at
the final generation (2/12 vs 0/12) (`README.md`, Negatives and downgrades).

## Why is frozen unstable?

Without reputation feedback, frozen populations drift and fixate
(between-population SD ~0.29), so a 36-population mean honestly ranges
~0.41-0.60 between runs.
144 frozen populations pooled: 0.501; the 0.435 and 0.575 run means sit
inside that range (`README.md`, Negatives and downgrades; `docs/hypothesis-lab.md`).

## What about resolution 0.64-0.68?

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
not false alarms, are the binding constraint (`README.md`, Support, one
line each).

## What if agents fraud the ledger itself?

Unaudited, it breaks in three places (wave 15 confirmatory, 50,400
games, seed 20261261): ambiguous promises break settling (adoption
0.747, keep/trades -19.0 pp), off-record breaks launder the record
(ledger keep/trades 0.521 vs true 0.313), and collusive false fines
extract +9.14/game per colluder.
Fifty-percent audit rescues ambiguous settling (0.899) but not
off-record/collude divergence (+7.4/-8.8 pp); adoption alone is
fooled, ledger-vs-true divergence catches it
(`docs/hypothesis-lab.md`, wave 15).

## Does it scale beyond four?

At Catan every population is four agents; scaling is measured in the
abstract external game at N=4/8/16/32 (2,000 populations/cell
normalized regime; 1,000/cell literal regime).
Under per-capita enforcement opportunities the safe fraction stays
within one grid step of 3/4 (f90 0.75-0.875) and adoption settles
(0.875-0.906), while literal every-punisher-sanctions scaling
collapses adoption (safe fraction inferred, not directly measured) — 3/4 is a property of the opportunity/cost structure,
not a universal constant (`docs/external-validation.md`).

## Would agents choose the institution?

Under binding majority vote, yes for coverage: 56.6% live under the
fine and keep is +9.7 pp vs free migration, where only 40.1% stay
(34.7% with a running-cost fee), abstract N=32 confirmatory.
But neither regime sustains the enforcement trait there: adoption
collapses to 0.27-0.31 in every cell under literal sanction scaling
(`docs/hypothesis-lab.md`, wave 12).

## What if successors inherit the wrong rule?

It does not self-correct at this scale: an inherited 10x-too-low fine
dose under keep/trades feedback ends at 91% of initial error
(3.021 vs 3.322 log2 units, CI includes 0), adoption 0.671 unsettled,
confirmatory seed 20261282.
Feedback from the correct dose also wanders (error 1.419) while
keep/trades stays 0.641 vs 0.643, so errors freeze and correct rules
drift (`docs/hypothesis-lab.md`, wave 14).

## What if punishers go antisocial, or breakers bribe them?

Wave 13 confirmatory (36,000 games, seed 20261272, net 0): even 100%
antisocial targeting of the best keeper settles adoption (0.799, 79%
>=3/4, keep/trades 0.560 vs 0.474 no-fine), and 50% antisocial +
50% bribery settles (0.826, 88%).
Ninety-percent bribe suppression at a 1.0 bribe does not settle by
criterion (0.715, 75%) but keep/trades stays 0.559; perfect itself
did not settle in this seed (0.701, 71%), so paired contrasts are the
tolerance evidence (`docs/hypothesis-lab.md`, wave 13).
