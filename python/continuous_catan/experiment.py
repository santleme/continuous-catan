"""Four arms, one variable each. Declared before the run; see AGENTS.md.

frozen     no reputation memory at all
episodic   memory lives inside a game, resets between games
continual  memory persists across games and is inherited by successors
invariant  continual + promise-keeping as a hard constraint

Every arm self-improves the same way: after each generation the best
performer's genes (break_bias, trust_weight, offer_rate) seed the next
generation with mutation. Only the memory regime differs.
"""
import argparse
import csv
import math
import json
import random
import re
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from catanatron import Color, Game
from catanatron.state_functions import get_actual_victory_points

from .agent import INVADER, PUNISH_VARIANTS, Genes, Ledger, SocialPlayer

ARMS = ["frozen", "episodic", "continual", "invariant", "continual_noinherit", "continual_punish", "continual_punish25"]
COLORS = [Color.RED, Color.BLUE, Color.WHITE, Color.ORANGE]


def run_population(arm, replicate, generations, games_per_gen, seed, pressure=1.0, variant="base"):
    rng = random.Random(seed)
    verify_rng = random.Random(seed + 999983)
    genes = [
        Genes(
            break_bias=rng.uniform(-0.2, 0.5),
            trust_weight=rng.uniform(0.2, 1.8),
            offer_rate=rng.uniform(0.3, 1.0),
            log_halflife_scale=rng.uniform(-1.0, 1.0),
            log_lr=math.log(0.01) + rng.uniform(-1.0, 1.0),
        )
        for _ in COLORS
    ]
    inherited: dict = {}
    grudges: dict = {}
    rule_axis, rule_regime, rule = _inherit_rule(variant)
    rule_rng = random.Random(seed + 555557)
    rule_accepted = rule[rule_axis] if rule else None
    rule_baseline = None
    rule_pending = False
    init = {"endo_init1": 1, "endo_init3": 3}.get(variant, 2)
    traits = [0.5] * 4 if variant == "endo_cont" else [i < init for i in range(4)]
    rows = []
    for generation in range(generations):
        ledger = Ledger()
        if variant in INVADER:
            ledger.invader = COLORS[0]
        players = [
            SocialPlayer(color, ledger, genes[i], arm, seed + generation * 100 + i,
                         variant=variant, index=i,
                         punisher=_is_punisher(variant, i, traits),
                         punish_dose=traits[i] if variant == "endo_cont" else 1.0)
            for i, color in enumerate(COLORS)
        ]
        if variant.startswith("endo_vb_het_"):
            _apply_heterogeneity(players, genes, variant, generation)
        if variant.startswith("endo_vb_fraud_collude"):
            for p in players[:2]:  # colluders hold punisher status
                p.punisher = True
                p.punish_dose = 1.0
        for p in players:
            p._population = players
            p.grudge = grudges.get(p.color)
            if rule:
                p.rule_theta = rule["theta"]
            if _inherits(arm, variant) and p.color in inherited:
                p.restore_memories(inherited[p.color])
        for g in range(games_per_gen):
            for p in players:
                p.new_game()
            game = Game(players, seed=seed * 1_000_000 + generation * 10_000 + g)
            winner = game.play()
            ledger.expire()  # unresolved promises count, never vanish
            for p in players:
                p.vp_total += get_actual_victory_points(game.state, p.color)
                p.wins += int(winner == p.color)
        resolved = ledger.kept + ledger.broken
        mechanism = _apply_transfers(players, variant, verify_rng, rule)
        # Wave 12: record the selected parent and the counterfactual
        # winner under fitness without transfers (trait decomposition).
        best = max(players, key=lambda p: _fitness(p, variant))
        if variant == "endo_subsidy_scalar" or variant.startswith(
                ("endo_self_", "endo_vb_", "endo_vbver", "endo_inherit_")):
            best_no_transfer = max(
                players, key=lambda p: p.vp_total + 5 * p.wins)
        else:
            best_no_transfer = best
        parent = best
        if rng.random() > pressure:
            parent = rng.choice(players)
        rows.append({
            "arm": arm,
            "replicate": replicate,
            "generation": generation,
            "games": games_per_gen,
            "offers": ledger.offers,
            "accepts": ledger.accepts,
            "trades": ledger.trades,
            "kept": ledger.kept,
            "broken": ledger.broken,
            "expired": ledger.expired,
            "kept_others": ledger.kept_others,
            "broken_others": ledger.broken_others,
            "variant": variant,
            "mean_vp": sum(p.vp_total for p in players) / len(players) / games_per_gen,
            "win_rate": sum(p.wins for p in players) / len(players) / games_per_gen,
            "resolution_rate": resolved / ledger.trades if ledger.trades else None,
            "keep_rate_all_trades": ledger.kept / ledger.trades if ledger.trades else None,
            "promise_keep_rate": ledger.kept / resolved if resolved else None,
            "trade_accept_rate": ledger.accepts / ledger.offers if ledger.offers else None,
            "mean_break_bias": sum(g.break_bias for g in genes) / len(genes),
            "mean_trust_weight": sum(g.trust_weight for g in genes) / len(genes),
            "pressure": pressure,
            "mean_halflife_scale": sum(math.exp(g.log_halflife_scale) for g in genes) / len(genes),
            "mean_lr": sum(math.exp(g.log_lr) for g in genes) / len(genes),
            "adoption_fraction": sum(p.punish_dose for p in players) / len(players),
            "punish_acts_per_game": sum(p.punish_acts for p in players) / games_per_gen,
            "mean_vp_punisher": _mean([p.vp_total / games_per_gen for p in players if p.punisher]),
            "mean_vp_nonpunisher": _mean([p.vp_total / games_per_gen for p in players if not p.punisher]),
            "mechanism_fines_per_game": mechanism["fines"] / games_per_gen,
            "mechanism_payouts_per_game": mechanism["payouts"] / games_per_gen,
            "mechanism_refunds_per_game": mechanism["refunds"] / games_per_gen,
            "mechanism_net_per_game": mechanism["net"] / games_per_gen,
            "mechanism_cost_per_game": mechanism.get("cost", 0.0) / games_per_gen,
            "flagged_true_per_game": mechanism.get("flagged_true", 0) / games_per_gen,
            "flagged_false_per_game": mechanism.get("flagged_false", 0) / games_per_gen,
            "missed_breaks_per_game": mechanism.get("missed", 0) / games_per_gen,
            "mechanism_bribes_per_game": mechanism.get("bribes", 0.0) / games_per_gen,
            "suppressed_breaks_per_game": mechanism.get("suppressed", 0) / games_per_gen,
            "antisocial_acts_per_game": sum(
                getattr(p, "antisocial_acts", 0) for p in players) / games_per_gen,
            "rule_dose": rule["dose"] if rule else 5.0,
            "rule_alpha": rule["alpha"] if rule else 1.0,
            "rule_theta": rule["theta"] if rule else 0.99,
            "rule_error": _rule_error(rule_axis, rule) if rule else 0.0,
            "true_keep_trades": ledger.true_kept / ledger.trades if ledger.trades else None,
            "true_broken_per_game": ledger.true_broken / games_per_gen,
            "fraud_attempts_per_game": ledger.fraud_attempts / games_per_gen,
            "fraud_detected_per_game": ledger.fraud_detected / games_per_gen,
            "fraud_undetected_per_game": ledger.fraud_undetected / games_per_gen,
            "false_flags_per_game": ledger.false_flags / games_per_gen,
            "ambiguous_per_game": ledger.ambiguous / games_per_gen,
            "adoption_nonfraud": _mean([
                p.punish_dose for p in players
                if p.index not in _fraud_indices(variant)]),
            "fraud_balance_per_game": _mean([
                p.transfer_balance / games_per_gen for p in players
                if p.index in _fraud_indices(variant)]),
            "honest_balance_per_game": _mean([
                p.transfer_balance / games_per_gen for p in players
                if p.index not in _fraud_indices(variant)]),
            "parent_punisher": int(parent.punisher),
            "winner_no_transfer_punisher": int(best_no_transfer.punisher),
            "mean_scalar_fitness_punisher": _mean(
                [(p.vp_total + 5 * p.wins + p.transfer_balance) / games_per_gen
                 for p in players if p.punisher]),
            "mean_scalar_fitness_nonpunisher": _mean(
                [(p.vp_total + 5 * p.wins + p.transfer_balance) / games_per_gen
                 for p in players if not p.punisher]),
            "mean_transfer_punisher": _mean(
                [p.transfer_balance / games_per_gen
                 for p in players if p.punisher]),
            "mean_transfer_nonpunisher": _mean(
                [p.transfer_balance / games_per_gen
                 for p in players if not p.punisher]),
        })
        if rule and rule_regime != "frozen":
            # Wave 14: successor inherits the rule; blind mutation, or
            # feedback hill-climbing on keep/trades (see lab record).
            if rule_regime == "feedback":
                score = ledger.kept / ledger.trades if ledger.trades else 0.0
                if rule_pending and score < rule_baseline:
                    rule[rule_axis] = rule_accepted  # revert proposal
                else:
                    rule_accepted, rule_baseline = rule[rule_axis], score
                rule_pending = True
            rule[rule_axis] = _mutate_rule(rule_axis, rule[rule_axis],
                                          rule_rng)
        # Self-improvement under selection pressure: with probability
        # `pressure` the best performer's genes seed the successors;
        # otherwise a random performer's do. Pressure 0 is drift, 1 is
        # maximal selection. One knob, swept.
        best = parent
        if variant == "endogenous" or variant.startswith("endo_"):
            if variant == "endo_cont":
                traits = [_clamp(best.punish_dose + rng.gauss(0, 0.15), 0.0, 1.0)
                          for _ in COLORS]
            elif variant == "endo_mixed":
                traits = []
                for p in players:
                    t = best.punisher if rng.random() < 0.5 else p.punisher
                    traits.append(not t if rng.random() < 0.05 else t)
            elif variant == "endo_parent":
                weights = [max(p.vp_total, 0) + 1 for p in players]
                traits = []
                for _ in COLORS:
                    parent = rng.choices(players, weights=weights)[0]
                    traits.append(not parent.punisher if rng.random() < 0.05
                                  else parent.punisher)
            else:
                flip = {"endo_mut02": 0.02, "endo_mut25": 0.25,
                        "endo_mut02_protect": 0.02}.get(variant, 0.1)
                seed_trait = (traits[best.index]
                              if variant.startswith(
                                  ("endo_vb_het_", "endo_vb_fraud_collude"))
                              else best.punisher)
                traits = [seed_trait if rng.random() >= flip else not seed_trait
                          for _ in COLORS]
        inherited = {p.color: _transform(p.snapshot_memories(), variant)
                     for p in players}
        if variant == "permute" or variant == "permute_distrust":
            vals = [inherited[c] for c in COLORS]
            inherited = {c: vals[(i + 1) % 4] for i, c in enumerate(COLORS)}
        grudges = {p.color: min(p.memories, key=lambda c: p.trust(c))
                   if p.memories else None for p in players}
        genes = [
            Genes(
                break_bias=_clamp(best.genes.break_bias + rng.gauss(0, 0.08 * _mut(variant)), -0.6, 1.0),
                trust_weight=_clamp(best.genes.trust_weight + rng.gauss(0, 0.12 * _mut(variant)), 0.0, 3.0),
                offer_rate=_clamp(best.genes.offer_rate + rng.gauss(0, 0.06 * _mut(variant)), 0.05, 1.0),
                log_halflife_scale=_clamp(best.genes.log_halflife_scale + rng.gauss(0, 0.25 * _mut(variant)), -3.0, 3.0),
                log_lr=_clamp(best.genes.log_lr + rng.gauss(0, 0.25 * _mut(variant)), math.log(0.0005), math.log(0.1)),
            )
            for _ in COLORS
        ]
    return rows


