"""Pure JSON stage loader and writer for ``stages/<difficulty>/stage_NN.json``.

Stage files store a compact recipe plus an editable witness ghost trajectory
(and optional explicit bullets for custom stages). This module has no Pygame
dependency so both the game and developer tools share the exact same format.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import math
from pathlib import Path
import random
from typing import Any

from safe_path_stage import (
    ArenaBounds,
    SafePathStage,
    ScheduledBullet,
    Waypoint,
    _candidate_wave,
    bullet_clears_path,
    position_at,
)

DIFFICULTIES: tuple[str, ...] = ("easy", "normal", "hard", "lunatic", "extra")
SCHEMA_VERSION = 1
DEFAULT_STAGES_DIR = Path(__file__).resolve().parent / "stages"


@dataclass(frozen=True)
class StageDefinition:
    difficulty: str
    stage_number: int
    title: str
    duration: float
    seed: int
    fire_start: float
    fire_interval: float
    ring_count: int
    aimed_count: int
    base_speed: float
    margin: float
    witness: tuple[Waypoint, ...]
    player_radius: float = 16.0
    explicit_bullets: tuple[ScheduledBullet, ...] | None = None
    path: Path | None = None

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "schema_version": SCHEMA_VERSION,
            "difficulty": self.difficulty,
            "stage_number": self.stage_number,
            "title": self.title,
            "duration": round(self.duration, 4),
            "seed": self.seed,
            "fire_start": round(self.fire_start, 4),
            "fire_interval": round(self.fire_interval, 4),
            "ring_count": self.ring_count,
            "aimed_count": self.aimed_count,
            "base_speed": round(self.base_speed, 3),
            "margin": round(self.margin, 3),
            "player_radius": round(self.player_radius, 3),
            "witness": [
                [round(wp.t, 4), round(wp.x, 2), round(wp.y, 2)] for wp in self.witness
            ],
        }
        if self.explicit_bullets is not None:
            payload["bullets"] = [
                [
                    round(b.spawn_t, 4),
                    round(b.x, 2),
                    round(b.y, 2),
                    round(b.vx, 3),
                    round(b.vy, 3),
                    b.radius,
                ]
                for b in self.explicit_bullets
            ]
        return payload


def default_boss_position(t: float) -> tuple[float, float]:
    """Default horizontal boss sway matching ``main.Game.boss_position``."""
    return (480.0 + math.sin(t * 0.65) * 260.0, 165.0)


def stage_dir(difficulty: str, stages_root: Path = DEFAULT_STAGES_DIR) -> Path:
    if difficulty not in DIFFICULTIES:
        raise ValueError(f"Unknown difficulty: {difficulty}")
    return stages_root / difficulty


def list_stage_paths(
    difficulty: str, stages_root: Path = DEFAULT_STAGES_DIR
) -> list[Path]:
    folder = stage_dir(difficulty, stages_root)
    if not folder.is_dir():
        return []
    return sorted(folder.glob("stage_*.json"))


def next_stage_number(difficulty: str, stages_root: Path = DEFAULT_STAGES_DIR) -> int:
    highest = 0
    for path in list_stage_paths(difficulty, stages_root):
        stem = path.stem.removeprefix("stage_")
        if stem.isdigit():
            highest = max(highest, int(stem))
    return highest + 1


def load_stage_definition(path: Path) -> StageDefinition:
    """Read and validate a single stage JSON file."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema_version") != SCHEMA_VERSION:
        raise ValueError(f"Unsupported schema_version in {path}")
    difficulty = str(data["difficulty"])
    if difficulty not in DIFFICULTIES:
        raise ValueError(f"Invalid difficulty {difficulty!r} in {path}")
    witness = tuple(
        Waypoint(float(item[0]), float(item[1]), float(item[2]))
        for item in data["witness"]
    )
    if len(witness) < 2:
        raise ValueError(f"Stage witness path requires >= 2 waypoints in {path}")
    explicit = None
    if "bullets" in data:
        explicit = tuple(
            ScheduledBullet(
                float(b[0]),
                float(b[1]),
                float(b[2]),
                float(b[3]),
                float(b[4]),
                int(b[5]),
            )
            for b in data["bullets"]
        )
    return StageDefinition(
        difficulty=difficulty,
        stage_number=int(data["stage_number"]),
        title=str(data.get("title", f"Stage {int(data['stage_number']):02d}")),
        duration=float(data["duration"]),
        seed=int(data["seed"]),
        fire_start=float(data.get("fire_start", 1.0)),
        fire_interval=float(data["fire_interval"]),
        ring_count=int(data["ring_count"]),
        aimed_count=int(data["aimed_count"]),
        base_speed=float(data["base_speed"]),
        margin=float(data.get("margin", 4.0)),
        witness=witness,
        player_radius=float(data.get("player_radius", 16.0)),
        explicit_bullets=explicit,
        path=path,
    )


def build_stage_from_definition(
    definition: StageDefinition,
    boss_position_fn=default_boss_position,
) -> SafePathStage:
    """Expand a ``StageDefinition`` into a verified ``SafePathStage``."""
    if definition.explicit_bullets is not None:
        return SafePathStage(
            duration=definition.duration,
            witness=definition.witness,
            bullets=definition.explicit_bullets,
            player_radius=definition.player_radius,
            margin=definition.margin,
        )
    rng = random.Random(definition.seed)
    kept: list[ScheduledBullet] = []
    t = definition.fire_start
    while t < definition.duration:
        origin = boss_position_fn(t)
        target = position_at(definition.witness, t)
        candidates = _candidate_wave(
            t,
            origin,
            target,
            definition.ring_count,
            definition.aimed_count,
            definition.base_speed,
            rng,
        )
        for bullet in candidates:
            if bullet_clears_path(
                bullet,
                definition.witness,
                definition.duration,
                definition.player_radius,
                definition.margin,
            ):
                kept.append(bullet)
        t += definition.fire_interval
    return SafePathStage(
        duration=definition.duration,
        witness=definition.witness,
        bullets=tuple(kept),
        player_radius=definition.player_radius,
        margin=definition.margin,
    )


def save_stage_definition(
    definition: StageDefinition,
    stages_root: Path = DEFAULT_STAGES_DIR,
    overwrite: bool = False,
) -> Path:
    """Write ``definition`` to ``stages/<difficulty>/stage_NN.json``."""
    folder = stage_dir(definition.difficulty, stages_root)
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"stage_{definition.stage_number:02d}.json"
    if target.exists() and not overwrite:
        raise FileExistsError(f"Stage already exists: {target}")
    target.write_text(
        json.dumps(definition.to_dict(), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return target


def default_bounds() -> ArenaBounds:
    return ArenaBounds()
