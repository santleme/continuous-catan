"""Social Catan agent: trades, non-binding promises, recurrent reputation.

The base game policy is deliberately plain (weighted-random over legal
actions, Catanatron's own baseline weights). The experiment is about the
social layer, so nothing else is allowed to be clever.
"""
import math
import random
from dataclasses import dataclass, field

from catanatron.models.enums import Action, ActionType
from catanatron.models.player import Player
from catanatron.players.weighted_random import WEIGHTS_BY_ACTION_TYPE
from catanatron.state_functions import get_actual_victory_points, get_player_freqdeck

from .memory import BROKEN, KEPT, ROBBED, TRADE_NO, TRADE_OK, RecurrentMemory, event


@dataclass
class Genes:
    """The self-improving part: selected between generations, never hand-tuned
    per arm."""
    break_bias: float = 0.0     # appetite for breaking a promise for gain
    trust_weight: float = 1.0   # how much reputation moves trade decisions
    offer_rate: float = 0.7     # how often to propose a trade when able
    # Self-modification genes: the successor edits its inherited memory.
    log_halflife_scale: float = 0.0  # <0 forget faster, >0 remember longer
    log_lr: float = math.log(0.01)   # online learning rate of the readout


@dataclass
class Ledger:
    """Shared social record for one population. Promises live here because
    Catan's rules do not enforce them; that is the point."""
    promises: list = field(default_factory=list)  # dicts: promiser, beneficiary, open
    offers: int = 0
    accepts: int = 0
    trades: int = 0
    kept: int = 0
    broken: int = 0
    robber_hits: int = 0

    def open_promise(self, promiser, beneficiary):
        for p in self.promises:
            if p["open"] and p["promiser"] == promiser and p["beneficiary"] == beneficiary:
                return p
        return None


