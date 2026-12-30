"""Reverse-engineered danmaku stage generator with guaranteed safe-path clearance.

Design method:
1. Build a reachable "witness" ghost trajectory in an empty arena that both
   moves around and pauses/stops at various positions.
2. Pack dense candidate bullets everywhere across the stage, keeping only
   bullets that mathematically never collide with the witness trajectory
   (no fairness guarantee is required anywhere else).

This module has no Pygame dependency.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
import random
from typing import Callable


@dataclass(frozen=True)
class Waypoint:
    t: float
    x: float
    y: float


@dataclass(frozen=True)
class ScheduledBullet:
    spawn_t: float
    x: float
    y: float
    vx: float
    vy: float
    radius: int = 7


@dataclass(frozen=True)
class ArenaBounds:
    left: float = 26.0
    right: float = 934.0
    top: float = 118.0
    bottom: float = 605.0

    def clamp(self, x: float, y: float) -> tuple[float, float]:
        return (
            max(self.left, min(self.right, x)),
            max(self.top, min(self.bottom, y)),
        )

    def contains_margin(self, x: float, y: float, margin: float = 40.0) -> bool:
        return (
            self.left - margin <= x <= self.right + margin
            and self.top - margin <= y <= self.bottom + margin
        )


@dataclass(frozen=True)
class SafePathStage:
    duration: float
    witness: tuple[Waypoint, ...]
    bullets: tuple[ScheduledBullet, ...]
    player_radius: float
    margin: float


def position_at(path: tuple[Waypoint, ...], t: float) -> tuple[float, float]:
    """Return the witness ghost's piecewise-linear position at time ``t``."""
    if not path:
        raise ValueError("Witness path must not be empty")
    if t <= path[0].t:
        return (path[0].x, path[0].y)
    for start, end in zip(path, path[1:]):
        if t <= end.t:
            span = end.t - start.t
            if span <= 0.0:
                return (end.x, end.y)
            ratio = (t - start.t) / span
            return (
                start.x + (end.x - start.x) * ratio,
                start.y + (end.y - start.y) * ratio,
            )
    return (path[-1].x, path[-1].y)


def build_witness_path(
    duration: float,
    bounds: ArenaBounds,
    start: tuple[float, float],
    max_speed: float,
    rng: random.Random,
    move_speed_fraction: float = 0.78,
) -> tuple[Waypoint, ...]:
    """Generate a reachable ghost path mixing moves and deliberate stops."""
    if not math.isfinite(duration) or duration <= 0.0:
        raise ValueError("Duration must be finite and positive")
    if max_speed <= 0.0:
        raise ValueError("max_speed must be positive")
    speed = max_speed * max(0.1, min(0.95, move_speed_fraction))
    x, y = bounds.clamp(*start)
    t = 0.0
    waypoints = [Waypoint(t, x, y)]

    # Bias stops slightly toward lower/middle arena while still roaming widely.
    while t < duration:
        # Stop/pause beat.
        pause_seconds = rng.uniform(0.25, 0.85)
        t_next = min(duration, t + pause_seconds)
        if t_next > t:
            waypoints.append(Waypoint(t_next, x, y))
            t = t_next
        if t >= duration:
            break

        # Move to another random reachable point within bounds.
        move_seconds = rng.uniform(0.35, 1.15)
        t_next = min(duration, t + move_seconds)
        dt = t_next - t
        max_dist = speed * dt
        angle = rng.uniform(0.0, 2.0 * math.pi)
        distance = rng.uniform(max_dist * 0.35, max_dist)
        nx, ny = bounds.clamp(
            x + math.cos(angle) * distance,
            y + math.sin(angle) * distance,
        )
        waypoints.append(Waypoint(t_next, nx, ny))
        x, y, t = nx, ny, t_next

    return tuple(waypoints)


def min_distance_on_segment(
    ax: float,
    ay: float,
    avx: float,
    avy: float,
    bx: float,
    by: float,
    bvx: float,
    bvy: float,
    dt: float,
) -> float:
    """Exact minimum Euclidean distance between two linear motions over [0, dt]."""
    dx = ax - bx
    dy = ay - by
    dvx = avx - bvx
    dvy = avy - bvy
    denom = dvx * dvx + dvy * dvy
    if denom > 0.0:
        tau = max(0.0, min(dt, -(dx * dvx + dy * dvy) / denom))
    else:
        tau = 0.0
    return math.hypot(dx + dvx * tau, dy + dvy * tau)