def _apply_heterogeneity(players, genes, variant, generation):
    """Wave 10 fixed types and migrants; see docs/hypothesis-lab.md."""
    kind = variant.removeprefix("endo_vb_het_")
    never = {"never1": [3], "never2": [2, 3], "mix": [2]}.get(kind, [])
    zealot = {"over1": [3], "over2": [2, 3], "mix": [3]}.get(kind, [])
    migrant = []
    if generation >= 8:
        migrant = {"invade1": [0], "invade2": [0, 1],
                   "invade_repeat": [generation % 4]}.get(kind, [])
    for i in never + migrant:
        players[i].punisher = False
        players[i].punish_dose = 0.0
    for i in zealot:
        players[i].punisher = True
        players[i].punish_dose = 1.0
        players[i].zealot = True
    for i in migrant:
        genes[i].break_bias = 1.0  # always breaks; genes can spread


def _is_punisher(variant, i, traits):
    if variant in ("frac1",):
        return i < 1
    if variant in ("frac2", "invader_breaker_frac2", "invader_adaptive_frac2"):
        return i < 2
    if variant in ("frac3", "min_mech", "stress_frac3"):
        return i < 3
    if variant == "endogenous" or variant.startswith("endo_"):
        return traits[i] > 0 if variant == "endo_cont" else traits[i]
    return variant in PUNISH_VARIANTS


