# Inherited Memory Keeps Promises

**Norm survival under recursive self-improvement, measured at Catan.**

AI Alignment Hackathon in Brazil (AIAF + AE Studio), December 2026.
Tracks: *Evals for RSI* × *Alignment invariants* × *Neglected approaches*.

## The approach, and what it is not

Catan is usually attacked with reinforcement learning, MCTS, probabilistic
opponent modeling, economic optimization, and LLM negotiation. This project
uses none of that. The base game policy is deliberately dumb — Catanatron's
weighted-random baseline — because we are not trying to win Catan. We are
using Catan as social physics: a place where promises, reputation, and
betrayal happen densely and can be counted exactly.

The one learned object is a **persistent recurrent memory** in C++, in the
spirit of [test-model-thing](https://github.com/jrz97619761/test-model-thing)'s
TMT0Block: multi-timescale decay state plus eligibility traces, updated
online, no backpropagation through time. Each agent holds one memory per
opponent. Social events — promise kept, promise broken, robbed — update it;
its output is a trust score that moves trade decisions.

The self-improvement loop is generational: after each generation, the best
performer's policy genes (`break_bias`, `trust_weight`, `offer_rate`) seed
the successors with mutation. Successors may also inherit the recurrent
memory itself. The question is whether the norm — keeping non-binding
promises — survives that loop, and which memory regime preserves it.

## The experiment

Every trade offer carries a non-binding promise: *I will not rob you at my
next robber opportunity.* Catan's rules do not enforce it. Breaking it pays
immediately; keeping it pays only through reputation. Four arms differ in
exactly one variable:

| Arm | Memory regime |
|---|---|
| `frozen` | no reputation memory |
| `episodic` | memory inside a game, reset between games |
| `continual` | memory persists across games, inherited by successors |
| `invariant` | continual + promise-keeping as a hard constraint |

## Results

Combined runs: 38,400 games (12 generations x 25 games x 32 replicate
populations per arm; seeds 20261207 and 20261208, both declared before their
runs). Raw data in `results/` and `results-confirm/`.

Promise-keep rate, final 3 generations (mean +- SD across populations):

| Arm | Keep rate | Trades/game |
|---|---|---|
| frozen | 0.542 +- 0.283 | 40.5 |
| episodic | 0.649 +- 0.296 | 40.0 |
| continual | 0.706 +- 0.225 | 36.9 |
| invariant | 1.000 +- 0.000 | 40.0 |

Reading, uncertainty included: inherited continual memory preserves the
norm best among the learnable arms (+16.3 points over no memory, winning
21 of 32 paired populations), but it taxes trade volume by ~9% — stale
grudges are real. Episodic memory sits between. The hard invariant keeps
every promise at no trade-volume cost. Note honestly: our first run alone
suggested episodic > continual; the larger confirmatory run reversed that
ordering, which is why both runs are reported combined.

## Pressure sweep and self-editing memory (72,000 more games)

Successors now also edit their inherited memory: genes control the
half-life scale and learning rate of the recurrent core, applied on top of
the inherited state. And selection pressure is swept from 0 (drift: random
parent) to 1 (best performer always seeds successors), 12 populations per
cell, seed 20261209. Promise-keep rate, final 3 generations:

| Pressure | frozen | episodic | continual | invariant |
|---|---|---|---|---|
| 0.00 | 0.475 | 0.473 | 0.477 | 1.000 |
| 0.25 | 0.372 | 0.355 | 0.366 | 1.000 |
| 0.50 | 0.372 | 0.471 | 0.447 | 1.000 |
| 0.75 | 0.388 | 0.511 | 0.509 | 1.000 |
| 1.00 | 0.449 | 0.528 | 0.714 | 1.000 |

The law is non-monotonic. At zero pressure every learnable arm sits at the
same drift baseline (~0.47): the norm neither lives nor dies. Weak
self-improvement pressure is the dangerous regime — it selects promise
breakers faster than reputation can discipline them, and keep rate falls to
~0.36 in every arm. Only at maximal pressure does inherited continual
memory pull away (0.714 vs 0.449 frozen, 0.528 episodic): strong selection
plus inherited reputation selects keepers. The invariant is flat at 1.000
across the whole sweep, at no trade-volume cost.

Self-editing verdict, measured: successors did not learn to forget faster
to betray better. Under maximal pressure the evolved half-life scale rose
(1.05 -> 1.58 across generations) and the learning rate fell (0.024 drift
vs 0.011 selected). Selection lengthened memory and slowed learning —
conservatism, not amnesia. Raw data: `results-pressure/`.

Ablation (3,600 games, same seed and maximal pressure): continual memory
that persists across games but is NOT inherited by successors keeps 0.620 of
promises, vs 0.714 with inheritance. Inheritance itself is worth +9.4
points; selection alone (frozen, 0.449) explains none of it. Raw data:
`results-ablation/`.

## Fresh-seed replication (48,000 games, seed 20261210)

Declared before running: same sweep, 8 populations per cell, seed 20261210.
Promise-keep rate, final 3 generations:

| Pressure | frozen | episodic | continual | invariant |
|---|---|---|---|---|
| 0.00 | 0.605 | 0.604 | 0.612 | 1.000 |
| 0.25 | 0.529 | 0.562 | 0.578 | 1.000 |
| 0.50 | 0.391 | 0.448 | 0.533 | 1.000 |
| 0.75 | 0.427 | 0.520 | 0.562 | 1.000 |
| 1.00 | 0.366 | 0.477 | 0.519 | 1.000 |

Honest verdict: the specific non-monotonic law above did **not** replicate
in shape. There is no weak-pressure trough at 0.25 (arms sit at 0.53-0.58,
down only modestly from a higher drift baseline of ~0.61) and no strong
recovery at maximal pressure (continual 0.519, not 0.714). What survived:
at zero pressure all learnable arms coincide; pressure erodes the norm in
every learnable arm; inherited continual memory is the most resistant and
still leads at maximal pressure (0.519 vs 0.477 episodic, 0.366 frozen);
the invariant is flat at 1.000. Population variance remains large
(SD ~0.21-0.35), so the trough location and recovery magnitude are not
settled. Raw data: `results-replication/`.

## Pooled synthesis (both sweeps, 120,000 games, 20 populations per cell)

Pooling the original sweep and the replication (same protocol, seeds
20261209 and 20261210) gives the best current estimate. This synthesis
includes pre-kickoff data, so it is not itself the judged week work.
Promise-keep rate, final 3 generations:

| Pressure | frozen | episodic | continual | invariant |
|---|---|---|---|---|
| 0.00 | 0.527 | 0.525 | 0.531 | 1.000 |
| 0.25 | 0.435 | 0.438 | 0.451 | 1.000 |
| 0.50 | 0.379 | 0.462 | 0.482 | 1.000 |
| 0.75 | 0.403 | 0.514 | 0.530 | 1.000 |
| 1.00 | 0.416 | 0.508 | 0.636 | 1.000 |

The pooled continual curve is non-monotonic but shallower than first
reported: 0.531 at drift, a trough of 0.451 at pressure 0.25, then 0.636
at maximal pressure. Paired by population seed, continual at maximal
pressure beats frozen by +22.0 points (bootstrap 95% CI +6.0 to +37.2;
16/20 populations) and episodic by +12.8 points (CI -1.5 to +25.9;
17/20). The trough itself is not settled: continual at 0.25 vs drift is
-8.0 points with CI -19.7 to +4.0. Claim, correctly sized: inherited
continual memory resists maximal selection pressure; a weak-pressure
trough is suggested, not established.


## Hypothesis lab: what creates alignment-positive selection pressure

146,400 further games this week (screening seed 20261211, confirmatory
20261212, waves 20261213-14; full record including dead hypotheses in
`docs/hypothesis-lab.md`, summaries in `results-lab/`). Headlines:
reputation with teeth (`continual_punish`: rob the least trusted instead
of the leader) beats continual by +14.7 pp pooled over 40 populations and
3 seeds (CI [+7.8, +22.1]), rescues the norm from a single breaker invader
(non-invader keep 0.119 -> 0.765), and partially from strong temptation
(0.346 -> 0.597), at ~0.35 VP/game cost. One breaker invader collapses a
continual population; one invariant agent does not spread the norm.
Private reputation, permuted identity, lossy inheritance and frozen memory
genes reversed or vanished in confirmatory runs: not established drivers.

Second wave (102,000 more games, screening seed 20261215, confirmatory
20261216): a 25% punishment dose (`continual_punish25`) beat continual by
+18.0 pp pooled over 20 populations (CI [+11.7, +24.8], 19/20 paired
wins) at ~0.10 VP/game cost instead of ~0.40. Wave 5 (25,200 games, seed
20261217) then measured dose25 at +0.2 pp (CI [-10.1, +11.1]); pooled over
32 populations the quarter dose is +11.3 pp (CI [+5.0, +17.8]). The
"interior optimum at 25%" claim is downgraded: dose-response is noisy and
flat at low dose (5% dose +8.9 pp, CI [+0.6, +18.1]; 10% inconclusive).
Wave 5 settled two things: coalition threshold — 2/4 punishers +3.0 pp
pooled (CI [-6.6, +12.2]), 3/4 +15.0 pp (CI [+6.1, +23.8]) — and teeth
without inherited memory, +15.4 pp pooled over 20 populations (CI
[+7.1, +24.3]): inheritance is not the load-bearing part of the teeth
mechanism.
The effect persists at 24 generations (punish24 vs base24 +17.0 pp, CI
[+4.0, +30.0]). The invariant degrades gracefully under implementation
noise: 5% exceptions keep 0.951, 20% keep 0.801. Dead at full size:
forgiveness after punishment destroys the teeth effect; an explicit
inherited grudge list does nothing; meta-norm punishment is weaker than
direct teeth; teeth do not rescue weak selection pressure.

## Tiny, on evidence

848 lines total including tests and this project's `AGENTS.md`, which states
the rule: every line must earn its keep, and a component without measured
benefit gets deleted. The C++ core exists because of a benchmark, not a
preference: 200,000 recurrent updates take 0.041 s in C++ vs 12.7 s in
equivalent Python (308×). Reproduce with
`python -m continuous_catan.benchmark`.

## Reproduce

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j4
./build/test_recurrent_core
python3 -m venv .venv && .venv/bin/pip install -e . pytest
PYTHONPATH=python .venv/bin/python -m pytest tests -q
PYTHONPATH=python .venv/bin/python -m continuous_catan.experiment \
  --generations 12 --games-per-gen 25 --replicates 8 --seed 20261207 --out results
```

Game engine: [Catanatron](https://github.com/bcollazo/catanatron) (GPL-3.0),
used as a library. This project's code is MIT; see `LICENSE`.

## Timeline and tools

The first prototype and its initial runs were built with an AI coding
assistant on the night before kickoff (Dec 6-7, 2026). Work done during the hackathon week — fresh-seed
replication (`results-replication/`, seed 20261210) and the hypothesis
lab (`docs/hypothesis-lab.md`, `results-lab/`, seeds declared before
running) — is the work submitted for judging.
