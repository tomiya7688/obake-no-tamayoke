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
    args = parser.parse_args()
    game.SAVE_PATH = ROOT / "build" / "playtest" / "progress.json"
    random.seed(args.seed)
    try:
        game.Game().run()
    except KeyboardInterrupt:
        game.pygame.quit()


if __name__ == "__main__":
    main()
