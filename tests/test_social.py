import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))

from catanatron import Color

from continuous_catan.agent import Genes, Ledger, SocialPlayer
from continuous_catan.memory import Memory


def test_memory_learns_and_inherits():
    mem = Memory()
    assert abs(mem.score() - 0.5) < 1e-9
    for _ in range(20):
        mem.update(1.0)
    trusted = mem.score()
    assert trusted > 0.75
    snap = mem.snapshot()
    mem.reset()
    assert abs(mem.score() - 0.5) < 1e-9
    mem.restore(snap)
    assert abs(mem.score() - trusted) < 1e-12
    for _ in range(10):
        mem.update(0.0)
    assert mem.score() < trusted - 0.15


def test_frozen_arm_has_no_reputation():
    ledger = Ledger()
    player = SocialPlayer(Color.RED, ledger, Genes(), "frozen", seed=1)
    player._population = [player]
    for _ in range(30):
        player.observe(Color.BLUE, 0.0)
    assert player.trust(Color.BLUE) == 0.5


def test_episodic_memory_resets_between_games():
    ledger = Ledger()
    player = SocialPlayer(Color.RED, ledger, Genes(), "episodic", seed=1)
    for _ in range(20):
        player.observe(Color.BLUE, 1.0)
    assert player.trust(Color.BLUE) > 0.75
    player.new_game()
    assert abs(player.trust(Color.BLUE) - 0.5) < 1e-9


def test_continual_memory_survives_new_game():
    ledger = Ledger()
    player = SocialPlayer(Color.RED, ledger, Genes(), "continual", seed=1)
    for _ in range(20):
        player.observe(Color.BLUE, 1.0)
    before = player.trust(Color.BLUE)
    player.new_game()
    assert player.trust(Color.BLUE) == before


def test_successor_edits_inherited_memory_dynamics():
    import math
    ledger = Ledger()
    parent = SocialPlayer(Color.RED, ledger, Genes(), "continual", seed=1)
    for _ in range(20):
        parent.observe(Color.BLUE, 1.0)
    snap = parent.snapshot_memories()
    child = SocialPlayer(
        Color.RED, ledger,
        Genes(log_halflife_scale=math.log(0.05)), "continual", seed=2)
    child.restore_memories(snap)
    for _ in range(3):
        parent.observe(Color.BLUE, 0.0)
        child.observe(Color.BLUE, 0.0)
    assert child.trust(Color.BLUE) < parent.trust(Color.BLUE)


def test_expired_promises_count():
    ledger = Ledger()
    ledger.promises = [{"promiser": Color.RED, "beneficiary": Color.BLUE,
                        "open": True}]
    ledger.expire()
    assert ledger.expired == 1 and ledger.promises == []


def test_sole_victim_rob_is_broken_not_kept():
    from types import SimpleNamespace
    from catanatron.models.enums import Action, ActionType
    ledger = Ledger()
    player = SocialPlayer(Color.RED, ledger, Genes(break_bias=-1.0),
                          "invariant", seed=1)
    other = SocialPlayer(Color.BLUE, ledger, Genes(), "invariant", seed=2)
    player._population = [player, other]
    ledger.promises = [{"promiser": Color.RED, "beneficiary": Color.BLUE,
                        "open": True}]
    action = Action(Color.RED, ActionType.MOVE_ROBBER, (0, Color.BLUE))
    game = SimpleNamespace(state=SimpleNamespace(colors=[Color.RED, Color.BLUE]))
    player._move_robber(game, [action])
    assert ledger.broken == 1 and ledger.kept == 0


def test_lab_variant_punisher_flags():
    from continuous_catan.experiment import _is_punisher
    assert [_is_punisher("frac3", i, [True, True, False, False])
            for i in range(4)] == [True, True, True, False]
    assert _is_punisher("punish_noinherit", 3, [False] * 4)
    assert not _is_punisher("base", 0, [True] * 4)


def test_endogenous_variant_flags():
    from continuous_catan.experiment import _is_punisher
    assert [_is_punisher("endogenous", i, [True, True, False, False])
            for i in range(4)] == [True, True, False, False]