def min_clearance_to_path(
    bullet: ScheduledBullet,
    path: tuple[Waypoint, ...],
    stage_duration: float,
) -> float:
    """Compute exact minimum center-to-center distance from bullet to witness."""
    best = math.inf
    for start, end in zip(path, path[1:]):
        seg_start = max(bullet.spawn_t, start.t)
        seg_end = min(stage_duration, end.t)
        if seg_end <= seg_start:
            continue
        span = end.t - start.t
        if span <= 0.0:
            continue
        pvx = (end.x - start.x) / span
        pvy = (end.y - start.y) / span
        p_dt = seg_start - start.t
        b_dt = seg_start - bullet.spawn_t
        dist = min_distance_on_segment(
            bullet.x + bullet.vx * b_dt,
            bullet.y + bullet.vy * b_dt,
            bullet.vx,
            bullet.vy,
            start.x + pvx * p_dt,
            start.y + pvy * p_dt,
            pvx,
            pvy,
            seg_end - seg_start,
        )
        if dist < best:
            best = dist
    return best


def bullet_clears_path(
    bullet: ScheduledBullet,
    path: tuple[Waypoint, ...],
    stage_duration: float,
    player_radius: float,
    margin: float,
) -> bool:
    """Return True iff the bullet never enters the witness collision circle."""
    required = player_radius + bullet.radius + margin
    return min_clearance_to_path(bullet, path, stage_duration) >= required


def _candidate_wave(
    spawn_t: float,
    origin: tuple[float, float],
    target: tuple[float, float],
    ring_count: int,
    aimed_count: int,
    base_speed: float,
    rng: random.Random,
) -> list[ScheduledBullet]:
    ox, oy = origin
    tx, ty = target
    candidates: list[ScheduledBullet] = []

    # Dense radial ring(s) around the boss.
    offset = rng.uniform(0.0, 2.0 * math.pi)
    step = (2.0 * math.pi) / ring_count
    for i in range(ring_count):
        angle = offset + i * step
        speed = base_speed * rng.uniform(0.88, 1.15)
        candidates.append(
            ScheduledBullet(
                spawn_t,
                ox,
                oy,
                math.cos(angle) * speed,
                math.sin(angle) * speed,
                radius=7,
            )
        )

    # Tight pressure spray aimed around where the witness happens to be.
    aim_angle = math.atan2(ty - oy, tx - ox)
    for i in range(aimed_count):
        jitter = rng.uniform(-0.85, 0.85)
        speed = base_speed * rng.uniform(0.75, 1.35)
        candidates.append(
            ScheduledBullet(
                spawn_t,
                ox,
                oy,
                math.cos(aim_angle + jitter) * speed,
                math.sin(aim_angle + jitter) * speed,
                radius=7 if i % 3 else 8,
            )
        )
    return candidates


def generate_safe_path_stage(
    duration: float,
    boss_position_fn: Callable[[float], tuple[float, float]],
    seed: int = 0,
    bounds: ArenaBounds = ArenaBounds(),
    start: tuple[float, float] = (480.0, 545.0),
    max_speed: float = 280.0,
    player_radius: float = 16.0,
    margin: float = 4.0,
    fire_start: float = 1.0,
    fire_interval: float = 0.45,
    ring_count: int = 24,
    aimed_count: int = 12,
    base_speed: float = 260.0,
) -> SafePathStage:
    """Build a witness path and pack every bullet that mathematically misses it."""
    if fire_interval <= 0.0:
        raise ValueError("fire_interval must be positive")
    rng = random.Random(seed)
    witness = build_witness_path(duration, bounds, start, max_speed, rng)

    kept: list[ScheduledBullet] = []
    t = fire_start
    while t < duration:
        origin = boss_position_fn(t)
        target = position_at(witness, t)
        candidates = _candidate_wave(
            t, origin, target, ring_count, aimed_count, base_speed, rng
        )
        for bullet in candidates:
            if bullet_clears_path(bullet, witness, duration, player_radius, margin):
                kept.append(bullet)
        t += fire_interval

    return SafePathStage(
        duration=duration,
        witness=witness,
        bullets=tuple(kept),
        player_radius=player_radius,
        margin=margin,
    )
