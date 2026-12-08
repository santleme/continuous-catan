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
number below is from the fixed stack.

### Main result

The enforcement trait needs a three-quarter coalition of punishers, but
left to selection its adoption fixates all-or-nothing. The fix is
financing. In the final combined confirmatory (54,000 games, seed
20261233 declared before running, 36 populations/cell, final 3
generations, paired bootstrap 95% CI), a fine on the ledger-verified
promise-breaker, split among punishers in proportion to punish acts,
settles endogenous adoption at 0.778 (81% of populations >=3/4) vs
0.565 (56%, bimodal) with no fine — paired +21.3 pp [+6.0, +36.6] —
with keep 0.933 vs 0.691 (+24.2 pp [+15.6, +32.8]) and mechanism net
exactly 0. Wave 9's confirmatory (64,800 games, seed 20261232) found
the same design alone, no external payer and no protect+trade: adoption
0.831, 92% >=3/4, keep 0.827 vs control 0.470. Only verified breakers
are charged, in proportion to their breaks; only punishers who acted
are paid, in proportion to acts. No charge on the merely unpopular.

### How we got there

Teeth and threshold first (powered confirmatory, 86,400 games, seed
20261221): robbing the least trusted instead of the leader adds
+14.6 pp keep [+6.0, +22.6]; 3/4 punishers is established (+11.2 pp
[+3.0, +19.1]) while 2/4 is inconclusive (+2.3 pp [-5.8, +10.6],
reported at full size). Then adoption: left to selection it fixates
bimodally (0.444, 44% >=3/4) and seeding 3/4 decays to 0.302. Then
financing, in order: an external subsidy settles adoption (0.866) but
creates +7.26 fitness units/game from nowhere; self-funded transfers
settle it zero-sum; charging the verified breaker settles it alone.
Paying only the beneficiary does not settle adoption (0.380/0.599,
screening) despite the highest keep (0.971/0.965): compensating the
victim deters breaking but does not pay the punisher trait.

### Supporting components

Memory: continual reputation beats episodic memory (+19.8 pp
[+8.8, +30.4] in the final run), and inheritance is not load-bearing —
teeth without inherited memory was the largest powered cell
(+15.6 pp [+8.6, +22.7]).

Successor choice: fresh LLM successors removed a mechanism that only
sanctioned its holder (18/18), kept one only when expected protection
beat maintenance cost (clean step between cost 11 and 13, indifference
at 12), and evidence briefings did not move choices.

External validation: in a clean abstract promise game with no trust,
reputation, or inheritance, coal3 > coal2 > no teeth (keep 0.841 /
0.748 / 0.210) and breaker-pays-punishers settles adoption at 0.901 vs
0.210 with no fine and 0.347 paying the beneficiary.

### Negatives and downgrades

Continual > frozen did not replicate at criterion in the final run
(+8.7 pp [-1.3, +18.9]; frozen 0.575 there vs 0.435 powered), so by the
declared rule that claim is downgraded: established in the powered
confirmatory, not replicated in the final run. Selection breaking the
successor-choice tie at exact indifference decayed across generations
and was inconclusive at the pre-registered final generation (2/12 vs
0/12, CI [0, +42] pp). Keep is measured over resolved promises;
resolution is ~64% (0.642 powered, 0.681 in the final verified-breaker
cell), expired promises are counted, and keep-per-all-trades is
reported in the lab record. The hard invariant is flat at 1.000 by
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
powered confirmatory, waves 7–9, successor-choice, external validation,
and the final combined confirmatory done during the hackathon week are
what we ask to be judged. Code and raw data:
github.com/santleme/continuous-catan (1,339 lines).
