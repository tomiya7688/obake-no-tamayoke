import os
import unittest
from collections import defaultdict
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import main
import pygame


class GameControlTests(unittest.TestCase):
    def setUp(self):
        self.load = patch.object(main.Game, "load_progress", return_value=False)
        self.load.start()
        self.addCleanup(self.load.stop)
        self.game = main.Game()
        self.game.start()

    def tearDown(self):
        pygame.quit()

    def test_shift_slows_movement_and_release_restores_speed(self):
        for shift in (pygame.K_LSHIFT, pygame.K_RSHIFT):
            with self.subTest(shift=shift):
                self.game.start()
                start = self.game.player.copy()
                keys = defaultdict(bool, {pygame.K_RIGHT: True, shift: True})
                with patch.object(pygame.key, "get_pressed", return_value=keys):
                    self.game.update(0.05)
                    self.assertAlmostEqual(
                        self.game.player.x - start.x,
                        main.PLAYER_SPEED * main.FOCUS_SPEED_FACTOR * 0.05,
                    )
                    keys[shift] = False
                    self.game.update(0.05)
                self.assertAlmostEqual(
                    self.game.player.x - start.x,
                    main.PLAYER_SPEED * (1 + main.FOCUS_SPEED_FACTOR) * 0.05,
                )

    def test_slow_diagonal_movement_has_same_speed(self):
        start = self.game.player.copy()
        keys = defaultdict(
            bool, {pygame.K_RIGHT: True, pygame.K_UP: True, pygame.K_LSHIFT: True}
        )
        with patch.object(pygame.key, "get_pressed", return_value=keys):
            self.game.update(0.05)
        self.assertAlmostEqual(
            self.game.player.distance_to(start),
            main.PLAYER_SPEED * main.FOCUS_SPEED_FACTOR * 0.05,
        )

    def test_slow_movement_still_detects_bullet_collision(self):
        player = self.game.player
        self.game.bullets = [main.Bullet(player.x + 28, player.y, 0, 0)]
        keys = defaultdict(bool, {pygame.K_RIGHT: True, pygame.K_LSHIFT: True})
        with patch.object(pygame.key, "get_pressed", return_value=keys):
            self.game.update(0.05)
        self.assertEqual(self.game.lives, main.INITIAL_LIVES - 1)

    def test_slow_movement_stops_at_screen_edge(self):
        self.game.player.x = main.WIDTH - 28
        keys = defaultdict(bool, {pygame.K_RIGHT: True, pygame.K_RSHIFT: True})
        with patch.object(pygame.key, "get_pressed", return_value=keys):
            self.game.update(0.05)
        self.assertEqual(self.game.player.x, main.WIDTH - 26)

    def test_focus_indicator_matches_bullet_radius_and_disappears_on_release(self):
        keys = defaultdict(bool, {pygame.K_LSHIFT: True})
        marker = (self.game.screen, (255, 84, 106), tuple(self.game.player), 16)
        with patch.object(pygame.key, "get_pressed", return_value=keys):
            self.game.update(0.05)
            with patch.object(pygame.draw, "circle", wraps=pygame.draw.circle) as draw:
                self.game.draw()
                draw.assert_any_call(*marker, width=2)
            keys[pygame.K_LSHIFT] = False
            self.game.update(0.05)
            with patch.object(pygame.draw, "circle", wraps=pygame.draw.circle) as draw:
                self.game.draw()
                self.assertNotIn(
                    unittest.mock.call(*marker, width=2), draw.call_args_list
                )

    def test_focus_indicator_works_with_right_shift_and_hides_when_paused(self):
        keys = defaultdict(bool, {pygame.K_RSHIFT: True})
        marker = (self.game.screen, (255, 84, 106), tuple(self.game.player), 16)
        with patch.object(pygame.key, "get_pressed", return_value=keys):
            self.game.update(0.05)
        with patch.object(pygame.draw, "circle", wraps=pygame.draw.circle) as draw:
            self.game.draw()
            draw.assert_any_call(*marker, width=2)
        self.game.state = "paused"
        with patch.object(pygame.draw, "circle", wraps=pygame.draw.circle) as draw:
            self.game.draw()
            self.assertNotIn(unittest.mock.call(*marker, width=2), draw.call_args_list)

    def test_escape_and_window_close_exit_from_every_screen(self):
        for state in ("title", "playing", "paused", "gameover", "clear"):
            for event in (
                pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE),
                pygame.event.Event(pygame.QUIT),
            ):
                with (
                    self.subTest(state=state, event=event.type),
                    patch.object(pygame, "quit") as quit_game,
                ):
                    self.game.state = state
                    with self.assertRaises(SystemExit):
                        self.game.handle_event(event)
                    quit_game.assert_called_once()

    def test_focus_loss_and_minimize_freeze_until_explicit_resume(self):
        for event_type in (pygame.WINDOWFOCUSLOST, pygame.WINDOWMINIMIZED):
            with self.subTest(event=event_type):
                self.game.start()
                self.game.bullets = [main.Bullet(80, 240, 10, 20)]
                self.game.invulnerable = 3
                self.game.handle_event(pygame.event.Event(event_type))
                self.game.update(5)
                self.assertEqual(self.game.state, "paused")
                self.assertEqual(self.game.elapsed, 0)
                self.assertEqual(self.game.encounter.elapsed, 0)
                self.assertEqual(
                    (self.game.bullets[0].x, self.game.bullets[0].y), (80, 240)
                )
                self.assertEqual(self.game.invulnerable, 3)
                self.game.handle_event(pygame.event.Event(pygame.WINDOWFOCUSGAINED))
                self.assertEqual(self.game.state, "paused")
                self.game.handle_event(pygame.event.Event(pygame.WINDOWFOCUSLOST))
                self.game.handle_event(pygame.event.Event(pygame.WINDOWMINIMIZED))
                self.assertEqual(self.game.state, "paused")
                self.game.handle_event(
                    pygame.event.Event(pygame.KEYDOWN, key=pygame.K_p)
                )
                self.game.update(0.1)
                self.assertEqual(self.game.state, "paused")
                self.assertEqual(self.game.elapsed, 0)
                self.game.handle_event(pygame.event.Event(pygame.WINDOWRESTORED))
                self.game.handle_event(pygame.event.Event(pygame.WINDOWFOCUSGAINED))
                self.game.handle_event(
                    pygame.event.Event(pygame.KEYDOWN, key=pygame.K_p)
                )
                self.game.update(0.1)
                self.assertEqual(self.game.state, "playing")
                self.assertGreater(self.game.elapsed, 0)

        for state in ("title", "gameover", "clear", "paused"):
            for event_type in (pygame.WINDOWFOCUSLOST, pygame.WINDOWMINIMIZED):
                with self.subTest(inactive_state=state, event=event_type):
                    self.game.state = state
                    self.game.handle_event(pygame.event.Event(event_type))
                    self.assertEqual(self.game.state, state)

    def test_title_return_is_pause_only_and_next_run_is_fresh(self):
        for state in ("gameover", "clear"):
            self.game.state = state
            self.game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_t))
            self.assertEqual(self.game.state, state)
        self.game.state = "playing"
        self.game.score = 500
        self.game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_t))
        self.assertEqual(self.game.state, "playing")
        self.game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_p))
        self.game.draw()
        self.game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_t))
        self.assertEqual(self.game.state, "title")
        self.game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        self.assertEqual(self.game.score, 0)
        self.assertEqual(self.game.lives, main.INITIAL_LIVES)
        self.assertFalse(self.game.bullets)

    def test_repeated_pause_key_does_not_toggle_back(self):
        self.assertEqual(pygame.key.get_repeat(), (0, 0))
        self.game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_p))
        self.game.handle_event(
            pygame.event.Event(pygame.KEYDOWN, key=pygame.K_p, repeat=True)
        )
        self.assertEqual(self.game.state, "paused")

    def test_restore_and_focus_must_both_occur_before_resume(self):
        self.game.handle_event(pygame.event.Event(pygame.WINDOWMINIMIZED))
        self.game.handle_event(pygame.event.Event(pygame.WINDOWFOCUSGAINED))
        self.game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_p))
        self.assertEqual(self.game.state, "paused")
        self.game.handle_event(pygame.event.Event(pygame.WINDOWRESTORED))
        self.game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_p))
        self.assertEqual(self.game.state, "playing")
