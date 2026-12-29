import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import main
import pygame


class PassCardTests(unittest.TestCase):
    def setUp(self):
        with patch.object(main.Game, "load_progress", return_value=False):
            self.game = main.Game()
        self.game.start()
        self.game.spawn_clock = 100

    def tearDown(self):
        pygame.quit()

    def test_card_protects_for_three_seconds_and_bullet_keeps_moving(self):
        game = self.game
        game.pickups = [main.Pickup(game.player.x, game.player.y, "pass")]
        game.update(0)
        self.assertEqual(game.pass_seconds, 3.0)
        self.assertEqual(game.invulnerable, 0)
        bullet = main.Bullet(game.player.x, game.player.y, 10, 0)
        game.bullets = [bullet]
        game.update(0.5)
        self.assertEqual(game.lives, 3)
        self.assertIn(bullet, game.bullets)
        self.assertEqual(bullet.x, game.player.x + 5)
        self.assertEqual(game.pass_seconds, 2.5)
        game.bullets = []
        game.update(2.5)
        self.assertEqual(game.pass_seconds, 0)
        self.assertEqual(game.lives, 3)
        game.bullets = [main.Bullet(game.player.x, game.player.y, 0, 0)]
        game.update(0)
        self.assertEqual(game.lives, 2)
        self.assertEqual(game.invulnerable, main.INVULNERABLE_SECONDS)

    def test_card_does_not_extend_hit_timer_and_pause_freezes_both(self):
        game = self.game
        game.invulnerable = 1.0
        game.pickups = [main.Pickup(game.player.x, game.player.y, "pass")]
        game.update(0)
        self.assertEqual((game.invulnerable, game.pass_seconds), (1.0, 3.0))
        game.state = "paused"
        game.update(2)
        self.assertEqual((game.invulnerable, game.pass_seconds), (1.0, 3.0))
        game.state = "playing"
        game.update(1.0)
        self.assertEqual((game.invulnerable, game.pass_seconds), (0.0, 2.0))
