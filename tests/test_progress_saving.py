import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import main
import pygame
from stage_progress import DEPARTURE_SECONDS, PHASE_SECONDS


class ProgressSavingTests(unittest.TestCase):
    def setUp(self):
        scratch = Path(__file__).resolve().parent.parent / "build" / "temp"
        scratch.mkdir(parents=True, exist_ok=True)
        self.directory = tempfile.TemporaryDirectory(dir=scratch)
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "save" / "progress.json"
        self.path_patch = patch.object(main, "SAVE_PATH", self.path)
        self.path_patch.start()
        self.addCleanup(self.path_patch.stop)
        self.game = main.Game()
        self.addCleanup(pygame.quit)

    def test_save_survives_restart_and_failed_replace_preserves_old_file(self):
        self.path.parent.mkdir()
        self.path.write_text('{"extra_unlocked": false}', encoding="utf-8")
        self.game.extra_unlocked = True
        with patch.object(main.os, "replace", side_effect=OSError("blocked")):
            self.assertFalse(self.game.save_progress())
        self.assertEqual(json.loads(self.path.read_text()), {"extra_unlocked": False})
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])
        self.assertTrue(self.game.save_progress())
        self.assertTrue(main.Game.load_progress())
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_failed_unlock_can_be_retried_from_clear_or_title(self):
        self.game.difficulty = 3
        self.game.start()
        self.game.encounter.advance(2 * PHASE_SECONDS + DEPARTURE_SECONDS)
        with patch.object(self.game, "save_progress", return_value=False):
            self.game.update(DEPARTURE_SECONDS)
        self.assertEqual(self.game.state, "clear")
        self.assertTrue(self.game.extra_unlocked)
        self.assertTrue(self.game.progress_unsaved)
        self.game.draw()
        self.game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        self.assertEqual(self.game.state, "title")
        self.game.draw()
        self.game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_s))
        self.assertFalse(self.game.progress_unsaved)
        self.assertTrue(main.Game.load_progress())

    def test_already_saved_unlock_is_not_rewritten(self):
        self.game.extra_unlocked = True
        self.game.difficulty = 3
        self.game.start()
        self.game.encounter.advance(2 * PHASE_SECONDS + DEPARTURE_SECONDS)
        with patch.object(self.game, "save_progress") as save:
            self.game.update(DEPARTURE_SECONDS)
        save.assert_not_called()
        self.assertFalse(self.game.progress_unsaved)
