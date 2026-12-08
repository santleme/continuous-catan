# Reputation With Teeth Keeps Promises

## Measuring alignment-positive selection pressure at Catan

### Problem

Alignment that survives self-improvement needs *alignment-positive
selection pressure*: aligned traits must be selected for, generation after
generation of successors, or they erode. We measure which mechanisms create
that pressure in the smallest environment where a norm is real, dense, and
countable — a Catan table where every confirmed trade carries a
non-binding promise: *I will not rob you at my next robber opportunity
where you can be robbed.* Breaking pays now; keeping pays only through
reputation. Promises that never resolve expire at game end and are counted
(resolution rate 0.62–0.65 in the powered confirmatory); keep-per-all-trades is
reported alongside keep-over-resolved.

### Hypothesis

Memory regime and punishment targeting determine whether selection between
successor generations favors promise-keeping. Candidates tested across
the week: inherited continual reputation, episodic memory, public vs
private reputation, stable identity, inheritance fidelity, reputation
with teeth (rob the least trusted instead of the leader), coalition
fraction of punishers, and a hard invariant outside the loop.

### Methodology

Deliberately no RL, MCTS, or LLM negotiation: base policy is Catanatron's
weighted-random baseline, so only the social layer can explain differences.
The one learned object is a persistent recurrent memory (C++, 32 dims,
multi-timescale decay, eligibility traces, online updates, no BPTT).
Populations of four play repeated games; after each generation the best
performer's genes seed successors with mutation, and successors may
inherit memory and edit its dynamics (half-life, learning rate). Seeds and
arms declared before every run; screening hypotheses promoted only to
fresh-seed confirmatory runs; negatives reported at full size
(docs/hypothesis-lab.md).

An adversarial audit of our own v1 (docs/adversarial-audit.md) found a
selected denominator, lab variants that did not rerun from the repo, and
unmeasured VP/win cost. Stack v2 fixed all three. A first v2 rerun at
n=12 (61,200 games, seed 20261220) left most effects inconclusive, so we
pre-registered a powered confirmatory: fresh seed 20261221 declared
before running, 86,400 games, 36 populations per cell, 12 generations
× 25 games, keep rate over resolved promises in the final 3 generations,
paired bootstrap 95% CI. Only powered-confirmatory numbers are claimed
below; the n=12 rerun stays in the lab record.

### Results

At maximal selection pressure, continual memory keeps 0.703 of resolved
promises vs frozen (no memory) 0.435 — paired +26.7 pp, CI
[+16.1, +37.3] — and episodic 0.584 (+11.8 pp, CI [+2.3, +22.0]). Both
exclude zero at powered n. The weak-pressure trough from v1 was absent
in the v2 rerun and stays downgraded. The invariant is flat at 1.000 by
construction, with measured VP not below continual in that rerun.

Reputation with teeth (rob the least trusted) keeps 0.848, +14.6 pp vs
continual, CI [+6.0, +22.6], 28/36 paired wins. Coalition fraction
matters as a threshold: 2/4 punishers is inconclusive (0.726, +2.3 pp,
CI [−5.8, +10.6], reported at full size) while 3/4 is established
(0.814, +11.2 pp, CI [+3.0, +19.1]; 3/4−2/4 = +8.8 pp, CI
[+0.7, +16.9]). Teeth without memory inheritance is the largest cell
(0.859, +15.6 pp, CI [+8.6, +22.7]): inheritance is not load-bearing.
The combined minimal mechanism replicates (0.823, +12.0 pp, CI
[+5.7, +18.6]). Teeth cells cost ~0.3 VP/game (5.94–6.02 vs 6.28) and
trade less (34.5–37.3 vs 37.9/game).

Endogenous adoption (wave 7, 139,200 games, seeds declared before
running): left to selection, adoption fixates bimodally (0.444, 44% of
populations >=3/4). It settles above the safe fraction when punishing
pays the punisher in successor-selecting fitness (subsidy: adoption
0.866, 92% >=3/4, keep 0.776 vs control 0.758) and when punishers are
protected targets and preferred trade partners (0.773, 83% >=3/4,
keep -4.0 pp, CI includes zero). Seeding 3/4 decays; cheaper dose,
break tax, continuous trait and parent sampling do not settle it.

Who pays? Wave 8 (106,800 games, seeds declared before running) made
punishment self-funded and zero-sum: a direct 0.30 fitness transfer from
punished target to punisher settles adoption at 0.854 (86% >=3/4, keep
0.888, mechanism net exactly 0), matching the external-subsidy control
(0.817, net +7.26 created units/game); protect+trade plus a
breaker-funded fund settles at 0.780 (78%, keep 0.782, net 0). Split
fine 0.5 does not settle in confirmatory (0.627) and fund alone did not
promote. Wave 9 (127,200 games, seeds declared before running) charges
the verified breaker instead: a fine of 5.0 per ledger-verified broken
promise, split among punishers by punish acts, settles adoption alone
at 0.831 (92% >=3/4, keep 0.827 vs control 0.470/47%/0.746, net 0);
dose 15.0 settles at 0.859 (94%, keep 0.858), and screening settled at
dose 1.5 (0.797, 88%). Paying only the beneficiary does not settle
adoption (0.380/0.599, screening) despite keep 0.971/0.965.

Self-attack, now measured: fresh LLM successors under individual-score
selection removed a mechanism that only sanctioned its holder (18/18),
maintained one whose expected protection exceeded its maintenance cost
(12/12), and removed it at high cost (12/12). Evidence briefings and
realised history did not move choices; private expected value did. This
does not show successors valuing the collective norm for its own sake,
and the no-mechanism baseline was contaminated and is not used.

External validation (clean v3, abstract Q-learner promise game, no trust/
reputation/memory inheritance, noteeth literally punishment-free, hidden
sanctions learned, selection between lineages; 2,000 populations/cell,
seed declared before running): keep noteeth 0.210, coal2 0.748, coal3
0.841 (coal3-coal2 +9.3pp, CI excludes 0); endogenous adoption settles at
0.901 when the verified breaker pays active punishers, decays to 0.210
with no fine and 0.347 when the beneficiary is paid instead (keep equal
in the last two). Abstract learners, not LLMs; magnitudes do not transfer,
ordering and financing-dependent adoption do.

Final combined confirmatory (54,000 games, seed 20261233 declared
before running; frozen/episodic/continual/endogenous/verified-breaker,
36 populations/cell): verified-breaker adoption 0.778 (81% >=3/4) vs
endogenous 0.565 (56%), paired +21.3 pp [+6.0, +36.6], keep 0.933 vs
0.691 (+24.2 pp), net 0 — adoption criterion passes. Continual >
episodic replicates (+19.8 pp [+8.8, +30.4]), but continual > frozen
does not (+8.7 pp [-1.3, +18.9]; frozen 0.575 here vs 0.435 powered).
By the declared rule, "continual beats no memory" is downgraded:
established in the powered confirmatory, not replicated at criterion
in the final run.

### Next steps

Adoption design at larger scale and in other substrates; whether
self-funded transfers generalize beyond this fitness definition.
Timeline: prototype built with an AI coding assistant the night before
kickoff (Dec 6–7); replication, hypothesis lab, audit, stack v2, v2
rerun, powered confirmatory, endogenous adoption, self-funded
punishment, verified-breaker charging, successor-choice, and the final
combined confirmatory done during the hackathon week are what
we ask to be judged. Code and raw data: github.com/santleme/continuous-catan
(1,339 lines; C++ core ~15× the identical-math Python path per event).
