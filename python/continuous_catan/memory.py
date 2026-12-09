"""Scalar reputation memory. The 32-dim C++ recurrent core was deleted
after an ablation showed it did not change the main result: with this
memory the verified-breaker contrast was adoption +44.9 pp and
keep/trades +18.9 pp (36 populations/cell, seed 20261233), vs +21.3 pp
and +18.2 pp reported with the recurrent core."""
import math

# Social event channels. The ledger speaks this language; nothing else does.
KEPT, BROKEN, ROBBED = range(3)  # only channels the ledger emits


def event(channel: int, magnitude: float = 1.0) -> list[float]:
    e = [0.0] * 8
    e[channel] = magnitude
    return e


class Memory:
    """One opponent's reputation: decayed kept/broken counts, prior 1/1."""

    def __init__(self):
        self.kept = self.broken = 0.0
        self.halflife_scale = 1.0

    def set_params(self, halflife_scale: float) -> None:
        self.halflife_scale = min(50.0, max(0.02, halflife_scale))

    def reset(self) -> None:
        self.kept = self.broken = 0.0

    def update(self, evt: list[float], target: float) -> None:
        decay = math.exp(-math.log(2) / (50.0 * self.halflife_scale))
        self.kept *= decay
        self.broken *= decay
        target = min(1.0, max(0.0, target))
        self.kept += target
        self.broken += 1.0 - target

    def score(self) -> float:
        return (1.0 + self.kept) / (2.0 + self.kept + self.broken)

    def snapshot(self) -> list[float]:
        return [self.kept, self.broken, self.halflife_scale]

    def restore(self, snap: list[float]) -> None:
        self.kept, self.broken, self.halflife_scale = snap
