# Mechanisms Survive When They Pay Their Carrier

When AI systems improve themselves, will good behavior survive? We test
this at a Catan table, where every trade carries a promise the rules do
not enforce: "I will not rob you next time." Punishing promise-breakers
costs the punisher, so under selection across generations, enforcement
dies. Our fix: fine the verified promise-breaker and use the fine to pay
the punishers who actually acted — no outside payer. With strong agents
playing to win, punisher adoption rises from 0.525 to 0.794 and kept
promises rise by 9.1 percentage points.

| In this experiment | In alignment terms |
|---|---|
| Promise after a trade | Commitment between agents |
| Genes + mutation | Successor model |
| Selection fitness | Selection pressure |
| Fine on the verified breaker | Governance mechanism |
| Punisher | Enforcer |

*Independent research project; not affiliated with or endorsed by the
makers of Catan.*

**A mechanism survives self-improvement when it pays its carrier: fining the verified promise-breaker to pay the punishers who acted settles endogenous adoption above the safe three-quarter fraction, zero-sum in selection fitness.**

Measuring alignment-positive selection pressure at Catan.
AI Alignment Hackathon in Brazil (AIAF + AE Studio), December 2026.

## Setup

No RL, MCTS, or LLM negotiation. The headline run uses Catanatron's
value-function player for ordinary, non-social moves, so agents play to
win; the earlier discovery run used its weighted-random baseline. Every confirmed trade carries a
non-binding promise — *I will not rob you at my next robber opportunity
where you can be robbed* — that the rules do not enforce. Populations of
four play repeated games; each generation, the best performer's genes
seed successors with mutation. Seeds declared before every run;
screening promotes only to fresh-seed confirmatory runs. Headline metric
is **keep/trades**: kept promises per confirmed trade, expired promises
in the denominator (resolution 0.64–0.68 in the discovery run; ~0.42 in
the strong-agent headline run; method note in the lab record).

## Main result: strong agents

Strong-agent confirmatory (Plano A; 21,600 games, seed 20261241, 36
populations/cell, final 3 generations; criterion declared before
running): with Catanatron's value-function player making ordinary
non-social moves, verified-breaker charging settles endogenous
adoption at **0.794** (83% of populations >=3/4 punishers) vs **0.525**
without the fine — paired **+26.9 pp** [+11.1, +42.1] — and raises
keep/trades by **+9.1 pp** [+5.6, +12.7], with trade volume intact.
Only ledger-verified breakers are charged, in proportion to breaks;
only punishers who acted are paid, in proportion to acts. No external
payer, no charge on the merely unpopular.

## Discovery run

The mechanism was found with weighted-random agents. That discovery
run (54,000 games, seed 20261233, 36 populations/cell, final 3
generations) settled adoption at 0.778 (81% >=3/4) vs 0.565 (56%,
bimodal) without the fine — paired +21.3 pp [+6.0, +36.6] —
keep/trades 0.628 vs 0.447 (+18.2 pp [+13.0, +23.6]), mechanism net 0.

![Punisher adoption by generation in the discovery run](docs/assets/adoption-settles.svg)

*Discovery run, final-3 adoption: no-fine control 0.565 vs
verified-breaker 0.778; dashed line is the safe fraction 3/4
(36 populations/cell).*

## How we got there

- Teeth/threshold: robbing the least trusted +9.5 pp keep/trades
  [+4.5, +14.2]; 3/4 punishers established (+7.0 pp [+2.1, +12.0]),
  2/4 inconclusive (+2.1 pp [-2.5, +6.9]) — 86,400 games, seed 20261221.
- Adoption fixates all-or-nothing left to selection; seeding 3/4 decays.
- Financing: scalar subsidy settles but creates fitness from nowhere; paying
  only the beneficiary does not settle adoption; charging the verified
  breaker settles it alone, zero-sum (wave 9: adoption 0.831).

## Currency boundary and support

Currency boundary (Plano B, Dec 10, criterion declared before
running). In-game currency: seizing 3 resource cards from the breaker into escrow for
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
PYTHONHASHSEED=0 .venv/bin/python results-lab/plano-a/run_plano_a.py confirm 2
PYTHONHASHSEED=0 .venv/bin/python results-lab/plano-a/analyze_plano_a.py
```

That is the main reproduction: the strong-agent claim contrast,
no-fine endogenous control vs verified-breaker fine, 21,600 games
(smoke first: `run_plano_a.py smoke`). Raw summary:
`results-lab/plano-a/summary.json`.

Discovery-run reproduction (weighted-random, 21,600 games for the
claim contrast; smoke first with `--replicates 1`, 600 games):

```bash
PYTHONHASHSEED=0 PYTHONPATH=python .venv/bin/python results-lab/lab.py \
  --seed 20261233 --replicates 36 --out results-lab/final-confirm-replay \
  --cells endogenous:continual:endogenous:12:25:1,endo_vb_active50:continual:endo_vb_active50:12:25:1
```

The frozen/episodic/continual/invariant arms are out of both commands;
their negatives stay recorded above and in `docs/record.md`, and their
code stays for audit. The discovery run predates the hash-order
diagnosis and used a C++ recurrent memory since deleted after a
scalar-memory ablation left the contrast intact (adoption +44.9 pp,
keep/trades +18.9 pp; `docs/record.md`): replay runs the scalar
memory and is compared against reported intervals. Raw data:
`results-lab/final-confirm/`.
Currency-boundary reproduction: `PYTHONHASHSEED=0 .venv/bin/python
results-lab/plano-b/run_b.py confirm 2 3` (32,400 games). Raw summary:
`results-lab/plano-b/confirmatory-summary.json`. Engine:
[Catanatron](https://github.com/bcollazo/catanatron) (GPL-3.0), library
only; this code is MIT.

## Timeline

Prototype built with an AI coding assistant the night before kickoff
(Dec 6–7, 2026). Replication, audit, stack v2, waves 7–15,
successor-choice, external validation, the discovery run, and
the Dec 10 strong-agent confirmatory and currency boundary,
done during hackathon week, are the work submitted for judging.
1,540 lines of core code, tests, and AGENTS.md.
