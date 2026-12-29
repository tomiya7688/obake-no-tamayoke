"""Pure danmaku pattern generator with no Pygame dependency.

Profiles are anchored on ``lunatic`` first per ``docs/README.md``, then scaled
down to ``hard``, ``normal``, and ``easy``. ``extra`` is an independent stage.
"""

from __future__ import annotations

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class BulletSpec:
    vx: float
    vy: float
    radius: int = 7


@dataclass(frozen=True)
class DifficultyProfile:
    count_scale: float
    speed_scale: float
    interval: float


# Anchored on lunatic first, then stepped down. Extra is independent.
DIFFICULTY_PROFILES: dict[str, DifficultyProfile] = {
    "lunatic": DifficultyProfile(count_scale=1.00, speed_scale=1.00, interval=1.35),
    "hard": DifficultyProfile(count_scale=0.75, speed_scale=0.78, interval=1.50),
    "normal": DifficultyProfile(count_scale=0.55, speed_scale=0.60, interval=1.65),
    "easy": DifficultyProfile(count_scale=0.40, speed_scale=0.45, interval=1.80),
    "extra": DifficultyProfile(count_scale=1.20, speed_scale=1.18, interval=1.15),
}

DEFAULT_PROFILE = DIFFICULTY_PROFILES["normal"]


def profile_for(difficulty: str, extra: bool = False) -> DifficultyProfile:
    """Return the firing profile; Extra ignores normal difficulty selection."""
    if extra:
        return DIFFICULTY_PROFILES["extra"]
    return DIFFICULTY_PROFILES.get(difficulty, DEFAULT_PROFILE)


def _fan_wave(
    count: int, speed: float, center_angle: float, spread: float, radius: int = 7
) -> list[BulletSpec]:
    if count <= 1:
        return [
            BulletSpec(
                math.cos(center_angle) * speed, math.sin(center_angle) * speed, radius
            )
        ]
    specs: list[BulletSpec] = []
    for i in range(count):
        angle = center_angle + (i - (count - 1) / 2) * spread
        specs.append(
            BulletSpec(math.cos(angle) * speed, math.sin(angle) * speed, radius)
        )
    return specs


def _ring_wave(
    count: int, speed: float, angle_offset: float, radius: int = 7
) -> list[BulletSpec]:
    step = (2.0 * math.pi) / count
    return [
        BulletSpec(
            math.cos(angle_offset + i * step) * speed,
            math.sin(angle_offset + i * step) * speed,
            radius,
        )
        for i in range(count)
    ]


def _aimed_shot(
    origin_x: float,
    origin_y: float,
    target_x: float,
    target_y: float,
    speed: float,
    radius: int = 8,
) -> list[BulletSpec]:
    dx = target_x - origin_x
    dy = target_y - origin_y
    length = math.hypot(dx, dy)
    if length <= 0.0:
        return []
    return [BulletSpec((dx / length) * speed, (dy / length) * speed, radius)]


def generate_pattern(
    difficulty: str,
    phase: int,
    wave_index: int,
    elapsed: float,
    origin_x: float,
    origin_y: float,
    target_x: float,
    target_y: float,
    extra: bool = False,
) -> tuple[list[BulletSpec], float]:
    """Generate one wave of bullets and the delay until the next wave."""
    profile = profile_for(difficulty, extra=extra)
    is_last_boss = (phase % 2) == 1
    variant = wave_index % 2
    drift = math.sin(elapsed * 0.7) * 0.25

    if not is_last_boss:
        # Mid-boss: alternate readable fan waves and rotating rings.
        if variant == 0:
            count = max(5, round(15 * profile.count_scale))
            speed = 295.0 * profile.speed_scale
            spread = 0.22 / max(0.7, profile.count_scale**0.35)
            bullets = _fan_wave(count, speed, math.pi / 2 + drift, spread)
        else:
            count = max(6, round(18 * profile.count_scale))
            speed = 260.0 * profile.speed_scale
            bullets = _ring_wave(count, speed, elapsed * 0.8 + wave_index * 0.35)
    else:
        # Last boss: alternate cross-spiral + aimed shot and double rings.
        if variant == 0:
            count = max(6, round(16 * profile.count_scale))
            speed = 325.0 * profile.speed_scale
            bullets = _fan_wave(count, speed, math.pi / 2 - drift, 0.19)
            bullets.extend(
                _aimed_shot(
                    origin_x,
                    origin_y,
                    target_x,
                    target_y,
                    speed * 0.78,
                    radius=8,
                )
            )
        else:
            inner = max(6, round(12 * profile.count_scale))
            outer = max(6, round(16 * profile.count_scale))
            base_speed = 270.0 * profile.speed_scale
            bullets = _ring_wave(outer, base_speed * 1.15, elapsed * 0.65)
            bullets.extend(
                _ring_wave(
                    inner,
                    base_speed * 0.82,
                    elapsed * 0.65 + math.pi / inner,
                    radius=6,
                )
            )
    return bullets, profile.interval
