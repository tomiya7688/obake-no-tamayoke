import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import main
import pygame


class TitleSelectionTests(unittest.TestCase):
    def setUp(self):
        with patch.object(main.Game, "load_progress", return_value=False):
            self.game = main.Game()
        self.addCleanup(pygame.quit)

    def key(self, key):
        self.game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))

    def test_locked_difficulties_stop_at_both_ends(self):
        self.game.difficulty = 0
        self.key(pygame.K_UP)
        self.assertEqual(self.game.difficulty, 0)
        for _ in range(8):
            self.key(pygame.K_DOWN)
        self.assertEqual(self.game.difficulty, 3)
        self.assertFalse(self.game.extra_selected)

    def test_extra_display_and_start_ignore_prior_difficulty(self):
        self.game.extra_unlocked = True
        self.game.difficulty = 0
        self.key(pygame.K_UP)
        self.assertTrue(self.game.extra_selected)
        with patch.object(self.game, "text") as text:
            self.game.draw()
        labels = [call.args[0] for call in text.call_args_list]
        self.assertIn("ステージ: Extra   ↑ ↓ で選択", labels)
        self.assertFalse(any(label.startswith("難易度:") for label in labels))
        self.key(pygame.K_RETURN)
        self.assertEqual(self.game.state, "playing")
        self.assertTrue(self.game.encounter.extra)
        self.assertEqual(self.game.difficulty, 0)

    def test_extra_wraps_back_to_normal_selection(self):
        self.game.extra_unlocked = True
        self.game.difficulty = 3
        self.key(pygame.K_DOWN)
        self.assertTrue(self.game.extra_selected)
        self.key(pygame.K_DOWN)
        self.assertFalse(self.game.extra_selected)
        self.assertEqual(self.game.difficulty, 0)
        with patch.object(self.game, "text") as text:
            self.game.draw()
        labels = [call.args[0] for call in text.call_args_list]
        self.assertIn("ステージ: easy   ↑ ↓ で選択", labels)
