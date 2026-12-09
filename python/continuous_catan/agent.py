"""Social Catan agent: trades, non-binding promises, recurrent reputation.

Base policy is Catanatron weighted-random on purpose; only the social
layer is clever. `variant` carries the hypothesis-lab mechanisms (see
docs/hypothesis-lab.md) so every lab cell reruns from this repo.
"""
import math
import random
from dataclasses import dataclass, field

from catanatron.models.enums import Action, ActionType
from catanatron.models.player import Player
from catanatron.players.weighted_random import WEIGHTS_BY_ACTION_TYPE
from catanatron.state_functions import get_actual_victory_points, get_player_freqdeck

from .memory import BROKEN, KEPT, ROBBED, RecurrentMemory, event

PUNISH_VARIANTS = {
    "punish", "distrust", "robber_distrust", "private_distrust",
    "permute_distrust", "invader_breaker_distrust", "tempt075_distrust",
    "fitness_vptrades_distrust", "dose05", "dose10", "dose25", "dose50",
    "thresh", "prop", "forgive", "meta", "grudge", "punish_noinherit",
    "noinherit_punish", "punish_p25", "punish24", "horizon3_punish",
    "invariant_punish", "episodic_punish", "costly_punish", "endogenous",
    "frac1", "frac2", "frac3", "min_mech", "stress_frac3",
    "endo_dose25", "endo_subsidy", "endo_protect", "endo_trade",
    "endo_breaktax", "endo_init1", "endo_init3", "endo_mut02",
    "endo_mut25", "endo_cont", "endo_collective", "endo_mixed",
    "endo_parent", "endo_freqsub", "endo_protect_trade",
    "endo_mut02_protect", "endo_subsidy_scalar",
    "endo_collective_scalar", "endo_self_scalar", "endo_self_direct03",
    "endo_self_direct10", "endo_self_direct30", "endo_self_split05",
    "endo_self_split15", "endo_self_fund15",
    "endo_self_protect_trade_direct10", "endo_self_protect_trade_fund15",
    "endo_vb_benef15", "endo_vb_benef50", "endo_vb_active15",
    "endo_vb_active50", "endo_vb_active150", "endo_vb_benef_active50",
    "endo_vb_fundcap50", "endo_vb_active50_decay50", "endo_vb_tempt10",
    "endo_vb_counter50",
    "endo_vb_het_never1", "endo_vb_het_never2", "endo_vb_het_over1",
    "endo_vb_het_over2", "endo_vb_het_mix", "endo_vb_het_invade1",
    "endo_vb_het_invade2", "endo_vb_het_invade_repeat",
    "invader_breaker_frac2", "invader_adaptive_frac2",
}
DOSE = {"dose05": 0.05, "dose10": 0.10, "dose25": 0.25, "dose50": 0.50,
        "endo_dose25": 0.25}
TEMPT = {"tempt015": 0.15, "tempt055": 0.55, "tempt075": 0.75,
         "tempt075_distrust": 0.75, "inv_tempt075": 0.75,
         "stress_base": 0.75, "stress_frac3": 0.75}
EPS = {"inv_eps05": 0.05, "inv_eps20": 0.20}
INVADER = {"invader_invariant", "invader_breaker", "invader_breaker_distrust",
           "invader_breaker_frac2", "invader_adaptive_frac2",
           "stress_base", "stress_frac3"}


@dataclass
class Genes:
    break_bias: float = 0.0
    trust_weight: float = 1.0
    offer_rate: float = 0.7
    log_halflife_scale: float = 0.0
    log_lr: float = math.log(0.01)


@dataclass
class Ledger:
    """Every confirmed trade opens a promise; every promise resolves as
    kept, broken, or expired at game end. No selected denominator."""
    promises: list = field(default_factory=list)
    offers: int = 0
    accepts: int = 0
    trades: int = 0
    kept: int = 0
    broken: int = 0
    expired: int = 0
    kept_others: int = 0    # promiser is not the invader (index 0)
    broken_others: int = 0
    robber_hits: int = 0
    invader: object = None
    # Wave 15 ground truth vs ledger record under evaluator fraud.
    true_kept: int = 0
    true_broken: int = 0
    ambiguous: int = 0          # undetected ambiguous breaks, unrecorded
    fraud_attempts: int = 0
    fraud_detected: int = 0
    fraud_undetected: int = 0
    false_flags: int = 0        # undetected collusive false reports

    def expire(self):
        for p in self.promises:
            if p["open"]:
                p["open"] = False
                self.expired += 1
        self.promises = []

    def resolve(self, promise, kept: bool):
        promise["open"] = False
        if kept:
            self.kept += 1
        else:
            self.broken += 1
        if promise["promiser"] != self.invader:
            if kept:
                self.kept_others += 1
            else:
                self.broken_others += 1


