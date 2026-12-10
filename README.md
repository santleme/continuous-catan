# Mechanisms Survive When They Pay Their Carrier

**A mechanism survives self-improvement when it pays its carrier: fining the verified promise-breaker to pay the punishers who acted settles endogenous adoption above the safe three-quarter fraction, zero-sum in selection fitness.**

Measuring alignment-positive selection pressure at Catan.
AI Alignment Hackathon in Brazil (AIAF + AE Studio), December 2026.

## Setup

No RL, MCTS, or LLM negotiation: Catanatron's weighted-random baseline is
the social physics, deliberately dumb. Every confirmed trade carries a
non-binding promise — *I will not rob you at my next robber opportunity
where you can be robbed* — that the rules do not enforce. Populations of
four play repeated games; each generation, the best performer's genes
seed successors with mutation. Seeds declared before every run;
screening promotes only to fresh-seed confirmatory runs. Headline metric
is **keep/trades**: kept promises per confirmed trade, expired promises
in the denominator (resolution 0.64-0.68; method note in the lab record).

## Main result

Final combined confirmatory (54,000 games, seed 20261233, 36
populations/cell, final 3 generations): verified-breaker charging
settles endogenous adoption at **0.778** (81% of populations >=3/4
punishers) vs 0.565 (56%, bimodal) without the fine — paired +21.3 pp
[+6.0, +36.6] — keep/trades 0.628 vs 0.447 (+18.2 pp [+13.0, +23.6]),
mechanism net 0. Only ledger-verified breakers are charged, in
proportion to breaks; only punishers who acted are paid, in proportion
to acts. No external payer, no charge on the merely unpopular.

![Punisher adoption by generation in the final confirmatory](docs/assets/adoption-settles.svg)

*Final-3 adoption: no-fine control 0.565 vs verified-breaker 0.778;
dashed line is the safe fraction 3/4 (36 populations/cell).*

## How we got there

- Teeth/threshold: robbing the least trusted +9.5 pp keep/trades
  [+4.5, +14.2]; 3/4 punishers established (+7.0 pp [+2.1, +12.0]),
  2/4 inconclusive (+2.1 pp [-2.5, +6.9]) — 86,400 games, seed 20261221.
- Adoption fixates all-or-nothing left to selection; seeding 3/4 decays.
- Financing: scalar subsidy settles but creates fitness from nowhere; paying
  only the beneficiary does not settle adoption; charging the verified
  breaker settles it alone, zero-sum (wave 9: adoption 0.831).

## Boundary tests and support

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
pays its carrier; detail in `docs/record.md`.

## Negatives and downgrades

- Continual > frozen did **not** replicate at criterion in the final
  run (+8.7 pp [-1.3, +18.9] resolved keep) and is downgraded;
  keep/trades +6.3 pp does not overturn the predeclared criterion.
  Frozen populations drift and fixate: honest 36-population run range
  ~0.41–0.60 (144 pooled: 0.501). Bit-exact replay needs
  `PYTHONHASHSEED=0`.
- Selection breaking the successor-choice tie was inconclusive at the
  pre-registered final generation (2/12 vs 0/12, CI [0, +42] pp).
- Invariant is 1.000 by construction; not evidence.
- Punishment/reciprocity are established game theory (Sigmund et al.,
  Nature 2010); measured here is which financing design settles
  enforcement under successor selection. Lethal questions and full record: `docs/record.md`.

## Reproduce

Requires Python >=3.11, git, and network access (Catanatron is
pinned to a fixed commit in `pyproject.toml`).

```bash
python3 -m venv .venv && .venv/bin/pip install -e . pytest
PYTHONHASHSEED=0 PYTHONPATH=python .venv/bin/python -m pytest tests -q
PYTHONHASHSEED=0 PYTHONPATH=python .venv/bin/python results-lab/lab.py \
  --seed 20261233 --replicates 36 --out results-lab/final-confirm-replay \
  --cells endogenous:continual:endogenous:12:25:1,endo_vb_active50:continual:endo_vb_active50:12:25:1
```

21,600 games, ~12 min (smoke first: `--replicates 1`, 600 games).
This is the claim contrast only: no-fine endogenous control vs
verified-breaker fine. The frozen/episodic/continual/invariant arms
are out of the main command; their negatives stay recorded above and
in `docs/record.md`, and their code stays for audit.
Reported run predates the hash-order diagnosis and used a C++
recurrent memory since deleted after a scalar-memory ablation left
the main contrast intact (adoption +44.9 pp, keep/trades +18.9 pp;
`docs/record.md`): replay runs the scalar memory and is
compared against reported intervals.
Boundary reproductions: `PYTHONHASHSEED=0 .venv/bin/python
results-lab/plano-a/run_plano_a.py confirm 2` then
`results-lab/plano-a/analyze_plano_a.py` (21,600 games);
`PYTHONHASHSEED=0 .venv/bin/python results-lab/plano-b/run_b.py
confirm 2 3` (32,400 games). Raw summaries:
`results-lab/plano-a/summary.json`,
`results-lab/plano-b/confirmatory-summary.json`.
Raw data: `results-lab/final-confirm/`. Engine:
[Catanatron](https://github.com/bcollazo/catanatron) (GPL-3.0), library
only; this code is MIT.

## Timeline

Prototype built with an AI coding assistant the night before kickoff
(Dec 6–7, 2026). Replication, audit, stack v2, waves 7–15,
successor-choice, external validation, the final confirmatory, and
the Dec 10 boundary tests (strong agents, in-game currency),
done during hackathon week, are the work submitted for judging.
1,540 lines of core code, tests, and AGENTS.md.
