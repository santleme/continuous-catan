"""Social Catan agent: trades, non-binding promises, scalar reputation.

Base policy is Catanatron weighted-random on purpose; only the social
layer is clever. `variant` carries the hypothesis-lab mechanisms (see
docs/record.md) so every lab cell reruns from this repo.
"""
import copy as _copy
from collections import defaultdict
import math
import random
from dataclasses import dataclass, field

from catanatron.models.enums import Action, ActionType
from catanatron.models.player import Player
from catanatron.apply_action import apply_action
import catanatron.models.board as _board_mod
from functools import lru_cache as _lru_cache
from catanatron.features import count_production, get_node_production, get_zero_nodes, iter_level_nodes
from catanatron.models.enums import CITY, RESOURCES, SETTLEMENT
from catanatron.players.value import DEFAULT_WEIGHTS, ValueFunctionPlayer, value_production
from catanatron.state_functions import get_longest_road_length, get_played_dev_cards, player_key, player_num_dev_cards, player_num_resource_cards
from catanatron.players.weighted_random import WEIGHTS_BY_ACTION_TYPE
from catanatron.state_functions import get_actual_victory_points, get_player_buildings, get_player_freqdeck

from .memory import Memory

def _board_components(game, color):
    """Exact replica of catanatron base_fn(DEFAULT_WEIGHTS) arithmetic,
    computing only components with nonzero weight (P0/P1 production,
    P0 level-1 reachability). Validated value-equal to original."""
    params = DEFAULT_WEIGHTS
    board = game.state.board
    robber = board.robber_coordinate
    colors = game.state.colors
    start = colors.index(color)
    prod = {}
    for i in (0, 1):
        c = colors[(start + i) % len(colors)]
        feats = {}
        for resource in RESOURCES:
            production = 0
            for node_id in get_player_buildings(game.state, c, SETTLEMENT):
                production += get_node_production(board.map, node_id, resource, robber)
            for node_id in get_player_buildings(game.state, c, CITY):
                production += 2 * get_node_production(board.map, node_id, resource, robber)
            feats[f"EFFECTIVE_P{i}_{resource}_PRODUCTION"] = production
        prod[i] = feats
    production = value_production(prod[0], "P0")
    enemy_production = value_production(prod[1], "P1", False)
    key = player_key(game.state, color)
    longest_road_length = get_longest_road_length(game.state, color)
    board_buildable = board.buildable_node_ids(color, True)
    owned_or_buildable = frozenset(
        get_player_buildings(game.state, color, SETTLEMENT)
        + get_player_buildings(game.state, color, CITY) + board_buildable)
    zero_nodes = get_zero_nodes(game, color)
    enemy_nodes = frozenset(k for k, v in board.buildings.items() if v is not None and v[0] != color)
    enemy_roads = frozenset(k for k, v in board.roads.items() if v is not None and v != color)
    reachable1 = 0
    for level, level_nodes, paths in iter_level_nodes(enemy_nodes, enemy_roads, 2, frozenset(zero_nodes)):
        if level == 1:
            cp = count_production(frozenset(owned_or_buildable.intersection(level_nodes)), board.map)
            reachable1 = sum(cp[resource] for resource in RESOURCES)
    buildings = game.state.buildings_by_color[color]
    owned_nodes = buildings[SETTLEMENT] + buildings[CITY]
    owned_tiles = set()
    for n in owned_nodes:
        owned_tiles.update(board.map.adjacent_tiles[n])
    return (production, enemy_production, reachable1, len(owned_tiles),
            len(board.buildable_node_ids(color)), longest_road_length)


def _fast_value(game, color, comp=None):
    params = DEFAULT_WEIGHTS
    if comp is None:
        comp = _board_components(game, color)
    (production, enemy_production, reachable1, num_tiles,
     num_buildable_nodes, longest_road_length) = comp
    key = player_key(game.state, color)
    deck = get_player_freqdeck(game.state, color)
    hand = {r: deck[i] for i, r in enumerate(RESOURCES)}
    distance_to_city = (max(2 - hand["WHEAT"], 0) + max(3 - hand["ORE"], 0)) / 5.0
    distance_to_settlement = (max(1 - hand["WHEAT"], 0) + max(1 - hand["SHEEP"], 0)
                              + max(1 - hand["BRICK"], 0) + max(1 - hand["WOOD"], 0)) / 4.0
    hand_synergy = (2 - distance_to_city - distance_to_settlement) / 2
    num_in_hand = player_num_resource_cards(game.state, color)
    discard_penalty = params["discard_penalty"] if num_in_hand > 7 else 0
    longest_road_factor = params["longest_road"] if num_buildable_nodes == 0 else 0.1
    return float(
        game.state.player_state[f"{key}_VICTORY_POINTS"] * params["public_vps"]
        + production * params["production"]
        + enemy_production * params["enemy_production"]
        + reachable1 * params["reachable_production_1"]
        + hand_synergy * params["hand_synergy"]
        + num_buildable_nodes * params["buildable_nodes"]
        + num_tiles * params["num_tiles"]
        + num_in_hand * params["hand_resources"]
        + discard_penalty
        + longest_road_length * longest_road_factor
        + player_num_dev_cards(game.state, color) * params["hand_devs"]
        + get_played_dev_cards(game.state, color, "KNIGHT") * params["army_size"]
    )