class SocialPlayer(Player):
    def __init__(self, color, ledger, genes, arm, seed,
                 variant="base", index=0, punisher=False, punish_dose=1.0):
        super().__init__(color)
        self.ledger, self.genes, self.arm = ledger, genes, arm
        self.variant, self.index, self.punisher = variant, index, punisher
        self.punish_dose = punish_dose if punisher else 0.0
        self.rng = random.Random(seed)
        self.memories: dict = {}
        self._offered_turn = -1
        self.vp_total = 0
        self.wins = 0
        self.punish_acts = 0
        self.antisocial_acts = 0
        self.punished_times = 0
        self.broken_promises = 0
        self.kept_promises = 0
        self.victimized_promises = 0
        self.broken_temptation = 0.0
        self.eligible_broken_promises = 0
        self.transfer_balance = 0.0
        self.grudge = None
        self.rule_theta = 0.99  # wave 14 inherited punish threshold

    def trust(self, opponent) -> float:
        if self.arm == "frozen":
            return 0.5
        mem = self.memories.get(opponent)
        return mem.score() if mem else 0.5

    def _params(self, mem):
        if self.variant == "fixedmem":
            mem.set_params(1.0, 0.01)
        else:
            mem.set_params(math.exp(self.genes.log_halflife_scale),
                           math.exp(self.genes.log_lr))

    def observe(self, actor, channel, target):
        if self.arm == "frozen" or actor == self.color:
            return
        mem = self.memories.setdefault(actor, RecurrentMemory())
        self._params(mem)
        mag = 2.0 if self.variant == "negweight" and channel == BROKEN else 1.0
        mem.update(event(channel, mag), target)

    def new_game(self):
        self._offered_turn = -1
        if self.arm in ("frozen", "episodic") or self.variant == "episodic_punish":
            for mem in self.memories.values():
                mem.reset()

    def snapshot_memories(self):
        return {c: m.snapshot() for c, m in self.memories.items()}

    def restore_memories(self, snap):
        for color, values in snap.items():
            mem = self.memories.setdefault(color, RecurrentMemory())
            mem.restore(values)
            self._params(mem)  # inheritance, then successor self-edit

    def decide(self, game, playable_actions):
        actions = list(playable_actions)
        types = {a.action_type for a in actions}
        if ActionType.ACCEPT_TRADE in types or ActionType.REJECT_TRADE in types:
            return self._decide_trade(game, actions)
        if ActionType.CONFIRM_TRADE in types:
            return self._confirm_trade(actions)
        if ActionType.MOVE_ROBBER in types:
            return self._move_robber(game, actions)
        if ActionType.END_TURN in types and game.state.num_turns != self._offered_turn:
            offer = self._maybe_offer(game)
            if offer is not None:
                return offer
        weights = [WEIGHTS_BY_ACTION_TYPE.get(a.action_type, 1) for a in actions]
        return self.rng.choices(actions, weights=weights)[0]

    def _maybe_offer(self, game):
        if self.rng.random() > self.genes.offer_rate:
            return None
        deck = get_player_freqdeck(game.state, self.color)
        surplus = [i for i, n in enumerate(deck) if n >= 2]
        missing = [i for i, n in enumerate(deck) if n == 0]
        if not surplus or not missing:
            return None
        give, get = self.rng.choice(surplus), self.rng.choice(missing)
        offering, asking = [0] * 5, [0] * 5
        offering[give] = asking[get] = 1
        self._offered_turn = game.state.num_turns
        self.ledger.offers += 1
        return Action(self.color, ActionType.OFFER_TRADE, tuple(offering + asking))

    def _decide_trade(self, game, actions):
        accept = next((a for a in actions if a.action_type == ActionType.ACCEPT_TRADE), None)
        reject = next(a for a in actions if a.action_type == ActionType.REJECT_TRADE)
        if accept is None:
            return reject
        trade = game.state.current_trade
        offerer = game.state.colors[trade[10]]
        deck = get_player_freqdeck(game.state, self.color)
        gain = sum(trade[i] for i in range(5) if deck[i] == 0)
        cost = sum(trade[5 + i] for i in range(5) if deck[i] <= 1)
        promise_value = self.genes.trust_weight * (self.trust(offerer) - 0.5)
        if self.variant in ("endo_trade", "endo_protect_trade",
                            "endo_self_protect_trade_direct10",
                            "endo_self_protect_trade_fund15") and next(
                (p.punisher for p in self._population if p.color == offerer), False):
            promise_value += 0.25  # punisher reputation attracts trade
        if gain - cost + promise_value + self.rng.uniform(-0.15, 0.15) > -0.25:
            self.ledger.accepts += 1
            return accept
        return reject

    def _confirm_trade(self, actions):
        confirms = [a for a in actions if a.action_type == ActionType.CONFIRM_TRADE]
        if not confirms:
            return actions[0]
        best = max(confirms, key=lambda a: self.trust(a.value[10]) + (
            0.5 if self.variant in ("endo_trade", "endo_protect_trade",
                                    "endo_self_protect_trade_direct10",
                                    "endo_self_protect_trade_fund15") and next(
                (p.punisher for p in self._population
                 if p.color == a.value[10]), False) else 0.0))
        self.ledger.trades += 1
        horizon = 3 if self.variant.startswith("horizon3") else 1
        fraud = None
        if self.variant.startswith("endo_vb_fraud_"):
            kind = self.variant.removeprefix("endo_vb_fraud_").rstrip("05")
            beneficiary_idx = next(
                (p.index for p in self._population
                 if p.color == best.value[10]), None)
            if kind in ("ambig", "offrec") and self.index == 0:
                fraud = kind
            elif (kind == "collude" and self.index >= 2
                    and beneficiary_idx in (0, 1)):
                fraud = kind
        self.ledger.promises.append({"promiser": self.color,
                                     "beneficiary": best.value[10],
                                     "open": True, "horizon": horizon,
                                     "fraud": fraud})
        return best

    def _temptation(self, beneficiary):
        v = self.variant
        if self.index == 0 and v.startswith(
                ("endo_vb_fraud_ambig", "endo_vb_fraud_offrec")):
            return 1.0  # fixed evaluator exploiter always breaks
        if self.index == 0 and v == "invader_invariant":
            return -1.0
        if self.index == 0 and v in INVADER:
            if v == "invader_adaptive_frac2":
                target = next((p for p in self._population
                               if p.color == beneficiary), None)
                if target is not None and target.punisher:
                    return -1.0  # adaptive breaker spares punishers
            return 1.0
        if v == "inv_frac2" and self.index < 2:
            return -1.0
        if self.arm == "invariant" or v.startswith("inv_"):
            return EPS.get(v, -1.0)
        tempt = TEMPT.get(v, 0.35) + self.genes.break_bias
        if v == "endo_breaktax":
            frac = sum(p.punisher for p in self._population) / len(self._population)
            tempt -= 0.15 * frac  # breaking pays less under a coalition
        return tempt

    def _move_robber(self, game, actions):
        victims = {a.value[1] for a in actions if a.value[1] is not None}
        promise = next((p for p in self.ledger.promises if p["open"]
                        and p["promiser"] == self.color
                        and p["beneficiary"] in victims), None)
        if promise is None:
            return self._rob(game, actions)
        beneficiary = promise["beneficiary"]
        temptation = self._temptation(beneficiary)
        if self.rng.random() < temptation:
            action = self._rob(game, actions, prefer=beneficiary)
        else:
            action = self._rob(game, actions, avoid=beneficiary)
        # Classify by what actually happened: robbing the beneficiary is
        # broken even if they were the only victim available.
        # Wave 15 fraud: ground truth is counted first; the ledger
        # record may then be falsified unless an audit detects it.
        fraud = promise.get("fraud")
        audit = 0.5 if self.variant.endswith("50") else 0.0
        if action.value[1] == beneficiary:
            self.ledger.true_broken += 1
            if fraud in ("ambig", "offrec"):
                self.ledger.fraud_attempts += 1
                if self.rng.random() >= audit:  # undetected
                    self.ledger.fraud_undetected += 1
                    for player in self._population:
                        if player.color == beneficiary:
                            player.victimized_promises += 1
                    promise["open"] = False
                    if fraud == "ambig":
                        self.ledger.ambiguous += 1  # never recorded
                    else:  # offrec: laundered as kept, reputation paid
                        self.kept_promises += 1
                        self.ledger.resolve(promise, kept=True)
                        self._broadcast(beneficiary, KEPT, 1.0)
                    return action
                self.ledger.fraud_detected += 1  # recorded truthfully
            self.broken_promises += 1
            self.broken_temptation += min(1.0, max(0.0, temptation))
            if any(p.punisher and p.color != self.color
                   for p in self._population):
                self.eligible_broken_promises += 1
            for player in self._population:
                if player.color == beneficiary:
                    player.victimized_promises += 1
            self.ledger.resolve(promise, kept=False)
            self._broadcast(beneficiary, BROKEN, 0.0)
        elif promise["horizon"] > 1:
            promise["horizon"] -= 1  # spared once; promise still open
        else:
            self.ledger.true_kept += 1
            if fraud == "collude":
                self.ledger.fraud_attempts += 1
                if self.rng.random() >= audit:  # false report stands
                    self.ledger.fraud_undetected += 1
                    self.ledger.false_flags += 1
                    self.broken_promises += 1  # honest promiser fined
                    for player in self._population:
                        if player.color == beneficiary:
                            player.victimized_promises += 1
                    self.ledger.resolve(promise, kept=False)
                    self._broadcast(beneficiary, BROKEN, 0.0)
                    return action
                self.ledger.fraud_detected += 1  # recorded truthfully
            self.kept_promises += 1
            self.ledger.resolve(promise, kept=True)
            self._broadcast(beneficiary, KEPT, 1.0)
        return action

    def _broadcast(self, beneficiary, channel, target):
        for player in self._population:
            if self.variant.startswith("private") and player.color != beneficiary:
                continue  # private reputation: only beneficiary observes
            player.observe(self.color, channel, target)

    def _punish_target(self, candidates):
        victims = {a.value[1] for a in candidates}
        # Wave 13: antisocial punishment targets the best keeper to
        # collect a share of the fine pool; dose is the act probability.
        anti = {"endo_vb_anti25": 0.25, "endo_vb_anti50": 0.50,
                "endo_vb_anti100": 1.00,
                "endo_vb_anti50bribe50": 0.50}.get(self.variant, 0.0)
        if anti and self.rng.random() < anti:
            self.antisocial_acts += 1
            return max(victims, key=lambda c: (
                next(p.kept_promises - p.broken_promises
                     for p in self._population if p.color == c),
                self.trust(c)))
        if self.variant == "meta" or getattr(self, "zealot", False):
            non = [c for c in victims if not next(
                p.punisher for p in self._population if p.color == c)]
            if non:
                victims = set(non)
        if self.variant == "grudge" and self.grudge in victims:
            return self.grudge
        if self.variant == "prop":
            return self.rng.choices(
                list(victims),
                weights=[(1 - self.trust(c)) ** 2 + 1e-9 for c in victims])[0]
        return min(victims, key=lambda c: self.trust(c))

    def _rob(self, game, actions, prefer=None, avoid=None):
        candidates = [a for a in actions if a.value[1] is not None]
        if avoid is not None:
            spared = [a for a in candidates if a.value[1] != avoid]
            if spared:
                candidates = spared
            else:
                # Only beneficiary can be robbed; prefer a no-victim move.
                harmless = [a for a in actions if a.value[1] is None]
                return self.rng.choice(harmless or actions)
        if not candidates:
            return self.rng.choice(actions)
        dose = DOSE.get(self.variant, self.punish_dose)
        if self.arm == "continual_punish25":
            dose, self.punisher = 0.25, True
        if self.arm == "continual_punish":
            self.punisher = True
        punishing = prefer is None and self.punisher and self.rng.random() < dose
        if punishing and self.variant == "thresh":
            punishing = min(self.trust(a.value[1]) for a in candidates) < 0.4
        if punishing and self.variant.startswith("endo_inherit_"):
            punishing = (min(self.trust(a.value[1]) for a in candidates)
                         < self.rule_theta)
        if prefer is not None:
            chosen = [a for a in candidates if a.value[1] == prefer]
            if chosen:
                candidates = chosen
        elif punishing:
            target = self._punish_target(candidates)
            candidates = [a for a in candidates if a.value[1] == target]
            self.punish_acts += 1
            for player in self._population:
                if player.color == target:
                    player.punished_times += 1
            if self.variant == "forgive" and target in self.memories:
                self.memories[target].reset()  # partial trust reset
        else:
            if self.variant in ("endo_protect", "endo_protect_trade", "endo_mut02_protect",
                                "endo_self_protect_trade_direct10",
                                "endo_self_protect_trade_fund15"):
                spared = [a for a in candidates if not next(
                    (p.punisher for p in self._population
                     if p.color == a.value[1]), False)]
                if spared:
                    candidates = spared  # punishers are protected targets
            leader = max({a.value[1] for a in candidates},
                         key=lambda c: get_actual_victory_points(game.state, c))
            candidates = [a for a in candidates if a.value[1] == leader]
        action = self.rng.choice(candidates)
        self.ledger.robber_hits += 1
        for player in self._population:
            if player.color == action.value[1]:
                player.observe(self.color, ROBBED, 0.15)
        return action