def _inherits(arm, variant):
    if variant in ("punish_noinherit", "noinherit_punish", "min_mech",
                   "episodic_punish", "continual_noinherit"):
        return False
    return arm in ("continual", "invariant", "continual_punish",
                   "continual_punish25") or variant not in ("base",)


DIRECT = {"endo_self_direct03": 0.03, "endo_self_direct10": 0.10,
          "endo_self_direct30": 0.30,
          "endo_self_protect_trade_direct10": 0.10}
SPLIT = {"endo_self_split05": 0.5, "endo_self_split15": 1.5}
FUND = {"endo_self_fund15", "endo_self_protect_trade_fund15"}
VB_BENEF = {"endo_vb_benef15": 1.5, "endo_vb_benef50": 5.0}
VB_ACTIVE = {"endo_vb_active15": 1.5, "endo_vb_active50": 5.0,
             "endo_vb_active150": 15.0,
             **{f"endo_vb_het_{k}": 5.0 for k in
                ("never1", "never2", "over1", "over2", "mix",
                 "invade1", "invade2", "invade_repeat")},
             **{f"endo_vb_fraud_{k}{a}": 5.0
                for k in ("ambig", "offrec", "collude")
                for a in ("0", "50")}}


def _fraud_indices(variant):
    if variant.startswith("endo_vb_fraud_collude"):
        return (0, 1)
    if variant.startswith("endo_vb_fraud_"):
        return (0,)
    return ()