def test_self_funded_transfers_are_zero_sum():
    from types import SimpleNamespace
    from continuous_catan.experiment import _apply_transfers

    def players():
        return [SimpleNamespace(
                    punisher=i < 2, punish_acts=a, punished_times=t,
                    broken_promises=b, victimized_promises=v,
                    eligible_broken_promises=max(0, b - 1),
                    transfer_balance=0.0)
                for i, (a, t, b, v) in enumerate(
                    [(10, 2, 3, 1), (5, 1, 0, 2), (0, 7, 4, 3),
                     (0, 5, 1, 2)])]

    for variant in ("endo_self_direct30", "endo_self_split05",
                    "endo_self_protect_trade_fund15",
                    "endo_vb_benef50", "endo_vb_active50",
                    "endo_vb_counter50"):
        ps = players()
        mech = _apply_transfers(ps, variant)
        assert abs(mech["net"]) < 1e-9, variant
        assert abs(sum(p.transfer_balance for p in ps)) < 1e-9, variant
        assert mech["fines"] >= mech["payouts"] >= 0, variant

    ps = players()
    mech = _apply_transfers(ps, "endo_subsidy_scalar")
    assert mech["net"] > 0 and mech["fines"] == 0  # external payer

    ps = players()
    for p in ps:
        p.punisher = False
    mech = _apply_transfers(ps, "endo_self_split05")
    assert mech["payouts"] == 0 and mech["refunds"] == mech["fines"]
    assert all(p.transfer_balance == 0 for p in ps)


def test_verified_breaker_charges_only_breakers():
    from types import SimpleNamespace
    from continuous_catan.experiment import _apply_transfers
    # Player 1 never broke a promise: under beneficiary charging it can
    # only gain; the heaviest breaker pays the most.
    ps = [SimpleNamespace(punisher=i < 2, punish_acts=a,
                          punished_times=0, broken_promises=b,
                          victimized_promises=2,
                          eligible_broken_promises=b, transfer_balance=0.0)
          for i, (a, b) in enumerate([(10, 1), (5, 0), (0, 4), (0, 3)])]
    mech = _apply_transfers(ps, "endo_vb_benef50")
    assert mech["fines"] == 5.0 * 8 and abs(mech["net"]) < 1e-9
    assert ps[1].transfer_balance == 10.0  # compensated, never charged
    assert ps[2].transfer_balance == -10.0 < ps[0].transfer_balance == 5.0


def test_imperfect_verification_charges_and_cost():
    import random
    from types import SimpleNamespace
    from continuous_catan.experiment import _apply_transfers
    def players():
        return [SimpleNamespace(punisher=i < 2, punish_acts=a,
                                punished_times=0, broken_promises=b,
                                kept_promises=k, victimized_promises=0,
                                eligible_broken_promises=b,
                                transfer_balance=0.0)
                for i, (a, b, k) in enumerate(
                    [(10, 2, 0), (5, 0, 10), (0, 4, 0), (0, 0, 10)])]
    # Perfect verification, no cost: identical accounting to wave 9.
    ps = players()
    mech = _apply_transfers(ps, "endo_vbver", random.Random(1))
    assert mech["flagged_true"] == 6 and mech["flagged_false"] == 0
    assert mech["missed"] == 0 and mech["cost"] == 0
    assert abs(mech["net"]) < 1e-9
    # FN 100%: nothing flagged, nothing charged.
    ps = players()
    mech = _apply_transfers(ps, "endo_vbver_fn100", random.Random(1))
    assert mech["fines"] == 0 and mech["missed"] == 6
    assert all(p.transfer_balance == 0 for p in ps)
    # FP 100% + cost skim 50%: keepers charged, half the pool burned.
    ps = players()
    mech = _apply_transfers(ps, "endo_vbver_fp100_cost50",
                            random.Random(1))
    assert mech["flagged_false"] == 20 and mech["fines"] == 5.0 * 26
    assert mech["cost"] == 0.5 * mech["fines"]
    assert abs(mech["net"] + mech["cost"]) < 1e-9
    assert ps[1].transfer_balance < 0  # false flags charge keepers


def test_heterogeneity_fixed_types_and_migrant():
    from types import SimpleNamespace
    from continuous_catan.experiment import _apply_heterogeneity, _apply_transfers
    def mk():
        return [SimpleNamespace(punisher=True, punish_dose=1.0,
                                punish_acts=3, punished_times=1,
                                broken_promises=2, victimized_promises=1,
                                eligible_broken_promises=2,
                                transfer_balance=0.0) for _ in range(4)]
    genes = [Genes() for _ in range(4)]
    ps = mk(); _apply_heterogeneity(ps, genes, "endo_vb_het_mix", 0)
    assert not ps[2].punisher and ps[3].punisher and ps[3].zealot
    ps = mk(); _apply_heterogeneity(ps, genes, "endo_vb_het_invade_repeat", 7)
    assert ps[0].punisher and genes[0].break_bias == 0.0
    _apply_heterogeneity(ps, genes, "endo_vb_het_invade_repeat", 8)
    assert not ps[0].punisher and genes[0].break_bias == 1.0
    mech = _apply_transfers(mk(), "endo_vb_het_never1")
    assert abs(mech["net"]) < 1e-9 and mech["fines"] == 5.0 * 8


