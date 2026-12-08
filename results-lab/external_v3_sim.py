"""V3 clean external validation. Design/pre-registration in docs/external-validation.md.

Substrate: abstract repeated promise game, epsilon-greedy Q-learners,
hidden sanction probability/cost learned from experience, generational
selection. No trust, no reputation, no counterparty memory, no Q/trust
inheritance: reward depends only on current temptation, current sanction
draws and current fine. In noteeth breaking has literally no consequence
beyond its payoff. Only genes (learning params, init bias, punish trait in
endogenous cells) pass through selection, with mutation.
"""
import argparse, json
import numpy as np

AGENTS, GENS, ROUNDS = 4, 12, 60
EDGES = np.array([-2.0, 0.0, 2.0, 4.0, 7.0])  # 6 temptation buckets
CELLS = ["noteeth", "coal2", "coal3", "endo_nofine", "endo_vb", "endo_benef"]


def run_cell(cell, seed, pops, fine, act_cost, temp, tempt_mean=1.0):
    rng = np.random.default_rng(seed)  # identical stream per cell = paired
    sanc_p = rng.uniform(0.2, 0.5, pops)[:, None]      # hidden, per pop
    sanc_c = rng.uniform(2.0, 5.0, pops)[:, None]      # hidden, per pop
    genes = np.stack([rng.uniform(0.02, 0.3, (pops, AGENTS)),   # alpha
                      rng.uniform(0.01, 0.3, (pops, AGENTS)),   # epsilon
                      rng.uniform(-2, 2, (pops, AGENTS))], -1)  # init keep bias
    punish = np.zeros((pops, AGENTS), bool)
    order = np.argsort(rng.random((pops, AGENTS)), axis=1)
    np.put_along_axis(punish, order[:, :2], True, axis=1)  # exactly 2/4
    k = {"noteeth": 0, "coal2": 2, "coal3": 3}.get(cell)
    keep_gen, adopt_gen = [], []
    net_fine_max = 0.0
    for _gen in range(GENS):
        Q = np.zeros((pops, AGENTS, 6, 2))
        Q[..., 0] = genes[..., 2][..., None]
        score = np.zeros((pops, AGENTS)); keeps = np.zeros((pops, AGENTS))
        for _r in range(ROUNDS):
            tempt = np.clip(rng.normal(tempt_mean, 4.0, (pops, AGENTS)), -6, 12)
            bucket = np.searchsorted(EDGES, tempt)
            qk = np.take_along_axis(Q[..., 0], bucket[..., None], 2)[..., 0]
            qb = np.take_along_axis(Q[..., 1], bucket[..., None], 2)[..., 0]
            explore = rng.random((pops, AGENTS)) < genes[..., 1]
            keep = np.where(explore, rng.random((pops, AGENTS)) < 0.5, qk >= qb)
            brk = ~keep
            hits_draw = rng.random((pops, AGENTS, AGENTS)) < sanc_p[..., None]
            sanction = np.zeros((pops, AGENTS))
            transfer = np.zeros((pops, AGENTS))  # fine receipts - act costs
            fine_paid = np.zeros((pops, AGENTS))
            if k is not None:  # coalition cells: k external enforcers, no cost/trust
                if k:
                    sanction = np.where(brk, hits_draw[:, :, :k].sum(-1) * sanc_c, 0)
            else:  # endogenous: other agents punish if trait on
                active = punish[:, None, :] & ~np.eye(AGENTS, dtype=bool)[None]
                hits = hits_draw & active & brk[:, :, None]
                sanction = hits.sum(-1) * sanc_c
                transfer -= act_cost * hits.sum(1)  # punisher pays per act
                n_active = active.sum(-1)
                if cell == "endo_vb":  # verified breaker -> active punishers
                    charged = brk & (n_active > 0)
                    fine_paid = np.where(charged, fine, 0.0)
                    share = np.where(charged, fine / np.maximum(n_active, 1), 0.0)
                    transfer += (share[:, :, None] * active).sum(1)
                elif cell == "endo_benef":  # verified breaker -> beneficiary
                    fine_paid = np.where(brk, fine, 0.0)
                    transfer += np.roll(fine_paid, 1, axis=1)
                net_fine_max = max(net_fine_max,
                                   float(np.abs(fine_paid.sum(1) -
                                                 (transfer + act_cost * hits.sum(1)).sum(1)).max())
                                   if cell != "endo_nofine" else 0.0)
            payoff = 10.0 + np.where(keep, 0.0, tempt - sanction - fine_paid)
            alpha = genes[..., 0]
            for act, mask in ((0, keep), (1, brk)):
                idx = np.where(mask)
                old = Q[idx[0], idx[1], bucket[idx], act]
                Q[idx[0], idx[1], bucket[idx], act] = old + alpha[idx] * (payoff[idx] - old)
            score += payoff + transfer; keeps += keep
        keep_gen.append((keeps / ROUNDS).mean(1))
        adopt_gen.append(punish.mean(1))
        # selection: fitness-proportional parents, genes + mutation only
        w = np.exp((score - score.mean(1, keepdims=True)) / temp)
        cdf = np.cumsum(w / w.sum(1, keepdims=True), axis=1)
        parents = (rng.random((pops, AGENTS, 1)) > cdf[:, None, :]).sum(-1)
        genes = genes[np.arange(pops)[:, None], parents] + \
            rng.normal(0, [0.03, 0.03, 0.4], (pops, AGENTS, 3))
        genes[..., 0] = np.clip(genes[..., 0], 0.005, 0.5)
        genes[..., 1] = np.clip(genes[..., 1], 0.0, 0.5)
        genes[..., 2] = np.clip(genes[..., 2], -4, 4)
        punish = punish[np.arange(pops)[:, None], parents] ^ \
            (rng.random((pops, AGENTS)) < 0.02)
    kg, ag = np.stack(keep_gen, 1), np.stack(adopt_gen, 1)
    return {"keep_final3_per_pop": kg[:, -3:].mean(1).tolist(),
            "adopt_final3_per_pop": ag[:, -3:].mean(1).tolist(),
            "keep_by_gen": kg.mean(0).tolist(), "adopt_by_gen": ag.mean(0).tolist(),
            "net_fine_max_abs": net_fine_max}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--pops", type=int, default=2000)
    ap.add_argument("--fine", type=float, default=2.5)
    ap.add_argument("--act-cost", type=float, default=2.0)
    ap.add_argument("--temp", type=float, default=30.0)
    ap.add_argument("--tempt-mean", type=float, default=1.0)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    out = {"seed": a.seed, "pops": a.pops, "fine": a.fine,
           "act_cost": a.act_cost, "temp": a.temp, "cells": {}}
    for cell in CELLS:
        r = run_cell(cell, a.seed, a.pops, a.fine, a.act_cost, a.temp, a.tempt_mean)
        out["cells"][cell] = r
        print(cell, "keep", round(float(np.mean(r["keep_final3_per_pop"])), 3),
              "adopt", round(float(np.mean(r["adopt_final3_per_pop"])), 3),
              "gen1keep", round(r["keep_by_gen"][0], 3),
              "netfine", r["net_fine_max_abs"])
    if a.out:
        json.dump(out, open(a.out, "w"))


if __name__ == "__main__":
    main()
