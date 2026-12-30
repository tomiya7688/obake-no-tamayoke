"""Developer CLI for generating, adding, listing, and verifying stages.

Usage examples (run from repository root):
    python tools/generate_stages.py generate-all
    python tools/generate_stages.py list
    python tools/generate_stages.py verify
    python tools/generate_stages.py add --difficulty lunatic --title "Extra Rush"
"""

from __future__ import annotations

import argparse
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from safe_path_stage import ArenaBounds, build_witness_path, min_clearance_to_path  # noqa: E402
from stage_loader import (  # noqa: E402
    DEFAULT_STAGES_DIR,
    DIFFICULTIES,
    StageDefinition,
    build_stage_from_definition,
    list_stage_paths,
    load_stage_definition,
    next_stage_number,
    save_stage_definition,
)

# Tuned progressively from lunatic downward per docs/README.md.
# Values: (duration, fire_interval, ring_count, aimed_count, base_speed, margin)
PRESETS: dict[str, tuple[float, float, int, int, float, float]] = {
    "easy": (25.0, 0.95, 10, 4, 155.0, 10.0),
    "normal": (25.0, 0.80, 14, 6, 195.0, 8.0),
    "hard": (25.0, 0.65, 18, 9, 235.0, 6.0),
    "lunatic": (25.0, 0.50, 24, 12, 275.0, 4.0),
    "extra": (16.25, 0.42, 28, 14, 310.0, 3.0),
}


def make_stage_definition(
    difficulty: str,
    stage_number: int,
    seed: int,
    title: str | None = None,
    fire_interval: float | None = None,
    ring_count: int | None = None,
    aimed_count: int | None = None,
    base_speed: float | None = None,
    margin: float | None = None,
) -> StageDefinition:
    duration, p_interval, p_ring, p_aimed, p_speed, p_margin = PRESETS[difficulty]
    ramp = 1.0 + min(stage_number - 1, 14) * 0.015
    witness = build_witness_path(
        duration=duration,
        bounds=ArenaBounds(),
        start=(480.0, 545.0),
        max_speed=280.0,
        rng=random.Random(seed),
    )
    return StageDefinition(
        difficulty=difficulty,
        stage_number=stage_number,
        title=title or f"{difficulty.capitalize()} Stage {stage_number:02d}",
        duration=duration,
        seed=seed,
        fire_start=1.0,
        fire_interval=fire_interval
        if fire_interval is not None
        else round(p_interval / ramp, 3),
        ring_count=ring_count if ring_count is not None else round(p_ring * ramp),
        aimed_count=aimed_count if aimed_count is not None else round(p_aimed * ramp),
        base_speed=base_speed if base_speed is not None else round(p_speed * ramp, 1),
        margin=margin if margin is not None else p_margin,
        witness=witness,
    )


def generate_all(
    per_difficulty: int = 15, stages_root: Path = DEFAULT_STAGES_DIR
) -> int:
    total = 0
    for d_idx, difficulty in enumerate(DIFFICULTIES):
        for number in range(1, per_difficulty + 1):
            seed = (d_idx + 1) * 1000 + number
            definition = make_stage_definition(difficulty, number, seed)
            save_stage_definition(definition, stages_root=stages_root, overwrite=True)
            total += 1
    return total


def verify_all(stages_root: Path = DEFAULT_STAGES_DIR) -> tuple[int, list[str]]:
    checked = 0
    errors: list[str] = []
    for difficulty in DIFFICULTIES:
        for path in list_stage_paths(difficulty, stages_root):
            try:
                definition = load_stage_definition(path)
                stage = build_stage_from_definition(definition)
                if not stage.bullets:
                    errors.append(f"{path}: generated 0 bullets")
                    continue
                for bullet in stage.bullets:
                    clearance = min_clearance_to_path(
                        bullet, stage.witness, stage.duration
                    )
                    required = stage.player_radius + bullet.radius + stage.margin
                    if clearance + 1e-6 < required:
                        errors.append(
                            f"{path}: bullet clearance {clearance:.3f} < {required:.3f}"
                        )
                        break
                checked += 1
            except Exception as exc:
                errors.append(f"{path}: {exc}")
    return checked, errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    gen_cmd = sub.add_parser("generate-all", help="generate stages per difficulty")
    gen_cmd.add_argument("--count", type=int, default=15)

    sub.add_parser("list", help="list all stages")
    sub.add_parser("verify", help="verify all stages guarantee witness clearance")

    add_cmd = sub.add_parser("add", help="append a new stage to a difficulty")
    add_cmd.add_argument("--difficulty", choices=DIFFICULTIES, required=True)
    add_cmd.add_argument("--title", default=None)
    add_cmd.add_argument("--seed", type=int, default=None)
    add_cmd.add_argument("--fire-interval", type=float, default=None)
    add_cmd.add_argument("--ring-count", type=int, default=None)
    add_cmd.add_argument("--aimed-count", type=int, default=None)
    add_cmd.add_argument("--base-speed", type=float, default=None)
    add_cmd.add_argument("--margin", type=float, default=None)

    args = parser.parse_args()
    if args.command == "generate-all":
        count = generate_all(args.count)
        print(f"Generated {count} stage files under {DEFAULT_STAGES_DIR}")
        return 0
    if args.command == "list":
        for difficulty in DIFFICULTIES:
            paths = list_stage_paths(difficulty)
            print(f"[{difficulty}] {len(paths)} stages")
            for path in paths:
                d = load_stage_definition(path)
                print(
                    f"  {path.name}: {d.title} "
                    f"(waypoints={len(d.witness)}, ring={d.ring_count}, aimed={d.aimed_count})"
                )
        return 0
    if args.command == "verify":
        checked, errors = verify_all()
        print(f"Verified {checked} stages ({len(errors)} errors)")
        for err in errors:
            print(f"  ERROR: {err}", file=sys.stderr)
        return 1 if errors else 0
    if args.command == "add":
        number = next_stage_number(args.difficulty)
        seed = args.seed if args.seed is not None else random.randint(1, 999999)
        definition = make_stage_definition(
            args.difficulty,
            number,
            seed,
            title=args.title,
            fire_interval=args.fire_interval,
            ring_count=args.ring_count,
            aimed_count=args.aimed_count,
            base_speed=args.base_speed,
            margin=args.margin,
        )
        saved = save_stage_definition(definition, overwrite=False)
        print(f"Added stage: {saved}")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
