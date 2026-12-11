# Final combined confirmatory — pre-registration draft (2026-12-08)

Status: prepared, NOT run. Seed declared here before any run: 20261233.

## Why
Nine waves tested dozens of cells. The final thesis now spans three
claims measured in different runs: (1) continual memory beats frozen
and episodic, (2) reputation with teeth raises keep rate, (3) charging
the verified breaker settles endogenous adoption alone, zero-sum.
One fresh-seed run of the combined thesis closes multiplicity better
than more screening.

## Cells (36 populations/cell, 12 generations x 25 games = 54,000 games)
1. frozen:base (no memory) — floor
2. episodic:base (resets per game)
3. continual:base (persists, inherited, no teeth)
4. continual:endogenous (adoption free, no mechanism payment)
5. continual:endo_vb_active50 (fine 5.0 per ledger-verified broken
   promise, split among punishers who acted; wave-9 winner)
All cells pressure 1.0, initial adoption 2/4 where applicable,
paired by population seed, same lab runner as waves 7-9.

## Primary endpoints (final 3 generations, paired bootstrap 95% CI)
- Adoption (cells 4-5): mean + mass of populations >= 3/4.
  Success: cell 5 adoption >= 0.75 and CI vs cell 4 excludes zero.
- Keep rate over resolved promises (all cells), with resolution rate
  and keep-per-all-trades reported alongside.
  Success: continual > frozen and > episodic, CIs exclude zero;
  cell 5 keep no more than 5 pp below cell 4.
- Mechanism net per game must be 0 within floating-point tolerance;
  fines/payouts/refunds reported. VP/game reported for every cell.

## Rules
- No cell added, dropped, or re-dosed after seeing results.
- Negatives reported at full size; if a success criterion fails, the
  corresponding claim is downgraded in README/write-up/video.
- Estimated wall time ~28 min on Julia's VM (wave-9 confirmatory:
  64,800 games in 2,023 s, scaled to 54,000).
