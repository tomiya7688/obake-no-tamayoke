import os
import unittest
from collections import defaultdict
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

import main


class SweptPickupTests(unittest.TestCase):
    def setUp(self):
        with patch.object(main.Game, "load_progress", return_value=False):
            self.game = main.Game()
        self.addCleanup(pygame.quit)
        self.game.start()

    def move_right_with_item(self, vertical_offset, kind="score"):
        player = self.game.player
        self.game.pickups = [
            main.Pickup(player.x + 18.15, player.y + vertical_offset, kind)
        ]
        keys = defaultdict(bool, {pygame.K_RIGHT: True})
        with patch.object(pygame.key, "get_pressed", return_value=keys):
            self.game.update(0.05)

    def test_collects_crossed_item_even_when_both_endpoints_miss(self):
        self.move_right_with_item(27.175)
        self.assertEqual(self.game.score, 100)
        self.assertEqual(self.game.pickups, [])

    def test_near_miss_is_not_collected(self):
        self.move_right_with_item(29)
        self.assertEqual(self.game.score, 0)
        self.assertEqual(len(self.game.pickups), 1)

    def test_bullet_is_resolved_before_card_collected_in_same_update(self):
        player = self.game.player
        self.game.bullets = [main.Bullet(player.x, player.y, 0, 0)]
        self.game.pickups = [main.Pickup(player.x, player.y, "pass")]
        self.game.update(0.01)
        self.assertEqual(self.game.lives, main.INITIAL_LIVES - 1)
        self.assertAlmostEqual(self.game.pass_seconds, 2.99)

    def test_fatal_hit_prevents_collecting_a_simultaneous_fruit(self):
        player = self.game.player
        self.game.lives = 1
        self.game.bullets = [main.Bullet(player.x, player.y, 0, 0)]
        self.game.pickups = [main.Pickup(player.x, player.y, "apple")]
        self.game.update(0.01)
        self.assertEqual(self.game.state, "gameover")
        self.assertEqual(self.game.lives, 0)
        self.assertEqual(self.game.hits, 1)
        self.assertEqual(self.game.collected["fruit"], 0)

    def test_result_counts_collects_each_kind_and_resets_for_new_run(self):
        self.game.lives = main.MAX_LIVES
        for kind in ("score", "pass", "apple"):
            self.game.pickups = [
                main.Pickup(self.game.player.x, self.game.player.y, kind)
            ]
            self.game.update(0.01)
        self.assertEqual(self.game.collected, {"score": 1, "pass": 1, "fruit": 1})
        self.assertEqual(self.game.lives, main.MAX_LIVES)
        self.assertEqual(self.game.score, 100)
        self.game.hits = 2
        self.game.start()
        self.assertEqual(self.game.hits, 0)
        self.assertEqual(self.game.collected, {"score": 0, "pass": 0, "fruit": 0})

    def test_results_show_counts_only_on_result_screens(self):
        self.game.hits = 2
        self.game.collected = {"score": 3, "pass": 4, "fruit": 5}
        expected = "被弾 2  果物 5  得点カード 3  すり抜けカード 4"
        for state in ("playing", "paused", "gameover", "clear"):
            self.game.state = state
            with self.subTest(state=state), patch.object(self.game, "text") as text:
                self.game.draw()
                rendered = [call.args[0] for call in text.call_args_list]
                self.assertEqual(expected in rendered, state in ("gameover", "clear"))

    def test_card_reached_before_bullet_protects_in_same_frame(self):
        player = self.game.player
        self.game.pickups = [main.Pickup(player.x, player.y, "pass")]
        self.game.bullets = [main.Bullet(player.x - 30, player.y, 400, 0)]
        self.game.update(0.05)
        self.assertEqual(self.game.lives, main.INITIAL_LIVES)
        self.assertAlmostEqual(self.game.pass_seconds, 2.95)

    def test_card_already_touching_precedes_bullet_entering_from_boundary(self):
        player = self.game.player
        self.game.pickups = [main.Pickup(player.x, player.y, "pass")]
        self.game.bullets = [main.Bullet(player.x - 23, player.y, 400, 0)]
        self.game.update(0.05)
        self.assertEqual(self.game.lives, main.INITIAL_LIVES)

    def test_fruit_before_bullet_increases_life_before_hit(self):
        player = self.game.player
        self.game.lives = 1
        self.game.pickups = [main.Pickup(player.x, player.y, "apple")]
        self.game.bullets = [main.Bullet(player.x - 30, player.y, 400, 0)]
        self.game.update(0.05)
        self.assertEqual(self.game.state, "playing")
        self.assertEqual(self.game.lives, 1)

    def test_bullet_before_card_hits_then_grants_remaining_protection(self):
        player = self.game.player
        self.game.pickups = [main.Pickup(player.x, player.y - 35, "pass")]
        self.game.bullets = [main.Bullet(player.x - 30, player.y, 400, 0)]
        self.game.update(0.05)
        self.assertEqual(self.game.lives, main.INITIAL_LIVES - 1)
        self.assertAlmostEqual(self.game.pass_seconds, 3 - (0.05 - 3 / 105))

    def test_contact_order_matches_across_frame_sizes(self):
        results = []
        for steps in ([0.05], [0.01] * 5):
            self.game.start()
            player = self.game.player
            self.game.pickups = [main.Pickup(player.x, player.y - 34, "pass")]
            self.game.bullets = [main.Bullet(player.x - 36, player.y, 400, 0)]
            for step in steps:
                self.game.update(step)
            results.append((self.game.lives, self.game.pass_seconds))
        self.assertEqual(results[0][0], main.INITIAL_LIVES)
        self.assertEqual(results[0][0], results[1][0])
        self.assertAlmostEqual(results[0][1], results[1][1])


if __name__ == "__main__":
    unittest.main()
