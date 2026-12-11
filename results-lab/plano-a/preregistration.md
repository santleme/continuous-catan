# Plano A preregistration (declared 2026-12-10, before any Plano A run)

Question: does the dominant sentence survive strong agents?
Base policy: Catanatron ValueFunctionPlayer (base weights, epsilon None)
for non-social actions only. Social layer identical: offers, acceptance,
promise ledger, robber targeting, genes, mutation, dose 5.0.
Cells (arm=continual): endogenous (no fine) vs endo_vb_active50
(verified-breaker fine 5.0/break paid to punishers who acted, zero-sum).
Fitness identical in both cells: vp_total + 5*wins + transfer_balance
(transfer is 0 in control). Note: historical endogenous used
lexicographic (wins, VP); scalar fitness here isolates the mechanism.
Smoke (seed 20261240, 1 population/cell, 2 generations x 25 games):
gate = trades/game >= 10, resolution >= 0.30, punish acts > 0 in fine
cell, latency measured. Collapse below gate stops the confirmatory.
Confirmatory: seed 20261241, 36 populations/cell, 12 generations x 25
games = 21,600 games. Paired by population seed across cells.
Success: fine-cell adoption final-3 mean >= 0.75 AND paired adoption
contrast 95% CI > 0 AND paired keep/trades contrast 95% CI > 0.
Guardrails: trades/game, resolution, punish acts/game, VP punisher vs
non, fines/payouts/refunds/net, mass >=3/4, wall time.
Implementation note (before confirmatory results): VF decide uses an
exact fast path (value-equal on 7,502 checks; copy+apply value-equal on
3,674 actions, 0 mismatches). Seed/cells/criterion unchanged.
