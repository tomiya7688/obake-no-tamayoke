import os
import unittest
from collections import defaultdict
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import main
import pygame


class SweptCollisionTests(unittest.TestCase):
    def setUp(self):
        with patch.object(main.Game, "load_progress", return_value=False):
            self.game = main.Game()
        self.addCleanup(pygame.quit)
        self.game.start()

    def test_fast_bullet_crossing_between_endpoints_hits(self):
        player = self.game.player
        self.game.bullets = [main.Bullet(player.x - 15, player.y + 20, 640, 0)]
        self.game.update(0.05)
        self.assertEqual(self.game.lives, main.INITIAL_LIVES - 1)

    def test_moving_player_crossing_stationary_bullet_hits(self):
        player = self.game.player
        self.game.bullets = [main.Bullet(player.x + 7, player.y + 22.5, 0, 0)]
        keys = defaultdict(bool, {pygame.K_RIGHT: True})
        with patch.object(pygame.key, "get_pressed", return_value=keys):
            self.game.update(0.05)
        self.assertEqual(self.game.lives, main.INITIAL_LIVES - 1)

    def test_player_reaches_wall_partway_through_frame(self):
        self.game.player.x = main.WIDTH - 30
        player = self.game.player
        self.game.bullets = [main.Bullet(player.x + 4, player.y + 22.8, 90, 0)]
        keys = defaultdict(bool, {pygame.K_RIGHT: True})
        with patch.object(pygame.key, "get_pressed", return_value=keys):
            self.game.update(0.05)
        self.assertEqual(self.game.player.x, main.WIDTH - 26)
        self.assertEqual(self.game.lives, main.INITIAL_LIVES - 1)

    def test_player_pushing_against_wall_has_no_phantom_motion(self):
        self.game.player.x = main.WIDTH - 26
        player = self.game.player
        self.game.bullets = [main.Bullet(player.x + 24, player.y, 0, 0)]
        keys = defaultdict(bool, {pygame.K_RIGHT: True})
        with patch.object(pygame.key, "get_pressed", return_value=keys):
            self.game.update(0.05)
        self.assertEqual(self.game.player.x, main.WIDTH - 26)
        self.assertEqual(self.game.lives, main.INITIAL_LIVES)

    def test_diagonal_wall_clamp_keeps_other_axis_moving(self):
        self.game.player.x = main.WIDTH - 26
        before = self.game.player.copy()
        self.game.bullets = [main.Bullet(before.x, before.y + 28, 0, 0)]
        keys = defaultdict(bool, {pygame.K_RIGHT: True, pygame.K_DOWN: True})
        with patch.object(pygame.key, "get_pressed", return_value=keys):
            self.game.update(0.05)
        self.assertEqual(self.game.player.x, main.WIDTH - 26)
        self.assertGreater(self.game.player.y, before.y)
        self.assertEqual(self.game.lives, main.INITIAL_LIVES - 1)

    def test_near_miss_does_not_hit(self):
        player = self.game.player
        self.game.bullets = [main.Bullet(player.x - 15, player.y + 23, 640, 0)]
        self.game.update(0.05)
        self.assertEqual(self.game.lives, main.INITIAL_LIVES)

    def test_bullet_crossing_during_protection_does_not_hit_after_expiry(self):
        player = self.game.player
        self.game.pass_seconds = 0.04
        self.game.invulnerable = 0.01
        self.game.bullets = [main.Bullet(player.x - 40, player.y, 1600, 0)]
        self.game.update(0.05)
        self.assertEqual(self.game.lives, main.INITIAL_LIVES)

    def test_bullet_crossing_after_protection_expires_hits(self):
        player = self.game.player
        self.game.pass_seconds = 0.01
        self.game.bullets = [main.Bullet(player.x - 40, player.y, 1600, 0)]
        self.game.update(0.05)
        self.assertEqual(self.game.lives, main.INITIAL_LIVES - 1)

    def test_bullet_crossing_before_leaving_screen_hits(self):
        self.game.player.x = 26
        self.game.bullets = [main.Bullet(80, self.game.player.y, -2400, 0)]
        self.game.update(0.05)
        self.assertEqual(self.game.lives, main.INITIAL_LIVES - 1)

    def test_overlapping_at_expiry_hits(self):
        player = self.game.player
        self.game.invulnerable = 0.05
        self.game.bullets = [main.Bullet(player.x, player.y, 0, 0)]
        self.game.update(0.05)
        self.assertEqual(self.game.lives, main.INITIAL_LIVES - 1)

    def test_bullet_leaving_at_expiry_does_not_hit(self):
        player = self.game.player
        self.game.pass_seconds = 0.025
        self.game.bullets = [main.Bullet(player.x, player.y, 920, 0)]
        self.game.update(0.05)
        self.assertEqual(self.game.lives, main.INITIAL_LIVES)