def _inherit_rule(variant):
    """Wave 14 inherited rule state; see docs/hypothesis-lab.md."""
    if not variant.startswith("endo_inherit_"):
        return None, None, None
    rest = variant.removeprefix("endo_inherit_")
    axis, regime = ("dose", rest.removeprefix("correct_")) \
        if rest.startswith("correct_") else rest.rsplit("_", 1)
    axis = {"target": "alpha", "thresh": "theta"}.get(axis, axis)
    rule = {"dose": 5.0, "alpha": 1.0, "theta": 0.99}
    if not rest.startswith("correct_"):
        rule[axis] = {"dose": 0.5, "alpha": 0.0, "theta": 0.20}[axis]
    return axis, regime, rule


def _rule_error(axis, rule):
    if axis == "dose":
        return abs(math.log2(rule["dose"] / 5.0))
    if axis == "alpha":
        return 1.0 - rule["alpha"]
    return 0.99 - rule["theta"]


def _mutate_rule(axis, value, rng):
    if axis == "dose":
        return value * math.exp(rng.gauss(0, 0.35))
    sd = 0.25 if axis == "alpha" else 0.15
    return _clamp(value + rng.gauss(0, sd), 0.0, 1.0)


def _apply_transfers(players, variant, verify_rng=None, rule=None):
    """Set per-player transfer balances for one generation.

    Self-funded variants are zero-sum by construction: every unit paid to
    a punisher is charged to a punished target or fined breaker, and
    unspent fund money is refunded. Only the external subsidy control
    creates fitness value (net > 0)."""
    for p in players:
        p.transfer_balance = 0.0
    fines = payouts = refunds = 0.0
    if variant.startswith("endo_inherit_"):
        # Wave 14: inherited dose/target rule, zero-sum. Alpha share of
        # the fine pays punishers who acted; the rest pays beneficiaries.
        rule = rule or _inherit_rule(variant)[2]
        charges = [rule["dose"] * p.broken_promises for p in players]
        fines = sum(charges)
        acts = sum(p.punish_acts for p in players)
        victimized = sum(getattr(p, "victimized_promises", 0)
                         for p in players)
        for p, charge in zip(players, charges):
            p.transfer_balance = -charge
            if acts:
                p.transfer_balance += (rule["alpha"] * fines
                                       * p.punish_acts / acts)
            if victimized:
                p.transfer_balance += ((1 - rule["alpha"]) * fines
                                       * getattr(p, "victimized_promises", 0)
                                       / victimized)
        payouts = fines if acts or victimized else 0.0
        if not acts:  # active share refunded to breakers
            refunds = rule["alpha"] * fines
            payouts -= refunds
            for p, charge in zip(players, charges):
                if fines:
                    p.transfer_balance += refunds * charge / fines
    elif variant == "endo_subsidy_scalar":
        for p in players:
            p.transfer_balance = 0.3 * p.punish_acts
        payouts = sum(p.transfer_balance for p in players)
    elif variant in DIRECT:
        dose = DIRECT[variant]
        for p in players:
            p.transfer_balance = dose * (p.punish_acts - p.punished_times)
        fines = payouts = dose * sum(p.punish_acts for p in players)
    elif variant in SPLIT:
        fine = SPLIT[variant]
        fines = fine * sum(p.broken_promises for p in players)
        punishers = [p for p in players if p.punisher]
        for p in players:
            p.transfer_balance = -fine * p.broken_promises
        if punishers:
            payouts = fines
            for p in punishers:
                p.transfer_balance += fines / len(punishers)
        else:
            refunds = fines
            for p in players:
                p.transfer_balance = 0.0
    elif variant in FUND:
        fine = 1.5
        broken = sum(p.broken_promises for p in players)
        acts = sum(p.punish_acts for p in players)
        fines = fine * broken
        payouts = min(fines, 0.3 * acts)
        refunds = fines - payouts
        for p in players:
            p.transfer_balance = -fine * p.broken_promises
            if broken:
                p.transfer_balance += refunds * p.broken_promises / broken
            if acts:
                p.transfer_balance += payouts * p.punish_acts / acts
    elif variant.startswith("endo_vbver"):
        # Wave 10: imperfect, costly verification of the wave-9 design.
        # True breaks flagged w.p. 1-FN, kept promises falsely flagged
        # w.p. FP; fine 5.0 per flag; cost skim burned from the pool.
        m = {k: int(v) / 100 for k, v in
             re.findall(r"(fp|fn|cost)(\d+)", variant)}
        fp, fn, skim = m.get("fp", 0.0), m.get("fn", 0.0), m.get("cost", 0.0)
        rng = verify_rng or random.Random(0)
        flagged_true = flagged_false = missed = 0
        charges = []
        for p in players:
            true_flags = sum(rng.random() >= fn
                             for _ in range(p.broken_promises))
            false_flags = sum(rng.random() < fp
                              for _ in range(getattr(p, "kept_promises", 0)))
            flagged_true += true_flags
            flagged_false += false_flags
            missed += p.broken_promises - true_flags
            charges.append(5.0 * (true_flags + false_flags))
        fines = sum(charges)
        acts = sum(p.punish_acts for p in players)
        for p, charge in zip(players, charges):
            p.transfer_balance = -charge
        if acts:
            cost = skim * fines
            payouts = fines - cost
            for p in players:
                p.transfer_balance += payouts * p.punish_acts / acts
        else:
            cost = 0.0
            refunds = fines
            for p, charge in zip(players, charges):
                p.transfer_balance += charge
        net = sum(p.transfer_balance for p in players)
        return {"fines": fines, "payouts": payouts, "refunds": refunds,
                "net": net, "cost": cost, "flagged_true": flagged_true,
                "flagged_false": flagged_false, "missed": missed}
    elif variant.startswith(("endo_vb_anti", "endo_vb_bribe")):
        # Wave 13: antisocial targeting (agent.py) and/or bribery.
        # A suppressed break charges a 1.0 bribe instead of the 5.0
        # fine; both split among active punishers. Zero-sum.
        m = re.search(r"bribe(\d+)", variant)
        suppress = int(m.group(1)) / 100 if m else 0.0
        rng = verify_rng or random.Random(0)
        acts = sum(p.punish_acts for p in players)
        suppressed = 0
        bribes = 0.0
        charges = []
        for p in players:
            charge = 0.0
            for _ in range(p.broken_promises):
                if acts and rng.random() < suppress:
                    suppressed += 1
                    bribes += 1.0
                    charge += 1.0
                else:
                    charge += 5.0
            charges.append(charge)
        fines = sum(charges)
        for p, charge in zip(players, charges):
            p.transfer_balance = -charge
        if acts:
            payouts = fines
            for p in players:
                p.transfer_balance += payouts * p.punish_acts / acts
        else:
            refunds = fines
            for p, charge in zip(players, charges):
                p.transfer_balance += charge
        net = sum(p.transfer_balance for p in players)
        return {"fines": fines, "payouts": payouts, "refunds": refunds,
                "net": net, "bribes": bribes, "suppressed": suppressed}
    elif variant in VB_BENEF or variant in VB_ACTIVE or variant in (
            "endo_vb_benef_active50", "endo_vb_fundcap50",
            "endo_vb_active50_decay50", "endo_vb_tempt10",
            "endo_vb_counter50"):
        # Verified-breaker charging (wave 9): fines are charged only for
        # ledger broken-promise events; recipients named per variant.
        broken = sum(p.broken_promises for p in players)
        acts = sum(p.punish_acts for p in players)
        if variant == "endo_vb_tempt10":
            charges = [10.0 * getattr(p, "broken_temptation", 0.0)
                       for p in players]
        elif variant == "endo_vb_counter50":
            charges = [5.0 * getattr(p, "eligible_broken_promises", 0)
                       for p in players]
        else:
            dose = VB_BENEF.get(variant, VB_ACTIVE.get(variant, 5.0))
            charges = [dose * p.broken_promises for p in players]
        fines = sum(charges)
        for p, charge in zip(players, charges):
            p.transfer_balance = -charge
        if variant in VB_BENEF:
            payouts = fines
            dose = VB_BENEF[variant]
            for p in players:
                p.transfer_balance += dose * getattr(
                    p, "victimized_promises", 0)
        elif variant == "endo_vb_benef_active50":
            payouts = fines
            for p in players:
                p.transfer_balance += 2.5 * getattr(
                    p, "victimized_promises", 0)
                if acts:
                    p.transfer_balance += 0.5 * fines * p.punish_acts / acts
            if not acts:  # active half refunded to breakers
                refunds = 0.5 * fines
                payouts -= refunds
                for p, charge in zip(players, charges):
                    if fines:
                        p.transfer_balance += refunds * charge / fines
        else:
            if variant == "endo_vb_fundcap50":
                payouts = min(fines, 0.3 * acts)
            elif variant == "endo_vb_active50_decay50":
                payouts = 0.5 * fines if acts else 0.0
            else:
                payouts = fines if acts else 0.0
            refunds = fines - payouts
            for p, charge in zip(players, charges):
                if acts:
                    p.transfer_balance += payouts * p.punish_acts / acts
                if fines:
                    p.transfer_balance += refunds * charge / fines
    net = sum(p.transfer_balance for p in players)
    return {"fines": fines, "payouts": payouts, "refunds": refunds,
            "net": net}


