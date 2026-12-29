import os
import random
import sys
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from tools import playtest


class PlaytestTests(unittest.TestCase):
    def test_seed_and_save_are_set_before_game_starts(self):
        state = random.getstate()
        self.addCleanup(random.setstate, state)
        observed = []

        def run_game():
            observed.append((playtest.game.SAVE_PATH, random.random()))

        with (
            patch.object(sys, "argv", ["playtest.py", "--seed", "123"]),
            patch.object(playtest.game, "SAVE_PATH", playtest.game.SAVE_PATH),
            patch.object(playtest.game, "Game") as game_class,
        ):
            game_class.return_value.run.side_effect = run_game
            playtest.main()

        self.assertEqual(observed[0][0], playtest.ROOT / "build/playtest/progress.json")
        self.assertEqual(observed[0][1], random.Random(123).random())

    def test_seed_is_required(self):
        with patch.object(sys, "argv", ["playtest.py"]), self.assertRaises(SystemExit):
            playtest.main()


if __name__ == "__main__":
    unittest.main()