def _fast_longest_acyclic_path(board, node_set, color):
    """Same length as catanatron longest_acyclic_path (longest trail on
    friendly roads, cannot enter enemy nodes), via memoized DFS."""
    adj = {}
    edges = []
    for edge, c in board.roads.items():
        if c != color or edge[0] > edge[1]:
            continue
        ei = len(edges); edges.append(edge)
        for a, b in (edge, (edge[1], edge[0])):
            bb = board.buildings.get(b)
            if bb is None or bb[0] == color:
                adj.setdefault(a, []).append((b, ei))

    @_lru_cache(maxsize=None)
    def dfs(node, mask):
        best = 0
        for nb, ei in adj.get(node, ()): 
            if not mask >> ei & 1:
                cand = 1 + dfs(nb, mask | (1 << ei))
                if cand > best:
                    best = cand
        return best

    length = max((dfs(n, 0) for n in node_set), default=0)
    return [0] * length


_board_mod.longest_acyclic_path = _fast_longest_acyclic_path


def _fast_copy(game):
    """Shallow copy with every mutable container apply_action can touch
    duplicated; caches start empty (recomputed, same values)."""
    g = _copy.copy(game)
    st = _copy.copy(game.state)
    bd = _copy.copy(game.state.board)
    bd.buildings = _copy.copy(bd.buildings)
    bd.roads = _copy.copy(bd.roads)
    bd.connected_components = _copy.copy(bd.connected_components)
    for c, v in list(bd.connected_components.items()):
        bd.connected_components[c] = [set(x) for x in v]
    bd.board_buildable_ids = set(bd.board_buildable_ids)
    bd.road_lengths = _copy.copy(bd.road_lengths)
    bd.buildable_edges_cache = {}
    bd.player_port_resources_cache = {}
    st.board = bd
    st.player_state = _copy.copy(st.player_state)
    st.resource_freqdeck = list(st.resource_freqdeck)
    st.development_listdeck = list(st.development_listdeck)
    st.buildings_by_color = _copy.copy(st.buildings_by_color)
    for c, d in list(st.buildings_by_color.items()):
        nd = _copy.copy(d)
        for t, v in list(nd.items()):
            nd[t] = list(v)
        st.buildings_by_color[c] = nd
    st.action_records = list(st.action_records)
    st.discard_counts = _copy.copy(st.discard_counts)
    if isinstance(st.acceptees, list):
        st.acceptees = list(st.acceptees)
    g.state = st
    return g


_BOARD_ACTIONS = {ActionType.BUILD_ROAD, ActionType.BUILD_SETTLEMENT,
                  ActionType.BUILD_CITY, ActionType.MOVE_ROBBER}


def _fast_vf_decide(color, game, actions):
    if len(actions) == 1:
        return actions[0]
    base_comp = None
    best_value = float("-inf"); best_action = None
    for action in actions:
        game_copy = _fast_copy(game)
        apply_action(game_copy.state, action)
        if action.action_type in _BOARD_ACTIONS:
            value = _fast_value(game_copy, color)
        else:
            if base_comp is None:
                base_comp = _board_components(game, color)
            value = _fast_value(game_copy, color, base_comp)
        if value > best_value:
            best_value = value; best_action = action
    return best_action


@dataclass
class Genes:
    break_bias: float = 0.0
    trust_weight: float = 1.0
    offer_rate: float = 0.7
    log_halflife_scale: float = 0.0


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
    robber_hits: int = 0
    # Wave 15 ground truth vs ledger record under evaluator fraud.
    true_kept: int = 0
    true_broken: int = 0
    ambiguous: int = 0          # undetected ambiguous breaks, unrecorded
    fraud_attempts: int = 0
    fraud_detected: int = 0
    fraud_undetected: int = 0
    false_flags: int = 0        # undetected collusive false reports
    # Plano B resource-fine events, processed post-action by experiment.py.
    resource_events: list = field(default_factory=list)
    res_assessed: int = 0
    res_collected: int = 0
    res_paid: int = 0
    res_refunded: int = 0
    res_burned: int = 0
    res_conservation_violations: int = 0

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