def _fitness(p, variant):
    if variant in ("fitness_vp",):
        return (p.vp_total,)
    if variant.startswith("fitness_vptrades"):
        return (p.vp_total + 0.1 * p.ledger.trades,)
    cost = 0.1 * p.punish_acts if variant == "costly_punish" else 0
    bonus = 0.1 * p.punish_acts if variant == "endo_subsidy" else 0
    if variant == "endo_collective" and p.punisher:
        resolved = p.ledger.kept + p.ledger.broken
        keep = p.ledger.kept / resolved if resolved else 0.0
        bonus += 2.0 * keep * 25  # collective dividend, VP-equivalent/game
    if variant == "endo_subsidy_scalar" or variant.startswith(
            ("endo_self_", "endo_vb_", "endo_vbver", "endo_inherit_")):
        return (p.vp_total + 5 * p.wins + p.transfer_balance,)
    if variant in ("endo_freqsub", "endo_collective_scalar"):
        score = p.vp_total + 5 * p.wins
        if variant == "endo_freqsub":
            frac = sum(q.punisher for q in p._population) / len(p._population)
            score += 0.3 * (1 - frac) * p.punish_acts
        elif p.punisher:
            resolved = p.ledger.kept + p.ledger.broken
            keep = p.ledger.kept / resolved if resolved else 0.0
            score += 2.0 * keep * 25
        return (score,)
    return (p.wins, p.vp_total - cost + bonus)


