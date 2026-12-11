# Mechanisms Survive When They Pay Their Carrier

## Measuring alignment-positive selection pressure at Catan

A mechanism survives self-improvement when it pays its carrier: fining the verified promise-breaker to pay the punishers who acted settles endogenous adoption above the safe three-quarter fraction, zero-sum in selection fitness.

### Problem and setup

Alignment that survives self-improvement needs alignment-positive
selection pressure: aligned traits must be selected for across successor
generations or they erode. We measure which mechanisms create that
pressure at a Catan table where every confirmed trade carries a
non-binding promise: *I will not rob you at my next robber opportunity
where you can be robbed.* Breaking pays now; keeping pays only through
reputation.

Deliberately no RL, MCTS, or LLM negotiation. The headline run uses
Catanatron's value-function player for ordinary non-social moves, so
agents play to win; discovery used its weighted-random baseline. Populations of four play repeated games; each
generation the best performer's genes seed successors with mutation.
Seeds declared before every run; screening promotes only to fresh-seed
confirmatory runs; negatives at full size. An adversarial audit of our
v1 forced a stack rebuild; every number below is from the fixed stack.
Headline metric is keep/trades: kept promises per confirmed trade,
expired promises in the denominator (resolution 0.64-0.68).

### Main result: strong agents

Enforcement needs a three-quarter coalition, but left to selection
adoption fixates all-or-nothing. The fix is financing — and it holds
when agents play to win. Strong-agent confirmatory (Plano A; 21,600
games, seed 20261241 declared before running, 36 populations/cell,
final 3 generations): with Catanatron's value-function player making
ordinary non-social moves, a fine on the ledger-verified breaker,
split among punishers by acts, settles adoption at **0.794** (83%
>=3/4) vs **0.525** with no fine — paired **+26.9 pp** [+11.1, +42.1]
— keep/trades **+9.1 pp** [+5.6, +12.7], trade volume intact. Only
verified breakers are charged; only punishers who acted are paid. No
external payer, no charge on the merely unpopular.

### Discovery run

The mechanism was found with weighted-random agents: that discovery
run (54,000 games, seed 20261233, 36 populations/cell, final 3
generations) settled adoption at 0.778 (81% >=3/4) vs 0.565 (56%,
bimodal), paired +21.3 pp [+6.0, +36.6], keep/trades 0.628 vs 0.447
(+18.2 pp [+13.0, +23.6]), net 0. Wave 9 alone: adoption 0.831, 92%
>=3/4.

![Punisher adoption by generation in the discovery run](assets/adoption-settles.png)

*Discovery run, final-3 adoption: control 0.565 vs verified-breaker
0.778; dashed line is the safe fraction 3/4 (36 populations/cell).*

### How we got there

Teeth first: robbing the least trusted +9.5 pp keep/trades
[+4.5, +14.2]; 3/4 punishers established (+7.0 pp [+2.1, +12.0]), 2/4
inconclusive (+2.1 pp [-2.5, +6.9]) — 86,400 games, seed 20261221.
Adoption then fixates bimodally and seeding 3/4 decays. Financing, in
order: external scalar subsidy settles but creates fitness from nowhere;
paying only the beneficiary does not settle adoption despite the
highest resolved keep in screening; charging the verified breaker
settles it alone, zero-sum.

### Currency boundary and support

Currency boundary (Plano B, Dec 10, criterion declared before
running). In-game currency: seizing 3 resource cards from the breaker into escrow for
punishers (seed 20261242) did not settle adoption (0.507 vs 0.340
control, paired CI crossing zero) although keep/trades rose +10.8 pp;
only 26.6% of seized cards reached a punisher, the rest refunded.
The mechanism settles when it pays its carrier in selection fitness;
this escrow design did not deliver payment in the game's own currency.
Support: replicated outside Catan and kept by successors only when it
pays its carrier; detail in `docs/record.md` in the repo.

### Negatives and downgrades

Continual > frozen did not replicate at criterion in the discovery run
(+8.7 pp [-1.3, +18.9]) and is downgraded; keep/trades +6.3 pp does not
overturn the predeclared criterion. Frozen populations drift and
fixate: honest run range ~0.41–0.60 (144 pooled: 0.501); bit-exact
replay needs PYTHONHASHSEED=0. Selection breaking the successor-choice
tie was inconclusive at the pre-registered final generation (2/12 vs
0/12). Invariant is 1.000 by construction; not evidence.
Punishment is established game theory; measured here is which financing
design settles enforcement under successor selection.

### Close

A mechanism survives self-improvement when it pays its carrier: fining the verified promise-breaker to pay the punishers who acted settles endogenous adoption above the safe three-quarter fraction, zero-sum in selection fitness.
Timeline: prototype built with an AI coding assistant the night before
kickoff (Dec 6–7); replication, audit, stack v2, waves 7–15,
successor-choice, external validation, the discovery run, and the Dec 10 strong-agent confirmatory and currency boundary,
done during hackathon week, are what we ask to be judged.
github.com/santleme/continuous-catan (1,540 lines core, tests, AGENTS.md).
