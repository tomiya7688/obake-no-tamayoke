"""Start an isolated playtest with a repeatable item random sequence."""

import argparse
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import main as game  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", required=True, type=int, help="integer random seed")
    parser.add_argument(
        "--safe-path",
        action="store_true",
        help="use reverse-engineered safe-path stage generation",
    )
    args = parser.parse_args()
    game.SAVE_PATH = ROOT / "build" / "playtest" / "progress.json"
    random.seed(args.seed)
    try:
        instance = game.Game()
        if args.safe_path:
            instance.safe_path_seed = args.seed
            instance.reset_run()
        instance.run()
    except KeyboardInterrupt:
        game.pygame.quit()


if __name__ == "__main__":
    main()
