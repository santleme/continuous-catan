"""Scalar reputation memory, kept by measured ablation: constant
trust failed the declared adoption criterion (see docs/record.md)."""
import math


class Memory:
    """One opponent's reputation: decayed kept/broken counts, prior 1/1."""

    def __init__(self):
        self.kept = self.broken = 0.0
        self.set_params(1.0)

    def set_params(self, halflife_scale: float) -> None:
        self.halflife_scale = min(50.0, max(0.02, halflife_scale))
        self.decay = math.exp(-math.log(2) / (50.0 * self.halflife_scale))

    def reset(self) -> None:
        self.kept = self.broken = 0.0

    def update(self, target: float) -> None:
        self.kept *= self.decay
        self.broken *= self.decay
        target = min(1.0, max(0.0, target))
        self.kept += target
        self.broken += 1.0 - target

    def score(self) -> float:
        return (1.0 + self.kept) / (2.0 + self.kept + self.broken)

    def snapshot(self) -> list[float]:
        return [self.kept, self.broken, self.halflife_scale]

    def restore(self, snap: list[float]) -> None:
        self.kept, self.broken, scale = snap
        self.set_params(scale)