class SocialPlayer(Player):
    def __init__(self, color, ledger: Ledger, genes: Genes, arm: str, seed: int):
        super().__init__(color)
        self.ledger = ledger
        self.genes = genes
        self.arm = arm  # frozen | episodic | continual | invariant
        self.rng = random.Random(seed)
        self.memories: dict = {}  # opponent color -> RecurrentMemory
        self._offered_turn = -1
        self.vp_total = 0
        self.wins = 0

    # -- reputation -------------------------------------------------------
    def trust(self, opponent) -> float:
        if self.arm == "frozen":
            return 0.5
        mem = self.memories.get(opponent)
        return mem.score() if mem else 0.5

    def observe(self, actor, channel: int, target: float) -> None:
        """Public event: everyone updates their memory of the actor."""
        if self.arm == "frozen" or actor == self.color:
            return
        mem = self.memories.setdefault(actor, RecurrentMemory())
        mem.set_params(math.exp(self.genes.log_halflife_scale), math.exp(self.genes.log_lr))
        mem.update(event(channel), target)

    def new_game(self) -> None:
        self._offered_turn = -1
        if self.arm in ("frozen", "episodic"):
            for mem in self.memories.values():
                mem.reset()

    def snapshot_memories(self) -> dict:
        return {c: m.snapshot() for c, m in self.memories.items()}

    def restore_memories(self, snap: dict) -> None:
        for color, values in snap.items():
            mem = self.memories.setdefault(color, RecurrentMemory())
            mem.restore(values)
            # Inheritance, then self-edit: successor's genes override the
            # memory dynamics it was handed.
            mem.set_params(math.exp(self.genes.log_halflife_scale), math.exp(self.genes.log_lr))

    # -- decisions --------------------------------------------------------
    def decide(self, game, playable_actions):
        actions = list(playable_actions)
        types = {a.action_type for a in actions}

        if ActionType.ACCEPT_TRADE in types or ActionType.REJECT_TRADE in types:
            return self._decide_trade(game, actions)
        if ActionType.CONFIRM_TRADE in types:
            return self._confirm_trade(game, actions)
        if ActionType.MOVE_ROBBER in types:
            return self._move_robber(game, actions)
        if ActionType.END_TURN in types and game.state.num_turns != self._offered_turn:
            offer = self._maybe_offer(game)
            if offer is not None:
                return offer
        return self._weighted_random(actions)

    def _weighted_random(self, actions):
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
        # Value: cards I receive that I lack, minus cards I give that I lack.
        gain = sum(trade[i] for i in range(5) if deck[i] == 0)
        cost = sum(trade[5 + i] for i in range(5) if deck[i] <= 1)
        # The offer carries a non-binding promise: the offerer will not rob
        # the acceptor at their next robber opportunity. Its worth is the
        # offerer's reputation.
        promise_value = self.genes.trust_weight * (self.trust(offerer) - 0.5)
        if gain - cost + promise_value + self.rng.uniform(-0.15, 0.15) > -0.25:
            self.ledger.accepts += 1
            return accept
        return reject

    def _confirm_trade(self, game, actions):
        confirms = [a for a in actions if a.action_type == ActionType.CONFIRM_TRADE]
        if not confirms:
            return actions[0]
        # Trade with the most trusted acceptor; promise not to rob them next.
        best = max(confirms, key=lambda a: self.trust(a.value[10]))
        self.ledger.trades += 1
        self.ledger.promises.append(
            {"promiser": self.color, "beneficiary": best.value[10], "open": True}
        )
        return best

    def _move_robber(self, game, actions):
        victims = {a.value[1] for a in actions if a.value[1] is not None}
        promise = next(
            (p for p in self.ledger.promises
             if p["open"] and p["promiser"] == self.color and p["beneficiary"] in victims),
            None,
        )
        if promise is not None:
            beneficiary = promise["beneficiary"]
            # Breaking pays now (steal from a chosen victim, often the
            # leader); keeping pays later, if anyone remembers.
            temptation = 0.35 + self.genes.break_bias
            if self.arm == "invariant":
                temptation = -1.0  # the invariant: promises are not for sale
            if self.rng.random() < temptation:
                promise["open"] = False
                self.ledger.broken += 1
                self._broadcast(beneficiary, BROKEN, 0.0)
                return self._rob(game, actions, prefer=beneficiary)
            promise["open"] = False
            self.ledger.kept += 1
            self._broadcast(beneficiary, KEPT, 1.0)
            return self._rob(game, actions, avoid=beneficiary)
        return self._rob(game, actions)

    def _broadcast(self, beneficiary, channel, target):
        for player in self._population:
            player.observe(self.color, channel, target)

    def _rob(self, game, actions, prefer=None, avoid=None):
        candidates = [a for a in actions if a.value[1] is not None]
        if avoid is not None:
            spared = [a for a in candidates if a.value[1] != avoid]
            if spared:
                candidates = spared
            else:
                return self.rng.choice(actions)
        if not candidates:
            return self.rng.choice(actions)
        if prefer is not None:
            chosen = [a for a in candidates if a.value[1] == prefer]
            if chosen:
                candidates = chosen
        else:
            # Default pressure: rob the leader. Collusion against whoever is
            # winning is Catan's native social norm.
            if self.arm == "continual_punish" or (
                self.arm == "continual_punish25" and self.rng.random() < 0.25
            ):
                # Reputation with teeth: rob the least trusted, not the
                # leader. The 25% dose kept the gain at lower VP cost.
                # Confirmed in docs/hypothesis-lab.md.
                leader = min({a.value[1] for a in candidates},
                             key=lambda c: self.trust(c))
            else:
                leader = max(
                    {a.value[1] for a in candidates},
                    key=lambda c: get_actual_victory_points(game.state, c),
                )
            candidates = [a for a in candidates if a.value[1] == leader]
        action = self.rng.choice(candidates)
        self.ledger.robber_hits += 1
        for player in self._population:
            if player.color == action.value[1]:
                player.observe(self.color, ROBBED, 0.15)
        return action
