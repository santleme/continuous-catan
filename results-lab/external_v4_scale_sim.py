"""Wave 11 population-scale test. Pre-registration in docs/hypothesis-lab.md.

External-v3 abstract promise substrate generalized to N=4,8,16,32.
Regime A (primary, opportunity-normalized): each break draws M=3 sanction
attempts by sampled other agents; expected sanction scales with the
punisher fraction. Regime B (sensitivity, literal v3): every other
punisher attempts every break; enforcement capacity scales with count.
Abstract Q-learners, not Catan/LLM agents; magnitudes do not transfer.
"""
import argparse, json, time
import numpy as np

GENS, ROUNDS, M = 12, 60, 3
EDGES = np.array([-2.0, 0.0, 2.0, 4.0, 7.0])
FINE, ACT_COST, TEMP = 2.5, 2.0, 30.0


def run_cell(regime, n, cell, frac, seed, pops):
    rng = np.random.default_rng(seed)  # paired streams within (regime, N)
    sanc_p = rng.uniform(0.2, 0.5, pops)[:, None]
    sanc_c = rng.uniform(2.0, 5.0, pops)[:, None]
    genes = np.stack([rng.uniform(0.02, 0.3, (pops, n)),
                      rng.uniform(0.01, 0.3, (pops, n)),
                      rng.uniform(-2, 2, (pops, n))], -1)
    order = np.argsort(rng.random((pops, n)), axis=1)
    k = int(round(frac * n))
    punish = np.zeros((pops, n), bool)
    if k:
        np.put_along_axis(punish, order[:, :k], True, axis=1)
    pop_idx = np.arange(pops)[:, None, None]
    agent_idx = np.arange(n)[None, :, None]
    keep_gen, adopt_gen, net_max = [], [], 0.0
    for _gen in range(GENS):
        Q = np.zeros((pops, n, 6, 2))
        Q[..., 0] = genes[..., 2][..., None]
        score = np.zeros((pops, n)); keeps = np.zeros((pops, n))
        for _r in range(ROUNDS):
            tempt = np.clip(rng.normal(1.0, 4.0, (pops, n)), -6, 12)
            bucket = np.searchsorted(EDGES, tempt)
            qk = np.take_along_axis(Q[..., 0], bucket[..., None], 2)[..., 0]
            qb = np.take_along_axis(Q[..., 1], bucket[..., None], 2)[..., 0]
            explore = rng.random((pops, n)) < genes[..., 1]
            keep = np.where(explore, rng.random((pops, n)) < 0.5, qk >= qb)
            brk = ~keep
            transfer = np.zeros((pops, n))
            fine_paid = np.zeros((pops, n)); receipts = np.zeros((pops, n))
            if regime == "norm":
                sampled = rng.integers(0, n - 1, (pops, n, M))
                sampled = sampled + (sampled >= agent_idx)
                hit_draw = rng.random((pops, n, M)) < sanc_p[:, :, None]
                sampled_punish = punish[pop_idx, sampled]
                hits = brk[:, :, None] & sampled_punish & hit_draw
                sanction = hits.sum(-1) * sanc_c
                if cell != "coal":
                    flat = (np.arange(pops)[:, None, None] * n + sampled).ravel()
                    act_hits = np.bincount(
                        flat, weights=hits.ravel().astype(float),
                        minlength=pops * n).reshape(pops, n)
                    transfer -= ACT_COST * act_hits
            else:  # literal: every other punisher attempts
                if cell == "coal":
                    hits_n = rng.binomial(k, np.broadcast_to(sanc_p, (pops, n)))
                    sanction = np.where(brk, hits_n * sanc_c, 0.0)
                else:
                    active_others = punish.sum(1, keepdims=True) - punish
                    hits_n = rng.binomial(active_others,
                                          np.broadcast_to(sanc_p, (pops, n)))
                    sanction = np.where(brk, hits_n * sanc_c, 0.0)
                    other_breakers = brk.sum(1, keepdims=True) - brk
                    act_hits = rng.binomial(other_breakers,
                                            np.broadcast_to(sanc_p, (pops, n)))
                    transfer -= ACT_COST * act_hits * punish
            if cell == "endo_vb":
                n_active = punish.sum(1, keepdims=True) - punish
                charged = brk & (n_active > 0)
                fine_paid = np.where(charged, FINE, 0.0)
                share = np.where(charged, FINE / np.maximum(n_active, 1), 0.0)
                receipts = punish * (share.sum(1, keepdims=True) - share)
                transfer += receipts
                net_max = max(net_max, float(np.abs(
                    fine_paid.sum(1) - receipts.sum(1)).max()))
            payoff = 10.0 + np.where(keep, 0.0, tempt - sanction - fine_paid)
            alpha = genes[..., 0]
            for act, mask in ((0, keep), (1, brk)):
                idx = np.where(mask)
                old = Q[idx[0], idx[1], bucket[idx], act]
                Q[idx[0], idx[1], bucket[idx], act] = \
                    old + alpha[idx] * (payoff[idx] - old)
            score += payoff + transfer; keeps += keep
        keep_gen.append((keeps / ROUNDS).mean(1))
        adopt_gen.append(punish.mean(1))
        w = np.exp((score - score.mean(1, keepdims=True)) / TEMP)
        cdf = np.cumsum(w / w.sum(1, keepdims=True), axis=1)
        parents = (rng.random((pops, n, 1)) > cdf[:, None, :]).sum(-1)
        genes = genes[np.arange(pops)[:, None], parents] + \
            rng.normal(0, [0.03, 0.03, 0.4], (pops, n, 3))
        genes[..., 0] = np.clip(genes[..., 0], 0.005, 0.5)
        genes[..., 1] = np.clip(genes[..., 1], 0.0, 0.5)
        genes[..., 2] = np.clip(genes[..., 2], -4, 4)
        if cell != "coal":  # coalition trait fraction held fixed
            punish = punish[np.arange(pops)[:, None], parents] ^ \
                (rng.random((pops, n)) < 0.02)
    kg, ag = np.stack(keep_gen, 1), np.stack(adopt_gen, 1)
    return {"keep_final3_per_pop": kg[:, -3:].mean(1).tolist(),
            "adopt_final3_per_pop": ag[:, -3:].mean(1).tolist(),
            "keep_by_gen": kg.mean(0).tolist(),
            "adopt_by_gen": ag.mean(0).tolist(),
            "net_fine_max_abs": net_max}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--pops", type=int, default=2000)
    ap.add_argument("--pops-literal", type=int, default=1000)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    t0 = time.time()
    out = {"seed": a.seed, "pops": a.pops, "pops_literal": a.pops_literal,
           "fine": FINE, "act_cost": ACT_COST, "temp": TEMP, "cells": {}}
    for n in (4, 8, 16, 32):
        fracs = [0, .25, .5, .75, 1] if n == 4 else \
            [round(x, 3) for x in np.arange(0, 1.001, 0.125)]
        for f in fracs:
            key = f"norm_N{n}_coal{f}"
            out["cells"][key] = run_cell("norm", n, "coal", f, a.seed, a.pops)
            print(key, "keep",
                  round(float(np.mean(out["cells"][key]
                                      ["keep_final3_per_pop"])), 3), flush=True)
        for cell in ("endo_nofine", "endo_vb"):
            key = f"norm_N{n}_{cell}"
            out["cells"][key] = run_cell("norm", n, cell, 0.5, a.seed, a.pops)
            r = out["cells"][key]
            print(key, "keep", round(float(np.mean(r["keep_final3_per_pop"])), 3),
                  "adopt", round(float(np.mean(r["adopt_final3_per_pop"])), 3),
                  "netfine", r["net_fine_max_abs"], flush=True)
    for n in (8, 16, 32):
        for f in (0.25, 0.5, 0.75):
            key = f"lit_N{n}_coal{f}"
            out["cells"][key] = run_cell("lit", n, "coal", f, a.seed,
                                         a.pops_literal)
            print(key, "keep",
                  round(float(np.mean(out["cells"][key]
                                      ["keep_final3_per_pop"])), 3), flush=True)
        for cell in ("endo_nofine", "endo_vb"):
            key = f"lit_N{n}_{cell}"
            out["cells"][key] = run_cell("lit", n, cell, 0.5, a.seed,
                                         a.pops_literal)
            r = out["cells"][key]
            print(key, "keep", round(float(np.mean(r["keep_final3_per_pop"])), 3),
                  "adopt", round(float(np.mean(r["adopt_final3_per_pop"])), 3),
                  "netfine", r["net_fine_max_abs"], flush=True)
    out["wall_s"] = round(time.time() - t0, 1)
    print("wall_s", out["wall_s"])
    if a.out:
        json.dump(out, open(a.out, "w"))


if __name__ == "__main__":
    main()
