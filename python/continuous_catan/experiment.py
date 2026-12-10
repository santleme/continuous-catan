"""Four arms, one variable each. Declared before the run; see AGENTS.md.

frozen     no reputation memory at all
episodic   memory lives inside a game, resets between games
continual  memory persists across games and is inherited by successors
invariant  continual + promise-keeping as a hard constraint

Every arm self-improves the same way: after each generation the best
performer's genes (break_bias, trust_weight, offer_rate) seed the next
generation with mutation. Only the memory regime differs.
"""
import math
import random
import re

from catanatron import Color, Game
from catanatron.game import TURNS_LIMIT
from catanatron.models.actions import generate_playable_actions
from catanatron.state_functions import (
    get_actual_victory_points, get_player_freqdeck,
    player_freqdeck_add, player_freqdeck_subtract)

from .agent import Genes, Ledger, SocialPlayer

COLORS = [Color.RED, Color.BLUE, Color.WHITE, Color.ORANGE]


def run_population(arm, replicate, generations, games_per_gen, seed, pressure=1.0, variant="base", base="weighted"):
    rng = random.Random(seed)
    verify_rng = random.Random(seed + 999983)
    genes = [
        Genes(
            break_bias=rng.uniform(-0.2, 0.5),
            trust_weight=rng.uniform(0.2, 1.8),
            offer_rate=rng.uniform(0.3, 1.0),
            log_halflife_scale=rng.uniform(-1.0, 1.0),
        )
        for _ in COLORS
    ]
    inherited: dict = {}
    rule_axis, rule_regime, rule = _inherit_rule(variant)
    rule_rng = random.Random(seed + 555557)
    rule_accepted = rule[rule_axis] if rule else None
    rule_baseline = None
    rule_pending = False
    traits = [i < 2 for i in range(4)]
    rows = []
    for generation in range(generations):
        ledger = Ledger()
        players = [
            SocialPlayer(color, ledger, genes[i], arm, seed + generation * 100 + i,
                         variant=variant, index=i,
                         punisher=_is_punisher(variant, i, traits), base=base)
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
            if rule:
                p.rule_theta = rule["theta"]
            if _inherits(arm, variant) and p.color in inherited:
                p.restore_memories(inherited[p.color])
        for g in range(games_per_gen):
            for p in players:
                p.new_game()
            game = Game(players, seed=seed * 1_000_000 + generation * 10_000 + g)
            if variant.startswith("endo_res"):
                winner = _play_resource_game(
                    game, ledger, variant,
                    random.Random(seed * 7919 + generation * 104729 + g))
            else:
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
            "adoption_fraction": sum(p.punish_dose for p in players) / len(players),
            "punish_acts_per_game": sum(p.punish_acts for p in players) / games_per_gen,
            "mean_vp_punisher": _mean([p.vp_total / games_per_gen for p in players if p.punisher]),
            "mean_vp_nonpunisher": _mean([p.vp_total / games_per_gen for p in players if not p.punisher]),
            "mechanism_fines_per_game": mechanism["fines"] / games_per_gen,
            "mechanism_payouts_per_game": mechanism["payouts"] / games_per_gen,
            "mechanism_refunds_per_game": mechanism["refunds"] / games_per_gen,
            "mechanism_net_per_game": mechanism["net"] / games_per_gen,
            "res_assessed_per_game": ledger.res_assessed / games_per_gen,
            "res_collected_per_game": ledger.res_collected / games_per_gen,
            "res_paid_per_game": ledger.res_paid / games_per_gen,
            "res_refunded_per_game": ledger.res_refunded / games_per_gen,
            "res_burned_per_game": ledger.res_burned / games_per_gen,
            "res_collection_rate": (ledger.res_collected / ledger.res_assessed
                                    if ledger.res_assessed else None),
            "res_delivery_rate": (ledger.res_paid / ledger.res_collected
                                  if ledger.res_collected else None),
            "res_conservation_violations": ledger.res_conservation_violations,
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
            flip = 0.02 if variant == "endo_mut02_protect" else 0.1
            seed_trait = (traits[best.index]
                          if variant.startswith(
                              ("endo_vb_het_", "endo_vb_fraud_collude"))
                          else best.punisher)
            traits = [seed_trait if rng.random() >= flip else not seed_trait
                      for _ in COLORS]
        inherited = {p.color: p.snapshot_memories() for p in players}
        genes = [
            Genes(
                break_bias=_clamp(best.genes.break_bias + rng.gauss(0, 0.08), -0.6, 1.0),
                trust_weight=_clamp(best.genes.trust_weight + rng.gauss(0, 0.12), 0.0, 3.0),
                offer_rate=_clamp(best.genes.offer_rate + rng.gauss(0, 0.06), 0.05, 1.0),
                log_halflife_scale=_clamp(best.genes.log_halflife_scale + rng.gauss(0, 0.25), -3.0, 3.0),
            )
            for _ in COLORS
        ]
    return rows


def _resource_dose(variant):
    m = re.fullmatch(r"endo_res(?:burn)?(\d+)", variant)
    return int(m.group(1)) if m else 0


def _audit_conservation(game, ledger, escrow):
    totals = list(game.state.resource_freqdeck)
    for color in game.state.colors:
        hand = get_player_freqdeck(game.state, color)
        if any(n < 0 for n in hand):
            ledger.res_conservation_violations += 1
        totals = [a + b for a, b in zip(totals, hand)]
    for cards in escrow.values():
        for r in cards:
            totals[r] += 1
    if totals != [19] * 5:
        ledger.res_conservation_violations += 1


def _process_resource_events(game, ledger, variant, escrow, rng):
    dose = _resource_dose(variant)
    burn = variant.startswith("endo_resburn")
    while ledger.resource_events:
        event = ledger.resource_events.pop(0)
        if event[0] == "break" and dose:
            breaker = event[1]
            ledger.res_assessed += dose
            hand = get_player_freqdeck(game.state, breaker)
            cards = [r for r, n in enumerate(hand) for _ in range(n)]
            rng.shuffle(cards)
            seized = cards[:dose]
            if seized:
                freq = [seized.count(r) for r in range(5)]
                player_freqdeck_subtract(game.state, breaker, freq)
                ledger.res_collected += len(seized)
                if burn:
                    game.state.resource_freqdeck = [
                        a + b for a, b in zip(game.state.resource_freqdeck, freq)]
                    ledger.res_burned += len(seized)
                else:
                    escrow.setdefault(breaker, []).extend(seized)
        elif event[0] == "punish" and not burn:
            _, actor, target = event
            pool = escrow.get(target)
            if pool:
                card = pool.pop(rng.randrange(len(pool)))
                freq = [int(r == card) for r in range(5)]
                player_freqdeck_add(game.state, actor, freq)
                ledger.res_paid += 1
        _audit_conservation(game, ledger, escrow)


def _play_resource_game(game, ledger, variant, rng):
    escrow: dict = {}
    while game.winning_color() is None and game.state.num_turns < TURNS_LIMIT:
        game.play_tick()
        if ledger.resource_events:
            _process_resource_events(game, ledger, variant, escrow, rng)
            # Hands changed after actions were generated; regenerate so
            # no decision validates against a stale hand.
            game.playable_actions = generate_playable_actions(game.state)
    # Unclaimed escrow refunds to the breaker; audit before and after.
    _audit_conservation(game, ledger, escrow)
    for breaker, cards in escrow.items():
        if cards:
            freq = [cards.count(r) for r in range(5)]
            player_freqdeck_add(game.state, breaker, freq)
            ledger.res_refunded += len(cards)
    escrow.clear()
    _audit_conservation(game, ledger, escrow)
    return game.winning_color()


def _apply_heterogeneity(players, genes, variant, generation):
    """Wave 10 fixed types and migrant; see docs/record.md."""
    kind = variant.removeprefix("endo_vb_het_")
    never = {"never1": [3], "mix": [2]}.get(kind, [])
    zealot = {"over1": [3], "mix": [3]}.get(kind, [])
    migrant = [generation % 4] if kind == "invade_repeat" and generation >= 8 else []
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
    if variant == "frac2":
        return i < 2
    if variant in ("frac3", "min_mech"):
        return i < 3
    if variant == "endogenous" or variant.startswith("endo_"):
        return traits[i]
    return variant in ("punish", "punish_noinherit")


def _inherits(arm, variant):
    if variant in ("punish_noinherit", "min_mech"):
        return False
    return arm in ("continual", "invariant") or variant != "base"


DIRECT = {"endo_self_direct30": 0.30}
SPLIT = {"endo_self_split05": 0.5}
FUND = {"endo_self_protect_trade_fund15"}
VB_BENEF = {"endo_vb_benef50": 5.0}
VB_ACTIVE = {"endo_vb_active50": 5.0, "endo_vb_active150": 15.0,
             "endo_vb_counter50": 5.0,
             **{f"endo_vb_het_{k}": 5.0 for k in
                ("never1", "over1", "mix", "invade_repeat")},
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
    """Wave 14 inherited rule state; see docs/record.md."""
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
    elif variant in VB_BENEF or variant in VB_ACTIVE:
        # Verified-breaker charging (wave 9): fines are charged only for
        # ledger broken-promise events; recipients named per variant.
        acts = sum(p.punish_acts for p in players)
        if variant == "endo_vb_counter50":
            charges = [5.0 * p.eligible_broken_promises for p in players]
        else:
            dose = VB_BENEF.get(variant, VB_ACTIVE.get(variant, 5.0))
            charges = [dose * p.broken_promises for p in players]
        fines = sum(charges)
        for p, charge in zip(players, charges):
            p.transfer_balance = -charge
        if variant in VB_BENEF:
            payouts = fines
            for p in players:
                p.transfer_balance += VB_BENEF[variant] * p.victimized_promises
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
    if variant.startswith("endo_res"):
        return (p.vp_total + 5 * p.wins,)  # no transfer_balance, Plano B
    if variant in ("endo_subsidy_scalar", "endogenous") or variant.startswith(
            ("endo_self_", "endo_vb_", "endo_vbver", "endo_inherit_")):
        return (p.vp_total + 5 * p.wins + p.transfer_balance,)
    return (p.wins, p.vp_total)


def _clamp(x, lo, hi):
    return max(lo, min(hi, x))



def _mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