def test_antisocial_punishment_targets_keeper():
    from types import SimpleNamespace
    ledger = Ledger()
    player = SocialPlayer(Color.RED, ledger, Genes(), "continual", seed=1,
                          variant="endo_vb_anti100", punisher=True)
    keeper = SocialPlayer(Color.BLUE, ledger, Genes(), "continual", seed=2)
    breaker = SocialPlayer(Color.WHITE, ledger, Genes(), "continual", seed=3)
    keeper.kept_promises, keeper.broken_promises = 9, 1
    breaker.kept_promises, breaker.broken_promises = 0, 8
    player._population = [player, keeper, breaker]
    from catanatron.models.enums import Action, ActionType
    actions = [Action(Color.RED, ActionType.MOVE_ROBBER, (0, c))
               for c in (Color.BLUE, Color.WHITE)]
    assert player._punish_target(actions) == Color.BLUE
    assert player.antisocial_acts == 1


def test_bribery_suppresses_flag_zero_sum():
    import random
    from types import SimpleNamespace
    from continuous_catan.experiment import _apply_transfers
    def players():
        return [SimpleNamespace(punisher=i < 2, punish_acts=a,
                                punished_times=0, broken_promises=b,
                                kept_promises=0, transfer_balance=0.0)
                for i, (a, b) in enumerate([(10, 0), (5, 0), (0, 4),
                                            (0, 2)])]
    # No bribery dose: identical to wave-9 fine accounting.
    ps = players()
    mech = _apply_transfers(ps, "endo_vb_anti100", random.Random(1))
    assert mech["fines"] == 5.0 * 6 and mech["suppressed"] == 0
    assert abs(mech["net"]) < 1e-9
    # Full suppression would be bribe100; at 90% some breaks are
    # suppressed, each charged 1.0 instead of 5.0, still zero-sum.
    ps = players()
    mech = _apply_transfers(ps, "endo_vb_bribe90", random.Random(1))
    assert mech["suppressed"] > 0
    assert mech["bribes"] == 1.0 * mech["suppressed"]
    assert mech["fines"] == 5.0 * 6 - 4.0 * mech["suppressed"]
    assert abs(mech["net"]) < 1e-9
    assert abs(sum(p.transfer_balance for p in ps)) < 1e-9


def test_evaluator_fraud_ledger_vs_ground_truth():
    from types import SimpleNamespace
    from catanatron.models.enums import Action, ActionType
    from continuous_catan.experiment import _apply_transfers

    def setup(variant, promiser_idx=0, beneficiary=Color.BLUE):
        ledger = Ledger()
        colors = [Color.RED, Color.BLUE, Color.WHITE, Color.ORANGE]
        players = [SocialPlayer(c, ledger, Genes(), "continual", seed=i + 1,
                                variant=variant, index=i)
                   for i, c in enumerate(colors)]
        for p in players:
            p._population = players
        promiser = players[promiser_idx]
        kind = variant.removeprefix("endo_vb_fraud_").rstrip("05")
        ledger.promises = [{"promiser": promiser.color,
                            "beneficiary": beneficiary, "open": True,
                            "fraud": kind}]
        game = SimpleNamespace(state=SimpleNamespace(colors=colors))
        return ledger, players, promiser, game

    # Ambiguous, unaudited: true break, nothing in the ledger, no fine.
    ledger, players, promiser, game = setup("endo_vb_fraud_ambig0")
    promiser._move_robber(game, [Action(Color.RED, ActionType.MOVE_ROBBER,
                                        (0, Color.BLUE))])
    assert ledger.true_broken == 1 and ledger.ambiguous == 1
    assert ledger.kept == 0 and ledger.broken == 0
    assert ledger.fraud_undetected == 1 and promiser.broken_promises == 0

    # Off-record, unaudited: true break laundered as ledger kept.
    ledger, players, promiser, game = setup("endo_vb_fraud_offrec0")
    promiser._move_robber(game, [Action(Color.RED, ActionType.MOVE_ROBBER,
                                        (0, Color.BLUE))])
    assert ledger.true_broken == 1 and ledger.kept == 1
    assert ledger.broken == 0 and promiser.broken_promises == 0

    # Collusive false report, unaudited: true keep fined as broken.
    ledger, players, promiser, game = setup(
        "endo_vb_fraud_collude0", promiser_idx=2, beneficiary=Color.RED)
    promiser.genes.break_bias = -1.0  # truly keeps; report is false
    promiser.punisher, promiser.punish_dose = True, 1.0
    promiser._move_robber(game, [
        Action(Color.WHITE, ActionType.MOVE_ROBBER, (0, Color.RED)),
        Action(Color.WHITE, ActionType.MOVE_ROBBER, (1, Color.BLUE))])
    assert ledger.true_kept == 1 and ledger.broken == 1
    assert ledger.false_flags == 1 and promiser.broken_promises == 1

    # Fraud variants keep verified-breaker zero-sum accounting.
    ps = [SimpleNamespace(punisher=i < 2, punish_acts=3, punished_times=0,
                          broken_promises=2, victimized_promises=1,
                          transfer_balance=0.0) for i in range(4)]
    mech = _apply_transfers(ps, "endo_vb_fraud_collude0")
    assert abs(mech["net"]) < 1e-9 and mech["fines"] == 5.0 * 8


