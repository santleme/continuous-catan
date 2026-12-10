# Brazil Alignment Hackathon — online submission fields

Deadline: Saturday, December 12, 2026, 12:00 BRT. Online submission
page. Only missing content item: Lucas's 3-minute English narration
video (script: `docs/video-script.md`).

## Title

Mechanisms Survive When They Pay Their Carrier

## Short description

A mechanism survives self-improvement when it pays its carrier: fining the verified promise-breaker to pay the punishers who acted settles endogenous adoption above the safe three-quarter fraction, zero-sum in selection fitness.
Measured at Catan under generational selection (final confirmatory:
adoption 0.778, 81% >=3/4, keep/trades 0.628, net 0; strong-agent boundary 0.794 vs 0.525; in-game card escrow did not settle, 0.507).

## Long description

A mechanism survives self-improvement when it pays its carrier: fining the verified promise-breaker to pay the punishers who acted settles endogenous adoption above the safe three-quarter fraction, zero-sum in selection fitness.

Every confirmed Catan trade carries a non-binding promise: "I will not
rob you at my next robber opportunity where you can be robbed."
Breaking pays now; keeping pays only through reputation. No RL, MCTS,
or LLM negotiation: Catanatron weighted-random baseline, populations of
four, best performer's genes seed successors with mutation. Seeds
declared before every run; screening promotes only to fresh-seed
confirmatory runs; negatives at full size; adversarial self-audit
forced a stack rebuild. Headline keep/trades: kept per confirmed trade,
expired in denominator (resolution 0.64-0.68).

Main result: enforcement needs 3/4 punishers, but adoption fixates
all-or-nothing left to selection. Final confirmatory (54,000 games,
seed 20261233, 36 populations/cell): verified-breaker fine split among
punishers by acts settles adoption 0.778 (81% >=3/4) vs 0.565, paired
+21.3 pp [+6.0, +36.6], keep/trades 0.628 vs 0.447 (+18.2 pp
[+13.0, +23.6]), net 0. Wave 9 alone: 0.831, 92% >=3/4. Scalar subsidy
settles but creates fitness from nowhere; paying only the beneficiary
does not settle adoption. Teeth/threshold: least-trusted targeting
+9.5 pp keep/trades; 3/4 established, 2/4 inconclusive.

Boundary tests (Dec 10, criteria declared before running). Strong
agents: replacing the weighted-random base with Catanatron's
value-function player on non-social actions (21,600 games, seed
20261241), the verified-breaker fine still settles adoption at 0.794
(83% >=3/4) vs 0.525 without, paired +26.9 pp [+11.1, +42.1],
keep/trades +9.1 pp [+5.6, +12.7], trade volume intact. In-game
currency: seizing 3 resource cards from the breaker into escrow for
punishers (seed 20261242) did not settle adoption (0.507 vs 0.340
control, paired CI crossing zero) although keep/trades rose +10.8 pp;
only 26.6% of seized cards reached a punisher, the rest refunded.
The mechanism settles when it pays its carrier in selection fitness;
this escrow design did not deliver payment in the game's own currency.
Support: replicated outside Catan and kept by successors only when it
pays its carrier; detail in `docs/record.md` in the repo.

Negatives: continual > frozen did not replicate at criterion
(+8.7 pp [-1.3, +18.9]), downgraded; frozen run range ~0.41–0.60;
successor-selection tie-break inconclusive at final generation
(2/12 vs 0/12); resolution 0.64-0.68, expired in denominator.

Timeline: prototype built with an AI coding assistant night before
kickoff (Dec 6–7); replication, audit, stack v2, waves 7–15,
successor-choice, external validation, final confirmatory, Dec 10 boundary tests during
hackathon week are what we ask to be judged.

## Track

**Evals for recursive self-improvement** (primary): measurement protocol
and evidence on which mechanisms create alignment-positive selection
pressure across successor generations.

## GitHub repository

https://github.com/santleme/continuous-catan

## Team members

Lucas Santleme (@santleme) — solo, online.

## Files to upload

- Write-up: `docs/writeup.pdf` (2 pages, English).
- Video: 3 minutes maximum, English, narrated by Lucas.

## Checklist

- [x] Title, descriptions, track, repo, team ready.
- [x] Two-page write-up PDF ready.
- [x] Video script ready, inside limit.
- [ ] **Lucas records narration video.**
- [ ] Paste fields, upload PDF + video, submit before Sat Dec 12, 12:00 BRT.
