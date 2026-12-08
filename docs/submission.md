# Brazil Alignment Hackathon — online submission fields

Deadline: Saturday, December 12, 2026, 12:00 BRT.
Use the **online** submission page. Everything below is ready to paste;
the only missing content item is Lucas's own 3-minute English narration
video (script: `docs/video-script.md`).

## Title

Reputation With Teeth Keeps Promises

## Short description

Measuring alignment-positive selection pressure at Catan: which mechanisms
make promise-keeping survive generational self-improvement? In a
pre-registered powered confirmatory (86,400 games, 36 populations/cell),
reputation with teeth (+14.6 pp), coalition 3/4 (+11.2 pp), and teeth
without inheritance (+15.6 pp) all exclude zero; coalition 2/4 does not.
Inheritance is not load-bearing.

## Long description

Alignment that survives self-improvement needs alignment-positive
selection pressure: aligned traits must be selected for, generation after
generation of successors, or they erode. We measure which mechanisms
create that pressure in the smallest environment where a norm is real,
dense, and countable — a Catan table where every confirmed trade carries
a non-binding promise: "I will not rob you at my next robber opportunity
where you can be robbed." Breaking pays now; keeping pays only through
reputation. Expired promises are counted (resolution rate 0.62–0.65).

Deliberately no RL, MCTS, or LLM negotiation: the base policy is
Catanatron's weighted-random baseline, so only the social layer can
explain differences. The one learned object is a persistent recurrent
memory (C++, 32 dimensions, multi-timescale decay, eligibility traces,
online updates, no BPTT). Populations of four play repeated games; after
each generation the best performer's genes seed successors with mutation.
Seeds and arms were declared before every run; screening hypotheses were
promoted only to fresh-seed confirmatory runs; negative results are
reported at full size.

We adversarially audited our own v1, found a selected denominator, an
unreproducible lab, and unmeasured costs, fixed the stack (v2), reran
every headline claim at n=12, then pre-registered a powered
confirmatory: 86,400 games, fresh seed 20261221 declared before running,
36 populations per cell. At maximal selection pressure continual memory
keeps 0.703 of resolved promises vs 0.435 with no memory (+26.7 pp, CI
[+16.1, +37.3]) and 0.584 episodic (+11.8 pp, CI [+2.3, +22.0]).
Reputation with teeth keeps 0.848 (+14.6 pp, CI [+6.0, +22.6]).
Coalition 2/4 punishers is inconclusive (+2.3 pp, CI [−5.8, +10.6],
reported at full size); 3/4 is established (+11.2 pp, CI [+3.0, +19.1];
threshold contrast +8.8 pp, CI [+0.7, +16.9]). Teeth without memory
inheritance is the largest cell (0.859, +15.6 pp, CI [+8.6, +22.7]) —
inheritance is not load-bearing — and the minimal mechanism replicates
(+12.0 pp, CI [+5.7, +18.6]), at ~0.3 VP/game cost.

Endogenous adoption (wave 7): adoption settles above 3/4 when punishing
pays the punisher in successor-selecting fitness (adoption 0.866, 92%
of populations >=3/4, keep 0.776 vs control 0.758) or punishers are
protected/preferred trade partners (0.773, 83%); seeding 3/4 decays
and cheaper dose/break tax/continuous trait do not settle it.

Self-funded punishment (wave 8): direct 0.30 transfer from punished
target to punisher settles adoption at 0.854 (86% >=3/4, keep 0.888,
mechanism net exactly 0) vs external subsidy 0.817 (net +7.26 created
units/game); protect+trade plus breaker-funded fund settles at 0.780
(78%, keep 0.782, net 0). Split fine 0.5 does not settle in
confirmatory (0.627) and fund alone did not promote.

Verified-breaker charging (wave 9): fine of 5.0 per ledger-verified
broken promise split among punishers by punish acts settles adoption
alone at 0.831 (92% >=3/4, keep 0.827 vs control 0.470/47%/0.746,
mechanism net exactly 0, no external payer, no protect+trade); dose
15.0 settles at 0.859 (94%, keep 0.858); screening settled at dose 1.5
(0.797, 88%). Paying only the beneficiary does not settle adoption
(0.380/0.599) despite keep 0.971/0.965.

External validation (clean v3, abstract Q-learner promise game, no
trust/reputation/inheritance, noteeth literally punishment-free, hidden
sanctions learned, 2,000 populations/cell, seed 20261234): keep noteeth
0.210, coal2 0.748, coal3 0.841 (coal3-coal2 +9.3 pp, CI excludes 0);
endogenous adoption settles at 0.901 when the verified breaker pays
active punishers, decays to 0.210 with no fine, 0.347 paying the
beneficiary. Abstract learners, not LLMs; ordering transfers,
magnitudes do not. Protocol/code/data: docs/external-validation.md.

Final combined confirmatory (54,000 games, seed 20261233 declared
before running): verified-breaker adoption 0.778 (81% >=3/4) vs
endogenous 0.565 (56%), paired +21.3 pp [+6.0, +36.6], keep 0.933 vs
0.691, mechanism net 0 — adoption criterion passes. Continual >
episodic replicates (+19.8 pp [+8.8, +30.4]), but continual > frozen
does not (+8.7 pp [-1.3, +18.9]); by the declared rule that claim is
downgraded to established-in-powered, not-replicated-at-criterion.

Successor-choice component: LLM successors removed a self-sanctioning
mechanism 18/18, maintained it 12/12 when expected protection exceeded
cost, and removed it 12/12 at cost 18; evidence and history did not move
choices, and no collective-norm valuation is claimed. The no-mechanism
baseline was contaminated and is not used.

Timeline disclosure: the first prototype and its initial runs were built
with an AI coding assistant on the night before kickoff (Dec 6–7). The
fresh-seed replication, hypothesis lab, adversarial audit, stack v2, v2 rerun,
powered confirmatory, endogenous adoption (wave 7), self-funded
punishment (wave 8), verified-breaker charging (wave 9), successor-choice
component, external validation v3, and final combined confirmatory done during the hackathon
week are what we ask to be judged.

## Track

**Evals for recursive self-improvement** (primary).

Justification: the contribution is a measurement protocol and evidence
about which mechanisms create alignment-positive selection pressure across
successor generations — declared seeds, one-variable arms,
screening-to-confirmatory promotion, paired bootstrap intervals, an
adversarial self-audit, and negative results at full size. It also touches
Alignment invariants and Swarms/multi-agent systems, but the judged claim
is evaluative: what survives RSI, measured.

## GitHub repository

https://github.com/santleme/continuous-catan

## Team members

Lucas Santleme (@santleme) — solo, online.

## Files to upload

- Write-up: `docs/writeup.pdf` (2 pages, English; verified against
  `docs/writeup.md` and README powered-confirmatory numbers).
- Video: 3 minutes maximum, English, narrated by Lucas. Script ready in
  `docs/video-script.md` (~341 spoken words).

## Checklist

- [x] Title, short and long descriptions ready to paste.
- [x] Track chosen with justification.
- [x] Public GitHub repository URL ready.
- [x] Team member field ready (solo, online).
- [x] Two-page English write-up PDF ready and checked against the README.
- [x] Video script ready, inside the 3-minute limit with pauses.
- [ ] **Lucas records the narration video** — the only missing content item.
- [ ] Paste fields on the online submission page, upload PDF + video,
  submit before Sat Dec 12, 12:00 BRT (can be updated until the deadline).
