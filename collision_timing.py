"""Time intervals for continuous, strictly overlapping circular hitboxes."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class ContactInterval:
    """Overlap in normalized time, including the specified frame endpoints."""

    start: float
    end: float
    start_included: bool
    end_included: bool


def circle_contact_interval(start, end, radius: float) -> ContactInterval | None:
    """Return when |start + (end-start)*t| < radius for t in [0, 1]."""
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    a = dx * dx + dy * dy
    c = start[0] * start[0] + start[1] * start[1] - radius * radius
    if a == 0:
        return ContactInterval(0.0, 1.0, True, True) if c < 0 else None
    b = 2 * (start[0] * dx + start[1] * dy)
    discriminant = b * b - 4 * a * c
    if discriminant <= 0:
        return None
    root = math.sqrt(discriminant)
    first = (-b - root) / (2 * a)
    last = (-b + root) / (2 * a)
    lo = max(0.0, first)
    hi = min(1.0, last)
    if lo >= hi:
        return None
    end_inside = end[0] * end[0] + end[1] * end[1] < radius * radius
    return ContactInterval(lo, hi, lo == 0.0 and c < 0, hi == 1.0 and end_inside)


def path_contact_intervals(start, end, player_path, radius: float):
    """Return overlap intervals along a piecewise-linear player path."""
    intervals = []
    for (first_time, first_pos), (last_time, last_pos) in zip(
        player_path, player_path[1:]
    ):
        interval = circle_contact_interval(
            start.lerp(end, first_time) - first_pos,
            start.lerp(end, last_time) - last_pos,
            radius,
        )
        if interval is not None:
            span = last_time - first_time
            intervals.append(
                ContactInterval(
                    first_time + span * interval.start,
                    first_time + span * interval.end,
                    interval.start_included,
                    interval.end_included,
                )
            )
    return intervals


def first_contact_at_or_after(intervals, time: float) -> tuple[float, int] | None:
    """Return time and 0 for contact at it or 1 for just after an open entry."""
    for interval in intervals:
        candidate = max(time, interval.start)
        if candidate < interval.end or (
            candidate == interval.end and interval.end_included
        ):
            after = int(candidate == interval.start and not interval.start_included)
            return candidate, after
    return None
