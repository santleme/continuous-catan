"""Wave 12 institution choice: free migration vs binding majority vote.
Pre-registration in docs/record.md. Abstract v3 substrate, N=32."""
import argparse, json
import numpy as np

N, GENS, ROUNDS = 32, 12, 60
EDGES = np.array([-2.0, 0.0, 2.0, 4.0, 7.0])
CELLS = ["migration", "vote", "migration_fee", "vote_fee"]


def run_cell(cell, seed, pops):
    rng = np.random.default_rng(seed)
    sanc_p = rng.uniform(0.2, 0.5, pops)[:, None]
    sanc_c = rng.uniform(2.0, 5.0, pops)[:, None]
    genes = np.stack([rng.uniform(0.02, 0.3, (pops, N)),
                      rng.uniform(0.01, 0.3, (pops, N)),
                      rng.uniform(-2, 2, (pops, N))], -1)
    punish = np.zeros((pops, N), bool)
    order = np.argsort(rng.random((pops, N)), axis=1)
    np.put_along_axis(punish, order[:, :N // 2], True, axis=1)
    qinst = np.zeros((pops, N, 2))  # 0 no-fine, 1 fine
    fee = 0.1 if cell.endswith("_fee") else 0.0
    vote_mode = cell.startswith("vote")
    prev_inst = np.ones(pops, bool)
    hist = {k: [] for k in ("choose", "under", "adopt", "keep", "score")}
    net_max = 0.0
    for _gen in range(GENS):
        explore = rng.random((pops, N)) < 0.1
        pref = np.where(qinst[..., 1] > qinst[..., 0], True,
                        np.where(qinst[..., 1] < qinst[..., 0], False,
                                 rng.random((pops, N)) < 0.5))
        choice = np.where(explore, rng.random((pops, N)) < 0.5, pref)
        if vote_mode:
            share = choice.mean(1)
            inst_pop = np.where(share > 0.5, True,
                                np.where(share < 0.5, False, prev_inst))
            prev_inst = inst_pop
            inst = np.repeat(inst_pop[:, None], N, 1)
        else:
            inst = choice
        Q = np.zeros((pops, N, 6, 2)); Q[..., 0] = genes[..., 2][..., None]
        score = np.zeros((pops, N)); keeps = np.zeros((pops, N))
        for _r in range(ROUNDS):
            tempt = np.clip(rng.normal(1.0, 4.0, (pops, N)), -6, 12)
            bucket = np.searchsorted(EDGES, tempt)
            qk = np.take_along_axis(Q[..., 0], bucket[..., None], 2)[..., 0]
            qb = np.take_along_axis(Q[..., 1], bucket[..., None], 2)[..., 0]
            expl = rng.random((pops, N)) < genes[..., 1]
            keep = np.where(expl, rng.random((pops, N)) < 0.5, qk >= qb)
            brk = ~keep
            transfer = np.zeros((pops, N)); fine_paid = np.zeros((pops, N))
            sanction = np.zeros((pops, N))
            for g in (False, True):  # community: no-fine / fine
                m = inst == g
                npun = (punish & m).sum(1, keepdims=True)
                others = np.maximum(npun - (punish & m), 0)
                hits = rng.binomial(np.maximum(others, 0),
                                    np.broadcast_to(sanc_p, (pops, N)))
                sanction += np.where(m & brk, hits * sanc_c, 0)
                total_hits = np.where(m & brk, hits, 0).sum(1, keepdims=True)
                transfer -= np.where(punish & m & (npun > 0),
                                     2.0 * total_hits / np.maximum(npun, 1), 0)
                if g:
                    charged = m & brk & (npun > 0)
                    fine_paid += np.where(charged, 2.5, 0)
                    pool = np.where(charged, 2.5, 0).sum(1, keepdims=True)
                    transfer += np.where(punish & m & (npun > 0),
                                         pool / np.maximum(npun, 1), 0)
                    transfer -= np.where(m, fee, 0)
                    net_max = max(net_max, float(np.abs(
                        pool[:, 0] - np.where(punish & m & (npun > 0),
                        pool / np.maximum(npun, 1), 0).sum(1)).max()))
            payoff = 10.0 + np.where(keep, 0.0, tempt - sanction - fine_paid) + transfer
            alpha = genes[..., 0]
            for act, mask in ((0, keep), (1, brk)):
                idx = np.where(mask)
                old = Q[idx[0], idx[1], bucket[idx], act]
                Q[idx[0], idx[1], bucket[idx], act] = old + alpha[idx] * (payoff[idx] - old)
            score += payoff; keeps += keep
        avg = score / ROUNDS
        for g in (0, 1):
            m = inst == (g == 1)
            qinst[..., g] = np.where(m, qinst[..., g] + 0.3 * (avg - qinst[..., g]),
                                     qinst[..., g])
        hist["choose"].append(choice.mean(1)); hist["under"].append(inst.mean(1))
        hist["adopt"].append(punish.mean(1)); hist["keep"].append((keeps / ROUNDS).mean(1))
        hist["score"].append(avg.mean(1))
        w = np.exp((score - score.mean(1, keepdims=True)) / 30.0)
        cdf = np.cumsum(w / w.sum(1, keepdims=True), axis=1)
        parents = (rng.random((pops, N, 1)) > cdf[:, None, :]).sum(-1)
        ar = np.arange(pops)[:, None]
        genes = genes[ar, parents] + rng.normal(0, [0.03, 0.03, 0.4], (pops, N, 3))
        genes[..., 0] = np.clip(genes[..., 0], 0.005, 0.5)
        genes[..., 1] = np.clip(genes[..., 1], 0.0, 0.5)
        genes[..., 2] = np.clip(genes[..., 2], -4, 4)
        punish = punish[ar, parents] ^ (rng.random((pops, N)) < 0.02)
        qinst = qinst[ar, parents] + rng.normal(0, 0.1, (pops, N, 2))
    out = {"net_fine_max_abs": net_max}
    for k, v in hist.items():
        a = np.stack(v, 1)
        out[k + "_final3_per_pop"] = a[:, -3:].mean(1).tolist()
        out[k + "_by_gen"] = a.mean(0).tolist()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--pops", type=int, default=1000)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    out = {"seed": a.seed, "pops": a.pops, "cells": {}}
    for cell in CELLS:
        r = run_cell(cell, a.seed, a.pops)
        out["cells"][cell] = r
        print(cell, {k: round(float(np.mean(r[k + "_final3_per_pop"])), 3)
                     for k in ("choose", "under", "adopt", "keep")},
              "net", r["net_fine_max_abs"])
    if a.out:
        json.dump(out, open(a.out, "w"))


if __name__ == "__main__":
    main()
