# Reputation With Teeth Keeps Promises

## Measuring alignment-positive selection pressure at Catan

A mechanism survives self-improvement when it pays its carrier: fining
the verified promise-breaker to pay the punishers who acted settles
endogenous adoption above the safe three-quarter fraction, zero-sum.

### Problem and setup

Alignment that survives self-improvement needs *alignment-positive
selection pressure*: aligned traits must be selected for, generation
after generation of successors, or they erode. We measure which
mechanisms create that pressure in the smallest environment where a
norm is real, dense, and countable — a Catan table where every
confirmed trade carries a non-binding promise: *I will not rob you at
my next robber opportunity where you can be robbed.* Breaking pays now;
keeping pays only through reputation.

Deliberately no RL, MCTS, or LLM negotiation: the base policy is
Catanatron's weighted-random baseline, so only the social layer can
explain differences. Populations of four play repeated games; after
each generation the best performer's genes seed successors with
mutation. Seeds and arms are declared before every run; screening
hypotheses promote only to fresh-seed confirmatory runs; negatives are
reported at full size (docs/hypothesis-lab.md). An adversarial audit of
our own v1 found a selected denominator, a lab that did not rerun from
the repo, and unmeasured costs; stack v2 fixed all three, and every
number below is from the fixed stack. Headline metric is keep/trades:
kept promises per confirmed trade, expired promises in the denominator.
Method note: resolution is ~64% (0.642 powered continual, 0.681 final
verified-breaker cell); keep over resolved promises stays in the lab
record.

### Main result

The enforcement trait needs a three-quarter coalition of punishers, but
left to selection its adoption fixates all-or-nothing. The fix is
financing. In the final combined confirmatory (54,000 games, seed
20261233 declared before running, 36 populations/cell, final 3
generations, paired bootstrap 95% CI), a fine on the ledger-verified
promise-breaker, split among punishers in proportion to punish acts,
settles endogenous adoption at 0.778 (81% of populations >=3/4) vs
0.565 (56%, bimodal) with no fine — paired +21.3 pp [+6.0, +36.6] —
with keep/trades 0.628 vs 0.447 (+18.2 pp [+13.0, +23.6]) and
mechanism net exactly 0. Wave 9's confirmatory (64,800 games, seed
20261232) found the same design alone, no external payer and no
protect+trade: adoption 0.831, 92% >=3/4, keep/trades 0.537 vs
control 0.474. Only verified breakers
are charged, in proportion to their breaks; only punishers who acted
are paid, in proportion to acts. No charge on the merely unpopular.

![Punisher adoption by generation in the final confirmatory](assets/adoption-settles.png)

*Figure: punisher adoption by generation (36 populations/cell, faint
lines are populations). Final-3 mean adoption: no-fine control 0.565 vs
verified-breaker 0.778; dashed line is the safe fraction 3/4.*

### How we got there

Teeth and threshold first (powered confirmatory, 86,400 games, seed
20261221): robbing the least trusted instead of the leader adds
+9.5 pp keep/trades [+4.5, +14.2]; 3/4 punishers is established
(+7.0 pp [+2.1, +12.0]) while 2/4 is inconclusive (+2.1 pp
[-2.5, +6.9], reported at full size). Then adoption: left to selection it fixates
bimodally (0.444, 44% >=3/4) and seeding 3/4 decays to 0.302. Then
financing, in order: an external subsidy settles adoption (0.866) but
creates +7.26 fitness units/game from nowhere; self-funded transfers
settle it zero-sum; charging the verified breaker settles it alone.
Paying only the beneficiary does not settle adoption (0.380/0.599,
screening) despite the highest resolved keep (0.971/0.965):
compensating the
victim deters breaking but does not pay the punisher trait.

### Supporting components

Memory: continual reputation beats episodic memory (+13.1 pp
keep/trades [+6.8, +19.4] in the final run), and inheritance is not
load-bearing — teeth without inherited memory adds +9.5 pp
keep/trades [+5.5, +13.8] powered.

Successor choice: fresh LLM successors removed a mechanism that only
sanctioned its holder (18/18), kept one only when expected protection
beat maintenance cost (clean step between cost 11 and 13, indifference
at 12), and evidence briefings did not move choices. With payoffs
undisclosed, successors inferred the sign from noisy history alone
(maintain 10/10 hidden low cost vs 0/10 high; shuffled history
collapsed choice; beliefs calibrated to true +6/-6), and they
delete the fining rule itself when it is net-negative for its
carrier (remove 10/10 high cost, maintain 10/10 low), and choose
keep-selection only where it pays their continuation (keep 10/10
low cost, individual 10/10 high).

External validation: in a clean abstract promise game with no trust,
reputation, or inheritance, coal3 > coal2 > no teeth (abstract keep
0.841 / 0.748 / 0.210) and breaker-pays-punishers settles adoption at 0.901 vs
0.210 with no fine and 0.347 paying the beneficiary. Scaled to
N=8/16/32 with per-capita enforcement opportunities, the safe
fraction stays within one grid step of 3/4 and adoption still
settles; literal every-punisher-sanctions scaling collapses both,
so 3/4 is a property of the opportunity/cost structure, not a
universal constant.

