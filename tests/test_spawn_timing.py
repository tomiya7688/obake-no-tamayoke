import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

import main
from stage_progress import DEPARTURE_SECONDS, ENTRY_SECONDS


class SpawnTimingTests(unittest.TestCase):
    def setUp(self):
        with patch.object(main.Game, "load_progress", return_value=False):
            self.game = main.Game()
        self.addCleanup(pygame.quit)
        self.game.start()
        self.game.encounter.advance(ENTRY_SECONDS)
        self.game.elapsed = ENTRY_SECONDS
        self.game.pickup_clock = 100

    def fire_test_bullet(self):
        self.game.bullets.append(main.Bullet(100, 200, 400, 0))
        self.game.spawn_clock = 10

    def test_bullet_moves_only_after_its_spawn_time(self):
        self.game.spawn_clock = 0.025
        with patch.object(self.game, "fire_pattern", side_effect=self.fire_test_bullet):
            self.game.update(0.05)
        self.assertEqual(len(self.game.bullets), 1)
        self.assertAlmostEqual(self.game.bullets[0].x, 110)

    def test_pickup_moves_only_after_its_spawn_time(self):
        self.game.spawn_clock = 10
        self.game.pickup_clock = 0.025
        with (
            patch.object(main.random, "choices", return_value=["score"]),
            patch.object(main.random, "randint", return_value=100),
            patch.object(main.random, "uniform", return_value=7),
        ):
            self.game.update(0.05)
        self.assertEqual(len(self.game.pickups), 1)
        self.assertAlmostEqual(self.game.pickups[0].y, -20 + 105 * 0.025)

    def test_card_before_bullet_birth_prevents_later_hit(self):
        p = self.game.player
        self.game.pickups = [main.Pickup(p.x, p.y - 34, "pass")]
        self.game.spawn_clock = 0.025

        def fire():
            self.game.bullets.append(main.Bullet(p.x - 23.5, p.y, 400, 0))
            self.game.spawn_clock = 10

        with patch.object(self.game, "fire_pattern", side_effect=fire):
            self.game.update(0.05)
        self.assertEqual(self.game.lives, main.INITIAL_LIVES)
        self.assertGreater(self.game.pass_seconds, 0)

    def test_bullet_birth_at_card_entry_boundary_takes_priority(self):
        p = self.game.player
        self.game.pickups = [main.Pickup(p.x, p.y - 34, "pass")]
        self.game.spawn_clock = 2 / 105

        def fire():
            self.game.bullets.append(main.Bullet(p.x, p.y, 0, 0))
            self.game.spawn_clock = 10

        with patch.object(self.game, "fire_pattern", side_effect=fire):
            self.game.update(0.05)
        self.assertEqual(self.game.lives, main.INITIAL_LIVES - 1)
        self.assertGreater(self.game.pass_seconds, 0)

    def test_shot_at_departure_boundary_is_not_fired(self):
        self.game.encounter.elapsed = self.game.encounter.duration - 0.025
        self.game.spawn_clock = 0.025
        with patch.object(self.game, "fire_pattern") as fire:
            self.game.update(0.05)
        fire.assert_not_called()
        self.assertTrue(self.game.encounter.departing)

    def test_multiple_due_shots_keep_their_timing(self):
        self.game.spawn_clock = 0.05
        fired = []

        def fire():
            fired.append(self.game.elapsed)
            self.game.spawn_clock = 0.1

        with patch.object(self.game, "fire_pattern", side_effect=fire):
            self.game.update(0.31)
        self.assertEqual(len(fired), 3)
        for actual, expected in zip(fired, [1.05, 1.15, 1.25]):
            self.assertAlmostEqual(actual, expected)

    def test_departure_does_not_carry_a_queued_shot_to_next_boss(self):
        self.game.encounter.elapsed = self.game.encounter.duration
        self.game.encounter.departure_remaining = DEPARTURE_SECONDS
        self.game.spawn_clock = 0
        fired = []

        def fire():
            fired.append((self.game.phase, self.game.encounter.elapsed))
            self.game.spawn_clock = 10

        with patch.object(self.game, "fire_pattern", side_effect=fire):
            self.game.update(DEPARTURE_SECONDS + ENTRY_SECONDS + 0.01)
        self.assertEqual(len(fired), 1)
        self.assertEqual(fired[0][0], 1)
        self.assertAlmostEqual(fired[0][1], ENTRY_SECONDS)

    def test_invalid_delta_is_rejected(self):
        for dt in (-1, float("inf"), float("nan")):
            with self.subTest(dt=dt), self.assertRaises(ValueError):
                self.game.update(dt)


if __name__ == "__main__":
    unittest.main()
