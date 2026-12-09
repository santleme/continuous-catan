# External validation of the reputation-with-teeth claim

Two earlier attempts are reported as negatives at full size: v1 (LLM
agents, stated odds) measured expected-value arithmetic, keep at floor
without teeth — partial transfer at most, inconclusive as confirmation.
V2 (hidden sanctions, trust withdrawal) transferred directionally but
noteeth was not punishment-free and inheritance bundled degraded trust,
so no clean confirmation. V3 below is the clean redesign.

## V3 pre-registration (declared before running v3, 2026-12-08)

Clean redesign after v1 (stated-odds arithmetic, floor) and v2 (trust
withdrawal punished in noteeth; inheritance bundled degraded trust).
Pilot calibration on disposable seed 999 (excluded from all results) set
magnitudes only, to avoid floor/ceiling; parameters below are frozen.

Substrate: abstract repeated promise game, NOT Catan. 4 epsilon-greedy
Q-learners/population, 12 generations x 60 rounds/agent, 2000 populations
per cell, all random streams paired across cells (same seed per cell).
Each round: keep pays 10; break pays 10 + temptation, temptation
~ Normal(1, 4) clipped [-6, 12] (distribution straddles zero: some breaks
are simply not worth it, so baseline keep is not itself a norm).
Sanction probability ~U(0.2,0.5) and cost ~U(2,5) per punisher are hidden
per population (paired across cells) and learned only from experienced
sanctions. Q state is temptation bucket (6 buckets); Q resets every
generation. NO trust, NO reputation, NO counterparty memory, NO Q/trust
inheritance: reward depends only on current temptation, current sanction
draws and current fine. Only genes (learning rate, exploration, initial
keep bias, and the punish trait in endogenous cells) pass through
fitness-proportional selection (softmax temperature 30) with mutation.
In noteeth breaking has literally no consequence beyond its payoff.

Cells: (A) coalition dose with external enforcers: noteeth (0), coal2 (2),
coal3 (3) punishers sanctioning each break independently. (B) endogenous
adoption, initial punish trait exactly 2/4, trait flips with prob 0.02 on
reproduction; active punishers are the other trait-on agents, each act
costs the punisher 2.0: endo_nofine (no fine), endo_vb (verified breaker
pays fine 2.5, charged only if >=1 active punisher, divided equally among
active punishers), endo_benef (verified breaker pays fine 2.5 to the
beneficiary, agent+1). Fine transfers are zero-sum by construction and
audited (net_fine_max_abs). Act costs/receipts affect fitness/selection,
not the Q reward; fine paid and sanction do enter the breaker's Q reward.

Primary metrics: keep rate and (cells B) punish-trait adoption, final 3
generations, per population; paired bootstrap 95% CI over populations.
Decision rule: clean transfer requires ALL of coal3-noteeth keep > +10pp
CI excluding 0; coal3-coal2 keep CI excluding 0; endo_vb adoption >= 0.75;
endo_vb-endo_nofine adoption > +10pp CI excluding 0; endo_vb-endo_benef
adoption > +10pp CI excluding 0. Partial if only the coalition or only the
financing contrast holds. Does not transfer if a primary CI includes 0 or
is negative. Inconclusive by floor/ceiling if noteeth keep <= 0.05 or
>= 0.95, or coal3 keep >= 0.98, or coal3 gen1-to-final keep change < 2pp
(no learning, still arithmetic). Confirmatory seed 20261234, declared here
before running. Negatives at full size.

Limitations declared upfront: abstract Q-learners, not LLM agents and not
Catan agents; coalition cells use external enforcers (adoption is tested
separately in cells B, where max punishers per breaker is 3 of the other
agents); sanction expected value is learned, so part of the effect is
learned deterrence arithmetic — the claim tested is that the ordering,
coalition contrast and financing-dependent adoption survive in a substrate
with no trust/reputation/inheritance channels.

## V3 results (2000 populations/cell, seed 20261234)

Keep final 3 generations: noteeth 0.210, coal2 0.748, coal3 0.841.
Paired bootstrap 95% CI: coal3-noteeth +63.1pp [+62.0,+64.1];
coal3-coal2 +9.3pp [+8.4,+10.2]; coal2-noteeth +53.8pp [+52.5,+55.1].
No floor/ceiling (noteeth 0.210, coal3 0.841); learning curve present
(coal3 gen1 0.535 -> final 0.841; noteeth erodes 0.500 -> 0.210 under
selection, so baseline keep is not a protected norm).

Endogenous adoption final 3 generations: endo_nofine 0.210 (decays from
0.500), endo_benef 0.347, endo_vb 0.901. Paired CI: vb-nofine adoption
+69.1pp [+67.2,+71.0]; vb-benef adoption +55.4pp [+53.3,+57.5];
vb-nofine keep +39.9pp [+38.4,+41.5] (0.846 vs 0.447); vb-benef keep
-0.5pp [-1.5,+0.4] (0.846 vs 0.851) — paying the beneficiary deters
breaking just as well, it just does not sustain the punish trait, the
same dissociation as Catan wave 9. Fine net audited zero
(net_fine_max_abs ~1e-15). Raw data: results-lab/external-v3.json; sim:
results-lab/external_v3_sim.py; analysis: results-lab/external_v3_analyze.py
(run from repo root).

## V3 verdict: clean transfer within this substrate class

All pre-registered criteria pass, with the confounds that killed v1/v2
removed by construction: noteeth is literally punishment-free (no trust
withdrawal, no reputation, no counterparty memory), there is no memory
inheritance to confound (Q resets each generation; only genes pass
through selection), sanctions are hidden and learned, and selection runs
between lineages. Coalition ordering and contrast, and financing-dependent
adoption (verified breaker pays active punishers settles at 0.901; no fine
decays to 0.210; paying the beneficiary does not sustain adoption),
reproduce outside Catan. Honest bounds: agents are abstract Q-learners,
not LLMs; coalition cells use external enforcers; effect sizes are large
because learned sanction expected value is large relative to the
temptation distribution, whose straddling zero makes baseline keep partly
"break not worth it", not norm-keeping. This validates the mechanism's
population logic in a clean second substrate; it does not validate LLM
successor behaviour (that is the successor-choice component) or Catan
effect magnitudes.

## Population scale (wave 11, seed 20261251, pre-registered in lab)

Same abstract substrate generalized to N=4,8,16,32 (2000
populations/cell normalized regime; 1000/cell literal regime).
Opportunity-normalized regime (M=3 sampled
sanction attempts per break, expected sanction proportional to
punisher fraction): threshold f90 = 0.75 / 0.75 / 0.875 / 0.875 —
within one grid step of 3/4 at every N; verified-breaker financing
settles endogenous adoption at 0.906 / 0.905 / 0.881 / 0.875 vs
no-fine decay to 0.233 / 0.056 / 0.027 / 0.023. Literal regime
(every punisher attempts every break, 1000/cell): deterrence at
f=0.25 already keeps 0.760-0.963, but adoption falls to
0.736 / 0.566 / 0.480 and does not settle, as per-punisher act
costs grow with N. Three-quarters is law-like under per-capita
enforcement opportunities, not a universal constant. Full record:
docs/hypothesis-lab.md wave 11; raw: results-lab/scale-v4.json.