Heterogeneity and invasion (confirmatory, 36,000 games, seed
20261241): one fixed never-punisher caps adoption at 0.649 (38%
>=3/4) and never+zealot at 0.615 (42%), yet keep/trades does not
fall (+1.3/+1.0 pp vs control, CIs include 0); one zealot raises
adoption to 0.878. A rotating always-breaking migrant entering
settled populations at generation 8 breaks both adoption
(0.861 -> 0.663) and keep/trades (-8.3 pp [-11.2,-5.9] vs
control): fixed types break adoption-settling, not the norm;
repeated invasion breaks the norm too.

Institution choice, in the abstract substrate at N=32 (confirmatory
seed 20261262, 2,000 replicates/cell): binding majority vote keeps
56.6% of agents living under the fine (56.0% choosing it, keep
+9.7 pp [+7.8,+11.5]) where free migration sorts them out (40.1%
under, 34.7% with a running-cost fee). Neither regime meets the
declared sustain criterion, because punisher adoption collapses to
0.27-0.31 in every cell under literal sanction scaling at N=32:
vote sustains the institution's coverage, not the enforcement trait.

Verification is imperfect and costly in wave 10 (confirmatory, 86,400
games, seed 20261236): adoption still settles at 20% false positives
on kept promises (0.910, 100% >=3/4, fines 27.39/game) and with half
the fine pool burned as verification cost (0.794, 81%, net
-3.46/game), and combined FP5+FN50+cost50 settles (0.789, 86%,
keep/trades 0.541 vs 0.461 control). It does not settle when 90% of
true breaks are missed (0.715) or at FP3+FN75+cost75 (0.655):
false alarms are tolerated, missed breaks and cost are the binding
constraints. Strategic fraud against the record itself is wave 15
(confirmatory, 50,400 games, seed 20261261, net 0): unaudited
ambiguous promises break settling (adoption 0.747, 71% >=3/4,
keep/trades -19.0 pp vs control), off-record breaks launder it
(adoption settles 0.788 while ledger keep/trades 0.521 hides true
0.313, +20.8 pp divergence), and collusive false fines extract
+9.14/game per colluder at -15.3 pp divergence. Fifty-percent audit
rescues ambiguous settling (0.899) but leaves off-record/collude
divergence at +7.4/-8.8 pp and colluders still profiting
+5.41/game: adoption alone is fooled, ledger-vs-true divergence is
the metric that catches it.

Enforcement capture in wave 13 (confirmatory, 36,000 games, seed
20261272, net 0): even 100% antisocial targeting of the best keeper
settles adoption (0.799, 79% >=3/4, keep/trades 0.560 vs 0.474
no-fine), and combined 50% antisocial + 50% bribery settles (0.826,
88%). Ninety-percent bribe suppression at a 1.0 bribe does not settle
by criterion (0.715, 75%) but keep/trades stays 0.559. Perfect itself
did not settle in this seed (0.701, 71%), so paired contrasts, not
settle labels alone, are the tolerance evidence.

Inherited rule errors do not self-correct in wave 14 (confirmatory,
27,000 games, seed 20261282): successors inheriting a 10x-too-low
fine dose under keep/trades hill-climbing feedback end at 91% of the
initial log2 dose error (3.021 vs 3.322, paired CI includes 0) with
adoption 0.671, not settled; blind mutation moves error further on
average (2.697) with CI including 0. Feedback starting from the
correct dose wanders to error 1.419 while keep/trades stays 0.641 vs
0.643 correct-frozen, so the norm metric cannot see the drift:
errors freeze, and a correct rule drifts.

### Negatives and downgrades

Continual > frozen did not replicate at criterion in the final run
(resolved keep +8.7 pp [-1.3, +18.9]; frozen 0.575 there vs 0.435
powered), so by the declared rule that claim is downgraded: established
in the powered confirmatory, not replicated in the final run. Headline
keep/trades there is +6.3 pp [+0.1, +12.5]; switching the presentation
metric does not overturn the predeclared criterion. The frozen swing
is diagnosed: without reputation feedback its populations drift and
fixate (between-population SD ~0.29), so a 36-population frozen mean
honestly ranges ~0.41-0.60 between runs (144 frozen populations
pooled: 0.501); the declared seed also needs `PYTHONHASHSEED=0` for
bit-exact replay. Selection breaking the
successor-choice tie at exact indifference decayed across generations
and was inconclusive at the pre-registered final generation (2/12 vs
0/12, CI [0, +42] pp). Method note: resolution is ~64% (0.642 powered
continual, 0.681 final verified-breaker cell); expired promises sit in
the headline keep/trades denominator, and resolved keep is reported in
the lab record. The hard invariant is flat at 1.000 by
construction; only its measured cost is claimed. Punishment and
reciprocity are established evolutionary game theory; what is measured
here is which financing design makes enforcement settle under successor
selection.

### Close

A mechanism survives self-improvement when it pays its carrier: fining
the verified promise-breaker to pay the punishers who acted settles
endogenous adoption above the safe three-quarter fraction, zero-sum.
Timeline: prototype built with an AI coding assistant the night before
kickoff (Dec 6–7); replication, hypothesis lab, audit, stack v2,
powered confirmatory, waves 7–15, successor-choice, external validation,
and the final combined confirmatory done during the hackathon week are
what we ask to be judged. Code and raw data:
github.com/santleme/continuous-catan (1,843 lines of core code, tests and AGENTS.md).
