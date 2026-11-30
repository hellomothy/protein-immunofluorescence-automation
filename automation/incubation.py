"""Hardware-independent incubation timing."""

from __future__ import annotations

import time
from dataclasses import dataclass


@dataclass(frozen=True)
class Incubation:
    name: str
    duration_s: float
    protect_from_light: bool = True


class IncubationTimer:
    def __init__(self, clock=time.monotonic):
        self.clock = clock

    def start(self, incubation: Incubation) -> float:
        if incubation.duration_s < 0:
            raise ValueError("Incubation duration cannot be negative")
        return self.clock()

    def elapsed_s(self, start_s: float) -> float:
        return max(0.0, self.clock()-start_s)

    def remaining_s(self, start_s: float, incubation: Incubation) -> float:
        return max(0.0, incubation.duration_s-self.elapsed_s(start_s))
