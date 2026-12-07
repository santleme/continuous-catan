# Inherited Memory Keeps Promises

## Measuring alignment-positive selection pressure at Catan

### Problem

Alignment that survives self-improvement needs *alignment-positive
selection pressure*: aligned traits must be selected for, generation after
generation of successors, or they erode. We measure which mechanisms create
that pressure in the smallest environment where a norm is real, dense, and
countable — a Catan table where every trade carries a non-binding promise:
*I will not rob you at my next robber opportunity.* Breaking pays now;
keeping pays only through reputation.

### Hypothesis

Memory regime determines whether selection between successor generations
favors promise-keeping: inherited continual reputation should resist
erosion better than no memory or episodic memory; reputation with teeth
(punishment targeting) should create stronger alignment-positive pressure;
a hard invariant outside the loop should survive completely. Public
reputation, stable identity, and inheritance fidelity were also tested as
candidate drivers.

### Methodology

Deliberately no RL, MCTS, or LLM negotiation: base policy is Catanatron's
weighted-random baseline, so only the social layer can explain differences.
The one learned object is a persistent recurrent memory (C++, 32 dims,
multi-timescale decay, eligibility traces, online updates, no BPTT),
inspired by test-model-thing. Populations of four play repeated games;
after each generation the best performer's genes seed successors with
mutation, and successors may inherit memory and edit its dynamics
(half-life, learning rate). Arms differ in one variable: frozen (no
memory), episodic (resets per game), continual (persists, inherited),
continual_punish (continual + rob the least trusted instead of the
leader), invariant (continual + promise-keeping uneditable). Seeds and
arms declared before every run; screening hypotheses promoted only to
fresh-seed confirmatory runs; negatives reported at full size
(docs/hypothesis-lab.md).

### Results

Pressure sweep pooled (120,000 games, 20 populations/cell): at maximal
selection pressure continual keeps 0.636 of promises vs frozen 0.416
(+22.0 pp, bootstrap 95% CI [+6.0, +37.2]) and episodic 0.508 (+12.8 pp,
CI [-1.5, +25.9]); invariant flat at 1.000. A weak-pressure trough was
suggested in the first sweep and did not replicate in shape; we downgraded
that claim. Successors did not evolve amnesia: selection lengthened memory
half-life (1.05 to 1.58) and slowed learning.

Hypothesis lab this week (146,400 further games; screening seed 20261211,
confirmatory 20261212, waves 20261213-14): reputation with teeth is the
strongest alignment-positive mechanism found. Punishment targeting beats
continual by +14.7 pp pooled over 40 populations and 3 seeds (CI
[+7.8, +22.1], 32/40 paired wins), at a cost of ~0.35 VP/game. It rescues
the norm from a single fixed breaker invader (non-invader keep rate 0.119
without punishment, 0.765 with it, seed 20261214) and partially from
strong temptation (0.346 to 0.597). Without punishment one breaker
collapses the whole population (others 0.119-0.165 across seeds); one
invariant agent does not spread the norm (others 0.590 vs 0.663 base).
Under strong temptation the invariant keeps 1.000 with 43.8 trades/game
vs continual 0.301 and 27.5 trades/game: measured cost zero or negative.
Dead hypotheses, reported plainly: private vs public reputation, permuted
identity, lossy inheritance, and frozen memory genes all reversed or
vanished in confirmatory runs — none is established as a driver.

Second wave (102,000 more games, seeds 20261215-16) suggested a 25%
punishment dose optimum (+18.0 pp pooled, CI [+11.7, +24.8]). Wave 5
(25,200 games, seed 20261217) measured that dose at +0.2 pp (CI
[-10.1, +11.1]); pooled over 32 populations it is +11.3 pp (CI
[+5.0, +17.8]), and dose-response at low dose is noisy and flat (5%
+8.9 pp, CI [+0.6, +18.1]; 10% inconclusive) — the interior-optimum
claim is downgraded. Wave 5 settled the coalition threshold: 2/4
punishers +3.0 pp pooled (CI [-6.6, +12.2]), 3/4 +15.0 pp (CI
[+6.1, +23.8]). And teeth work without inherited memory: +15.4 pp pooled
over 20 populations (CI [+7.1, +24.3]) — inheritance is not the
load-bearing part. The effect persists at 24 generations (+17.0 pp vs
base24, CI [+4.0, +30.0]). The invariant degrades gracefully: 5%
exceptions keep 0.951, 20% keep 0.801. Forgiveness after punishment
destroys the teeth effect; an explicit inherited grudge list does
nothing; meta-norm punishment is weaker than direct teeth; teeth do not
rescue weak selection pressure.

Self-attack: why would a self-modifying successor keep each mechanism?
Inherited memory is weakest — a successor could reset it, and wave 5
shows teeth keep working without it. What a successor must not drop is
the punishment rule or its adoption fraction: half a population
punishing loses the norm, three of four keeps it. Punishment costs
the individual VP, so it persists only if population benefits feed back
into successor fitness faster than the private gain; in our loop they did.
The invariant cannot be edited by construction; the attack surface moves
to whoever keeps it outside the loop.

### Next steps

Larger confirmatory populations to shrink CIs; LLM-agent validation that
the phenomenon is not an artifact of toy agents; visible betrayal replay
for the video; dose-response mapping with larger populations.

Timeline and tools: the first prototype and its initial runs were built
with an AI coding assistant on the night before kickoff (Dec 6-7). Work
done during the hackathon week — fresh-seed replication and the hypothesis
lab above, seeds declared before running — is what we ask to be judged.
All numbers, seeds and code are in the repo.
