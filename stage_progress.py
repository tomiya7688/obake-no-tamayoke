"""Temporary encounter timing for the prototype's two-boss stages."""

from dataclasses import dataclass, field
import math

PHASE_SECONDS = 25.0
EXTRA_PHASE_SECONDS = PHASE_SECONDS * 0.65
DEPARTURE_SECONDS = 1.5
ENTRY_SECONDS = 1.0


@dataclass
class StageProgress:
    extra: bool = False
    phase: int = field(init=False)
    elapsed: float = field(default=0.0, init=False)
    departure_remaining: float = field(default=0.0, init=False)
    complete: bool = field(default=False, init=False)

    def __post_init__(self) -> None:
        self.phase = 2 if self.extra else 0

    @property
    def duration(self) -> float:
        return EXTRA_PHASE_SECONDS if self.extra else PHASE_SECONDS

    @property
    def label(self) -> str:
        return "ラストボス" if self.phase % 2 else "中ボス"

    @property
    def departing(self) -> bool:
        return self.departure_remaining > 0

    @property
    def entering(self) -> bool:
        return not self.complete and not self.departing and self.elapsed < ENTRY_SECONDS

    @property
    def entrance_fraction(self) -> float:
        return min(1.0, self.elapsed / ENTRY_SECONDS)

    @property
    def departure_fraction(self) -> float:
        return (
            1.0 - self.departure_remaining / DEPARTURE_SECONDS
            if self.departing
            else 0.0
        )

    def advance(self, dt: float) -> bool:
        """Consume elapsed time and report an encounter transition or stage clear."""
        if not math.isfinite(dt) or dt < 0:
            raise ValueError("Elapsed time must be finite and nonnegative")
        changed = False
        while dt > 0 and not self.complete:
            if self.departing:
                step = min(dt, self.departure_remaining)
                self.departure_remaining -= step
                dt -= step
                if not self.departing:
                    changed = True
                    if self.phase % 2:
                        self.complete = True
                    else:
                        self.phase += 1
                        self.elapsed = 0.0
            else:
                remaining = self.duration - self.elapsed
                step = min(dt, remaining)
                self.elapsed = (
                    self.duration if step == remaining else self.elapsed + step
                )
                dt -= step
                if self.elapsed >= self.duration:
                    self.departure_remaining = DEPARTURE_SECONDS
        return changed
