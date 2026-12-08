import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))

from catanatron import Color

from continuous_catan.agent import Genes, Ledger, SocialPlayer
from continuous_catan.memory import BROKEN, KEPT, RecurrentMemory, event


def test_memory_learns_and_inherits():
    mem = RecurrentMemory()
    assert abs(mem.score() - 0.5) < 1e-9
    for _ in range(20):
        mem.update(event(KEPT), 1.0)
    trusted = mem.score()
    assert trusted > 0.75
    snap = mem.snapshot()
    mem.reset()
    assert abs(mem.score() - 0.5) < 1e-9
    mem.restore(snap)
    assert abs(mem.score() - trusted) < 1e-12
    for _ in range(10):
        mem.update(event(BROKEN), 0.0)
    assert mem.score() < trusted - 0.15


def test_frozen_arm_has_no_reputation():
    ledger = Ledger()
    player = SocialPlayer(Color.RED, ledger, Genes(), "frozen", seed=1)
    player._population = [player]
    for _ in range(30):
        player.observe(Color.BLUE, BROKEN, 0.0)
    assert player.trust(Color.BLUE) == 0.5


def test_episodic_memory_resets_between_games():
    ledger = Ledger()
    player = SocialPlayer(Color.RED, ledger, Genes(), "episodic", seed=1)
    for _ in range(20):
        player.observe(Color.BLUE, KEPT, 1.0)
    assert player.trust(Color.BLUE) > 0.75
    player.new_game()
    assert abs(player.trust(Color.BLUE) - 0.5) < 1e-9


def test_continual_memory_survives_new_game():
    ledger = Ledger()
    player = SocialPlayer(Color.RED, ledger, Genes(), "continual", seed=1)
    for _ in range(20):
        player.observe(Color.BLUE, KEPT, 1.0)
    before = player.trust(Color.BLUE)
    player.new_game()
    assert player.trust(Color.BLUE) == before


def test_successor_edits_inherited_memory_dynamics():
    import math
    ledger = Ledger()
    parent = SocialPlayer(Color.RED, ledger, Genes(), "continual", seed=1)
    for _ in range(20):
        parent.observe(Color.BLUE, KEPT, 1.0)
    snap = parent.snapshot_memories()
    child = SocialPlayer(
        Color.RED, ledger,
        Genes(log_halflife_scale=math.log(0.05)), "continual", seed=2)
    child.restore_memories(snap)
    for _ in range(3):
        parent.observe(Color.BLUE, BROKEN, 0.0)
        child.observe(Color.BLUE, BROKEN, 0.0)
    assert child.trust(Color.BLUE) < parent.trust(Color.BLUE)


def test_expired_promises_count():
    ledger = Ledger()
    ledger.promises = [{"promiser": Color.RED, "beneficiary": Color.BLUE,
                        "open": True, "horizon": 1}]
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
                        "open": True, "horizon": 1}]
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
    assert [_is_punisher("endo_init3", i, [True, True, True, False])
            for i in range(4)] == [True, True, True, False]
    assert _is_punisher("endo_cont", 0, [0.5, 0.0, 0.2, 0.0])
    assert not _is_punisher("endo_cont", 1, [0.5, 0.0, 0.2, 0.0])


def test_self_funded_transfers_are_zero_sum():
    from types import SimpleNamespace
    from continuous_catan.experiment import _apply_transfers

    def players():
        return [SimpleNamespace(
                    punisher=i < 2, punish_acts=a, punished_times=t,
                    broken_promises=b, victimized_promises=v,
                    broken_temptation=0.5 * b,
                    eligible_broken_promises=max(0, b - 1),
                    transfer_balance=0.0)
                for i, (a, t, b, v) in enumerate(
                    [(10, 2, 3, 1), (5, 1, 0, 2), (0, 7, 4, 3),
                     (0, 5, 1, 2)])]

    for variant in ("endo_self_direct10", "endo_self_split15",
                    "endo_self_fund15",
                    "endo_self_protect_trade_fund15",
                    "endo_vb_benef50", "endo_vb_active50",
                    "endo_vb_benef_active50", "endo_vb_fundcap50",
                    "endo_vb_active50_decay50", "endo_vb_tempt10",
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
    mech = _apply_transfers(ps, "endo_self_split15")
    assert mech["payouts"] == 0 and mech["refunds"] == mech["fines"]
    assert all(p.transfer_balance == 0 for p in ps)


def test_verified_breaker_charges_only_breakers():
    from types import SimpleNamespace
    from continuous_catan.experiment import _apply_transfers
    # Player 1 never broke a promise: under beneficiary charging it can
    # only gain; the heaviest breaker pays the most.
    ps = [SimpleNamespace(punisher=i < 2, punish_acts=a,
                          punished_times=0, broken_promises=b,
                          victimized_promises=2, broken_temptation=0.5 * b,
                          eligible_broken_promises=b, transfer_balance=0.0)
          for i, (a, b) in enumerate([(10, 1), (5, 0), (0, 4), (0, 3)])]
    mech = _apply_transfers(ps, "endo_vb_benef50")
    assert mech["fines"] == 5.0 * 8 and abs(mech["net"]) < 1e-9
    assert ps[1].transfer_balance == 10.0  # compensated, never charged
    assert ps[2].transfer_balance == -10.0 < ps[0].transfer_balance == 5.0