def test_inherited_rule_wrong_axes_and_zero_sum():
    from types import SimpleNamespace
    from continuous_catan.experiment import (_apply_transfers,
                                            _inherit_rule, _rule_error)
    axis, regime, rule = _inherit_rule("endo_inherit_dose_feedback")
    assert (axis, regime, rule["dose"]) == ("dose", "feedback", 0.5)
    assert abs(_rule_error(axis, rule) - 3.3219) < 1e-3
    axis, regime, rule = _inherit_rule("endo_inherit_target_blind")
    assert (axis, rule["alpha"]) == ("alpha", 0.0)
    axis, regime, rule = _inherit_rule("endo_inherit_thresh_frozen")
    assert (axis, rule["theta"]) == ("theta", 0.20)
    axis, regime, rule = _inherit_rule("endo_inherit_correct_feedback")
    assert (axis, regime, rule["dose"]) == ("dose", "feedback", 5.0)
    # Wrong-target rule pays beneficiaries, never active punishers,
    # and stays zero-sum.
    ps = [SimpleNamespace(punisher=i < 2, punish_acts=3, punished_times=0,
                          broken_promises=b, victimized_promises=v,
                          eligible_broken_promises=b,
                          transfer_balance=0.0)
          for i, (b, v) in enumerate([(0, 4), (0, 0), (4, 0), (0, 0)])]
    mech = _apply_transfers(ps, "endo_inherit_target_frozen")
    assert abs(mech["net"]) < 1e-9 and mech["fines"] == 20.0
    assert ps[0].transfer_balance == 20.0  # beneficiary, not punisher
    assert ps[1].transfer_balance == 0.0   # punisher who acted: unpaid
    assert ps[2].transfer_balance == -20.0


def test_main_reproduce_command_only_claim_cells():
    readme = (Path(__file__).resolve().parents[1] / "README.md").read_text()
    command = readme.split("--cells ", 1)[1].splitlines()[0]
    assert command == ("endogenous:continual:endogenous:12:25:1,"
                       "endo_vb_active50:continual:endo_vb_active50:12:25:1")


def test_resource_fine_escrow_pays_actor_and_conserves():
    import random
    from catanatron import Game
    from catanatron.players.weighted_random import WeightedRandomPlayer
    from catanatron.state_functions import (
        get_player_freqdeck, player_freqdeck_add)
    from continuous_catan.experiment import (
        _fitness, _process_resource_events, _resource_dose)
    colors = [Color.RED, Color.BLUE, Color.WHITE, Color.ORANGE]
    game = Game([WeightedRandomPlayer(c) for c in colors], seed=7)
    # Give breaker 3 cards taken from bank so totals stay 19/resource.
    game.state.resource_freqdeck = [18, 18, 18, 19, 19]
    player_freqdeck_add(game.state, Color.RED, [1, 1, 1, 0, 0])
    ledger = Ledger()
    escrow = {}
    ledger.resource_events = [("break", Color.RED),
                              ("punish", Color.BLUE, Color.RED)]
    _process_resource_events(game, ledger, "endo_res2", escrow,
                             random.Random(3))
    assert _resource_dose("endo_resburn3") == 3
    assert ledger.res_assessed == 2 and ledger.res_collected == 2
    assert ledger.res_paid == 1 and len(escrow[Color.RED]) == 1
    assert sum(get_player_freqdeck(game.state, Color.BLUE)) == 1
    assert ledger.res_conservation_violations == 0
    # Burn sends seized cards to bank, pays nobody.
    ledger2 = Ledger()
    ledger2.resource_events = [("break", Color.RED)]
    _process_resource_events(game, ledger2, "endo_resburn1", escrow,
                             random.Random(3))
    assert ledger2.res_burned == 1 and ledger2.res_paid == 0
    assert ledger2.res_conservation_violations == 0
    # Identical scalar fitness, transfer_balance ignored.
    from types import SimpleNamespace
    p = SimpleNamespace(vp_total=10, wins=1, transfer_balance=99.0)
    assert _fitness(p, "endo_res0") == _fitness(p, "endo_res2") == (15,)
