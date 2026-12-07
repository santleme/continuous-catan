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