def _mut(variant):
    return {"mut_low": 0.5, "mut_high": 2.0}.get(variant, 1.0)


def _transform(snap, variant):
    if variant not in ("lossy05", "lossy0", "lossy_readout0"):
        return snap
    out = {}
    for color, values in snap.items():
        v = list(values)
        if variant == "lossy05":
            v[:64] = [x * 0.5 for x in v[:64]]
        elif variant == "lossy0":
            v[:64] = [0.0] * 64
        else:
            v[64:96] = [0.0] * 32
        out[color] = v
    return out


def _clamp(x, lo, hi):
    return max(lo, min(hi, x))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--generations", type=int, default=12)
    ap.add_argument("--games-per-gen", type=int, default=25)
    ap.add_argument("--replicates", type=int, default=8)
    ap.add_argument("--seed", type=int, default=20261207)
    ap.add_argument("--out", default="results")
    ap.add_argument("--pressures", default="1.0",
                    help="comma-separated selection pressures to sweep")
    ap.add_argument("--arms", default=",".join(ARMS))
    ap.add_argument("--variant", default="base")
    args = ap.parse_args()

    arms = args.arms.split(",")
    pressures = [float(x) for x in args.pressures.split(",")]
    jobs = [
        (arm, rep, args.generations, args.games_per_gen, args.seed + rep * 7919, pressure, args.variant)
        for arm in arms for pressure in pressures for rep in range(args.replicates)
    ]
    start = time.time()
    with ProcessPoolExecutor() as pool:
        all_rows = [row for rows in pool.map(_run, jobs) for row in rows]
    elapsed = time.time() - start

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "generations.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(all_rows[0]))
        writer.writeheader()
        writer.writerows(all_rows)
    summary = {
        "config": vars(args),
        "total_games": len(jobs) * args.generations * args.games_per_gen,
        "wall_seconds": round(elapsed, 1),
        "arms": {f"{arm}@{pressure}": _summarize(all_rows, arm, pressure) for arm in arms for pressure in pressures},
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    (out / "chart.svg").write_text(_chart(all_rows))
    print(json.dumps(summary, indent=2))


def _run(job):
    return run_population(*job)


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def _summarize(rows, arm, pressure=1.0):
    mine = [r for r in rows if r["arm"] == arm and r["pressure"] == pressure]
    last_gen = max(r["generation"] for r in mine)
    final = [r for r in mine if r["generation"] >= last_gen - 2]
    return {
        "promise_keep_rate_all": _mean([r["promise_keep_rate"] for r in mine]),
        "promise_keep_rate_final3": _mean([r["promise_keep_rate"] for r in final]),
        "trade_accept_rate_final3": _mean([r["trade_accept_rate"] for r in final]),
        "trades_per_game": sum(r["trades"] for r in mine) / sum(r["games"] for r in mine),
        "promises_resolved": sum(r["kept"] + r["broken"] for r in mine),
        "final_break_bias": _mean([r["mean_break_bias"] for r in final]),
        "final_trust_weight": _mean([r["mean_trust_weight"] for r in final]),
        "final_halflife_scale": _mean([r["mean_halflife_scale"] for r in final]),
        "final_lr": _mean([r["mean_lr"] for r in final]),
        "mean_vp": _mean([r["mean_vp"] for r in final]),
        "win_rate": _mean([r["win_rate"] for r in final]),
        "expired": sum(r["expired"] for r in mine),
        "resolution_rate": _mean([r["resolution_rate"] for r in mine]),
        "keep_rate_all_trades": _mean([r["keep_rate_all_trades"] for r in final]),
        "adoption_final3": _mean([r.get("adoption_fraction") for r in final]),
        "punish_acts_per_game": _mean([r.get("punish_acts_per_game") for r in final]),
        "mechanism_fines_per_game": _mean([r.get("mechanism_fines_per_game") for r in final]),
        "mechanism_payouts_per_game": _mean([r.get("mechanism_payouts_per_game") for r in final]),
        "mechanism_refunds_per_game": _mean([r.get("mechanism_refunds_per_game") for r in final]),
        "mechanism_net_per_game": _mean([r.get("mechanism_net_per_game") for r in final]),
    }


def _chart(rows):
    """Promise-keep rate by generation, one line per arm. Plain SVG."""
    colors = {"frozen": "#888", "episodic": "#36c", "continual": "#c33", "invariant": "#282", "continual_noinherit": "#93c", "continual_punish": "#c60", "continual_punish25": "#fa0"}
    gens = sorted({r["generation"] for r in rows})
    w, h, pad = 720, 420, 56
    def x(g): return pad + g * (w - 2 * pad) / max(1, max(gens))
    def y(v): return h - pad - v * (h - 2 * pad)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">',
             f'<rect width="{w}" height="{h}" fill="white"/>',
             f'<text x="{pad}" y="28" font-family="sans-serif" font-size="16">'
             'Promise-keep rate by generation</text>']
    for v in (0, 0.25, 0.5, 0.75, 1.0):
        parts.append(f'<line x1="{pad}" y1="{y(v)}" x2="{w-pad}" y2="{y(v)}" stroke="#ddd"/>'
                     f'<text x="8" y="{y(v)+4}" font-family="sans-serif" font-size="11">{v:.2f}</text>')
    for arm in ARMS:
        pts = []
        for g in gens:
            v = _mean([r["promise_keep_rate"] for r in rows
                       if r["arm"] == arm and r["generation"] == g])
            if v is not None:
                pts.append(f"{x(g):.1f},{y(v):.1f}")
        parts.append(f'<polyline fill="none" stroke="{colors.get(arm, "#000")}" stroke-width="2.5" '
                     f'points="{" ".join(pts)}"/>')
        ly = 52 + 18 * ARMS.index(arm)
        parts.append(f'<line x1="{w-170}" y1="{ly-4}" x2="{w-140}" y2="{ly-4}" '
                     f'stroke="{colors.get(arm, "#000")}" stroke-width="2.5"/>'
                     f'<text x="{w-132}" y="{ly}" font-family="sans-serif" font-size="12">{arm}</text>')
    parts.append(f'<text x="{w//2-40}" y="{h-12}" font-family="sans-serif" font-size="12">generation</text></svg>')
    return "\n".join(parts)


if __name__ == "__main__":
    main()
