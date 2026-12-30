from pathlib import Path
import tempfile
import unittest

from safe_path_stage import min_clearance_to_path
from stage_loader import (
    DIFFICULTIES,
    build_stage_from_definition,
    list_stage_paths,
    load_stage_definition,
    next_stage_number,
    save_stage_definition,
)
from tools.generate_stages import make_stage_definition


class StageLoaderTests(unittest.TestCase):
    def test_every_difficulty_has_15_verified_stages(self):
        for difficulty in DIFFICULTIES:
            paths = list_stage_paths(difficulty)
            self.assertEqual(
                len(paths),
                15,
                f"Expected 15 stages for {difficulty}, found {len(paths)}",
            )
            # Verify first, middle, and last stage of each difficulty strictly.
            for path in (paths[0], paths[7], paths[-1]):
                with self.subTest(stage=path.name, difficulty=difficulty):
                    definition = load_stage_definition(path)
                    self.assertEqual(definition.difficulty, difficulty)
                    stage = build_stage_from_definition(definition)
                    self.assertGreater(len(stage.bullets), 0)
                    for bullet in stage.bullets:
                        clearance = min_clearance_to_path(
                            bullet, stage.witness, stage.duration
                        )
                        required = stage.player_radius + bullet.radius + stage.margin
                        self.assertGreaterEqual(clearance + 1e-6, required)

    def test_save_and_next_stage_number_round_trip(self):
        scratch = Path(__file__).resolve().parent.parent / "build" / "temp"
        scratch.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch) as directory:
            root = Path(directory)
            self.assertEqual(next_stage_number("lunatic", root), 1)
            definition = make_stage_definition("lunatic", 1, seed=99, title="Custom")
            saved = save_stage_definition(definition, stages_root=root)
            self.assertTrue(saved.is_file())
            self.assertEqual(next_stage_number("lunatic", root), 2)
            loaded = load_stage_definition(saved)
            self.assertEqual(loaded.title, "Custom")
            self.assertEqual(len(loaded.witness), len(definition.witness))
            for actual, expected in zip(loaded.witness, definition.witness):
                self.assertAlmostEqual(actual.t, expected.t, places=4)
                self.assertAlmostEqual(actual.x, expected.x, places=2)
                self.assertAlmostEqual(actual.y, expected.y, places=2)
            self.assertEqual(loaded.seed, 99)


if __name__ == "__main__":
    unittest.main()