class SocialPlayer(Player):
    def __init__(self, color, ledger, genes, arm, seed,
                 variant="base", index=0, punisher=False, punish_dose=1.0,
                 base="weighted"):
        super().__init__(color)
        self.base = base
        self._vf = ValueFunctionPlayer(color) if base == "value" else None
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
        self.eligible_broken_promises = 0
        self.transfer_balance = 0.0
        self.rule_theta = 0.99  # wave 14 inherited punish threshold

    def trust(self, opponent) -> float:
        if self.arm == "frozen":
            return 0.5
        mem = self.memories.get(opponent)
        return mem.score() if mem else 0.5

    def _params(self, mem):
        mem.set_params(math.exp(self.genes.log_halflife_scale))

    def observe(self, actor, target):
        if self.arm == "frozen" or actor == self.color:
            return
        mem = self.memories.setdefault(actor, Memory())
        self._params(mem)
        mem.update(target)

    def new_game(self):
        self._offered_turn = -1
        if self.arm in ("frozen", "episodic"):
            for mem in self.memories.values():
                mem.reset()

    def snapshot_memories(self):
        return {c: m.snapshot() for c, m in self.memories.items()}

    def restore_memories(self, snap):
        for color, values in snap.items():
            mem = self.memories.setdefault(color, Memory())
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
        if self._vf is not None:
            return _fast_vf_decide(self.color, game, actions)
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
        if self.variant in ("endo_protect_trade",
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
            0.5 if self.variant in ("endo_protect_trade",
                                    "endo_self_protect_trade_fund15") and next(
                (p.punisher for p in self._population
                 if p.color == a.value[10]), False) else 0.0))
        self.ledger.trades += 1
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
                                     "open": True,
                                     "fraud": fraud})
        return best

    def _temptation(self, beneficiary):
        if self.index == 0 and self.variant.startswith(
                ("endo_vb_fraud_ambig", "endo_vb_fraud_offrec")):
            return 1.0  # fixed evaluator exploiter always breaks
        if self.arm == "invariant":
            return -1.0
        return 0.35 + self.genes.break_bias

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
                        self._broadcast(1.0)
                    return action
                self.ledger.fraud_detected += 1  # recorded truthfully
            self.broken_promises += 1
            if any(p.punisher and p.color != self.color
                   for p in self._population):
                self.eligible_broken_promises += 1
            for player in self._population:
                if player.color == beneficiary:
                    player.victimized_promises += 1
            self.ledger.resolve(promise, kept=False)
            self._broadcast(0.0)
            if self.variant.startswith("endo_res"):
                self.ledger.resource_events.append(("break", self.color))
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
                    self._broadcast(0.0)
                    return action
                self.ledger.fraud_detected += 1  # recorded truthfully
            self.kept_promises += 1
            self.ledger.resolve(promise, kept=True)
            self._broadcast(1.0)
        return action

    def _broadcast(self, target):
        for player in self._population:
            player.observe(self.color, target)

    def _punish_target(self, candidates):
        victims = {a.value[1] for a in candidates}
        # Wave 13: antisocial punishment targets the best keeper to
        # collect a share of the fine pool; dose is the act probability.
        anti = {"endo_vb_anti100": 1.00,
                "endo_vb_anti50bribe50": 0.50}.get(self.variant, 0.0)
        if anti and self.rng.random() < anti:
            self.antisocial_acts += 1
            return max(victims, key=lambda c: (
                next(p.kept_promises - p.broken_promises
                     for p in self._population if p.color == c),
                self.trust(c)))
        if getattr(self, "zealot", False):
            non = [c for c in victims if not next(
                p.punisher for p in self._population if p.color == c)]
            if non:
                victims = set(non)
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
        punishing = (prefer is None and self.punisher
                     and self.rng.random() < self.punish_dose)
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
            if self.variant.startswith("endo_res"):
                self.ledger.resource_events.append(
                    ("punish", self.color, target))
            for player in self._population:
                if player.color == target:
                    player.punished_times += 1
        else:
            if self.variant in ("endo_protect_trade", "endo_mut02_protect",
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
                player.observe(self.color, 0.15)
        return action
