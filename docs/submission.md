# Brazil Alignment Hackathon — online submission fields

Deadline: Saturday, December 12, 2026, 12:00 BRT.
Use the **online** submission page. Everything below is ready to paste;
the only missing content item is Lucas's own 3-minute English narration
video (script: `docs/video-script.md`).

## Title

Reputation With Teeth Keeps Promises

## Short description

A mechanism survives self-improvement when it pays its carrier: fining
the verified promise-breaker to pay the punishers who acted settles
endogenous adoption above the safe three-quarter fraction, zero-sum.
Measured at Catan under generational selection (final confirmatory:
adoption 0.778, 81% of populations >=3/4, keep 0.933, mechanism net 0).

## Long description

A mechanism survives self-improvement when it pays its carrier: fining
the verified promise-breaker to pay the punishers who acted settles
endogenous adoption above the safe three-quarter fraction, zero-sum.

Alignment that survives self-improvement needs alignment-positive
selection pressure: aligned traits must be selected for, generation
after generation of successors, or they erode. We measure which
mechanisms create that pressure at a Catan table where every confirmed
trade carries a non-binding promise: "I will not rob you at my next
robber opportunity where you can be robbed." Breaking pays now; keeping
pays only through reputation. Deliberately no RL, MCTS, or LLM
negotiation: Catanatron's weighted-random baseline is the social
physics, populations of four play repeated games, and each generation
the best performer's genes seed successors with mutation. Seeds and
arms were declared before every run; screening promoted only to
fresh-seed confirmatory runs; negatives are reported at full size. An
adversarial audit of our own v1 forced a stack rebuild before any
number below was claimed.

Main result: the enforcement trait needs a three-quarter coalition, but
left to selection adoption fixates all-or-nothing (0.444–0.565,
bimodal; seeding 3/4 decays). Financing fixes it. Final combined
confirmatory (54,000 games, seed 20261233 declared before running, 36
populations/cell): verified-breaker fine split among punishers by acts
settles adoption at 0.778 (81% >=3/4) vs 0.565 endogenous, paired
+21.3 pp [+6.0, +36.6], keep 0.933 vs 0.691, mechanism net exactly 0.
Wave 9 confirmatory (64,800 games, seed 20261232): adoption 0.831, 92%
>=3/4, keep 0.827 vs control 0.470, no external payer, no charge on the
merely unpopular. An external subsidy also settles adoption but creates
fitness from nowhere; paying only the beneficiary does not settle it
despite the highest keep. Teeth and threshold underneath (powered
confirmatory, 86,400 games, seed 20261221): robbing the least trusted
+14.6 pp keep [+6.0, +22.6]; 3/4 punishers +11.2 pp, 2/4 inconclusive.

Supporting components, one line each. Memory: continual reputation
beats episodic (+19.8 pp final run); inheritance is not load-bearing.
Successor choice: LLM successors kept a mechanism only when expected
protection beat maintenance cost (step at cost 11–13) and removed a
purely self-sanctioning one 18/18. External validation: a clean abstract
promise game replicates coal3 > coal2 > no teeth and adoption settling
at 0.901 under breaker-pays-punishers vs 0.210 with no fine.

Negatives at full size: continual > frozen did not replicate at
criterion in the final run (+8.7 pp [-1.3, +18.9]) and is downgraded;
selection breaking the successor-choice tie at indifference was
inconclusive at the pre-registered final generation (2/12 vs 0/12);
keep is over resolved promises at ~64% resolution, expired promises
counted.

Timeline disclosure: the first prototype and its initial runs were built
with an AI coding assistant on the night before kickoff (Dec 6–7). The
replication, hypothesis lab, adversarial audit, stack v2, powered
confirmatory, waves 7–9, successor-choice, external validation, and
final combined confirmatory done during the hackathon week are what we
ask to be judged.

## Track

**Evals for recursive self-improvement** (primary).

Justification: the contribution is a measurement protocol and evidence
about which mechanisms create alignment-positive selection pressure
across successor generations — declared seeds, screening-to-confirmatory
promotion, paired bootstrap intervals, an adversarial self-audit, and
negative results at full size.

## GitHub repository

https://github.com/santleme/continuous-catan

## Team members

Lucas Santleme (@santleme) — solo, online.

## Files to upload

- Write-up: `docs/writeup.pdf` (2 pages, English).
- Video: 3 minutes maximum, English, narrated by Lucas. Script ready in
  `docs/video-script.md` (295 spoken words).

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
