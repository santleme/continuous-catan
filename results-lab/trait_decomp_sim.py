"""Wave 12 trait-selection decomposition, abstract substrate.

Pre-registration: docs/record.md (Wave 12). Same design as
external v3 (results-lab/external_v3_sim.py); records, per population
and generation transition, the exact Price-style identity
Delta p = payoff + drift + transmission.
"""
import argparse, json
import numpy as np

AGENTS, GENS, ROUNDS = 4, 12, 60
EDGES = np.array([-2.0, 0.0, 2.0, 4.0, 7.0])
CELLS = ["endo_nofine", "endo_vb", "endo_benef", "endo_vb_neutral"]


def run_cell(cell, seed, pops, fine=2.5, act_cost=2.0, temp=30.0):
    rng = np.random.default_rng(seed)  # identical stream per cell = paired
    sanc_p = rng.uniform(0.2, 0.5, pops)[:, None]
    sanc_c = rng.uniform(2.0, 5.0, pops)[:, None]
    genes = np.stack([rng.uniform(0.02, 0.3, (pops, AGENTS)),
                      rng.uniform(0.01, 0.3, (pops, AGENTS)),
                      rng.uniform(-2, 2, (pops, AGENTS))], -1)
    punish = np.zeros((pops, AGENTS), bool)
    order = np.argsort(rng.random((pops, AGENTS)), axis=1)
    np.put_along_axis(punish, order[:, :2], True, axis=1)
    base = "endo_vb" if cell == "endo_vb_neutral" else cell
    comp = {k: [] for k in ("payoff", "drift", "transmission", "delta",
                            "gap", "p")}
    adopt_gen = []
    for _gen in range(GENS):
        Q = np.zeros((pops, AGENTS, 6, 2))
        Q[..., 0] = genes[..., 2][..., None]
        score = np.zeros((pops, AGENTS))
        for _r in range(ROUNDS):
            tempt = np.clip(rng.normal(1.0, 4.0, (pops, AGENTS)), -6, 12)
            bucket = np.searchsorted(EDGES, tempt)
            qk = np.take_along_axis(Q[..., 0], bucket[..., None], 2)[..., 0]
            qb = np.take_along_axis(Q[..., 1], bucket[..., None], 2)[..., 0]
            explore = rng.random((pops, AGENTS)) < genes[..., 1]
            keep = np.where(explore, rng.random((pops, AGENTS)) < 0.5, qk >= qb)
            brk = ~keep
            hits_draw = rng.random((pops, AGENTS, AGENTS)) < sanc_p[..., None]
            active = punish[:, None, :] & ~np.eye(AGENTS, dtype=bool)[None]
            hits = hits_draw & active & brk[:, :, None]
            sanction = hits.sum(-1) * sanc_c
            transfer = -act_cost * hits.sum(1)
            fine_paid = np.zeros((pops, AGENTS))
            n_active = active.sum(-1)
            if base == "endo_vb":
                charged = brk & (n_active > 0)
                fine_paid = np.where(charged, fine, 0.0)
                share = np.where(charged, fine / np.maximum(n_active, 1), 0.0)
                transfer += (share[:, :, None] * active).sum(1)
            elif base == "endo_benef":
                fine_paid = np.where(brk, fine, 0.0)
                transfer += np.roll(fine_paid, 1, axis=1)
            payoff = 10.0 + np.where(keep, 0.0, tempt - sanction - fine_paid)
            alpha = genes[..., 0]
            for act, mask in ((0, keep), (1, brk)):
                idx = np.where(mask)
                old = Q[idx[0], idx[1], bucket[idx], act]
                Q[idx[0], idx[1], bucket[idx], act] = old + alpha[idx] * (payoff[idx] - old)
            score += payoff + transfer
        adopt_gen.append(punish.mean(1))
        p = punish.mean(1)
        # reinforcement gap (undefined at fixation -> 0, flagged by p)
        gap = np.where((p > 0) & (p < 1),
                       np.where(punish, score, 0).sum(1) / np.maximum(punish.sum(1), 1)
                       - np.where(~punish, score, 0).sum(1) / np.maximum((~punish).sum(1), 1),
                       0.0)
        if cell == "endo_vb_neutral":
            q = np.full((pops, AGENTS), 1.0 / AGENTS)
        else:
            w = np.exp((score - score.mean(1, keepdims=True)) / temp)
            q = w / w.sum(1, keepdims=True)
        p_sel_exp = (q * punish).sum(1)          # expected offspring trait
        cdf = np.cumsum(q, axis=1)
        parents = (rng.random((pops, AGENTS, 1)) > cdf[:, None, :]).sum(-1)
        p_parents = punish[np.arange(pops)[:, None], parents].mean(1)
        genes = genes[np.arange(pops)[:, None], parents] + \
            rng.normal(0, [0.03, 0.03, 0.4], (pops, AGENTS, 3))
        genes[..., 0] = np.clip(genes[..., 0], 0.005, 0.5)
        genes[..., 1] = np.clip(genes[..., 1], 0.0, 0.5)
        genes[..., 2] = np.clip(genes[..., 2], -4, 4)
        punish_next = punish[np.arange(pops)[:, None], parents] ^ \
            (rng.random((pops, AGENTS)) < 0.02)
        p_next = punish_next.mean(1)
        p_mut_exp = p_parents + 0.02 * (1 - 2 * p_parents)
        comp["payoff"].append(p_sel_exp - p)
        comp["drift"].append((p_parents - p_sel_exp) + (p_next - p_mut_exp))
        comp["transmission"].append(p_mut_exp - p_parents)
        comp["delta"].append(p_next - p)
        comp["gap"].append(gap)
        comp["p"].append(p)
        punish = punish_next
    out = {k: np.stack(v, 1).tolist() for k, v in comp.items()}
    out["adopt_by_gen"] = np.stack(adopt_gen, 1).mean(0).tolist()
    out["adopt_final3_per_pop"] = np.stack(adopt_gen, 1)[:, -3:].mean(1).tolist()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--pops", type=int, default=2000)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = {"seed": a.seed, "pops": a.pops, "cells": {}}
    for cell in CELLS:
        out["cells"][cell] = run_cell(cell, a.seed, a.pops)
        c = out["cells"][cell]
        print(cell, "adopt_final3", round(float(np.mean(c["adopt_final3_per_pop"])), 3),
              "cum_payoff", round(float(np.sum(c["payoff"], 1).mean()), 3),
              "cum_drift", round(float(np.sum(c["drift"], 1).mean()), 3),
              "cum_trans", round(float(np.sum(c["transmission"], 1).mean()), 3))
    json.dump(out, open(a.out, "w"))


if __name__ == "__main__":
    main()
