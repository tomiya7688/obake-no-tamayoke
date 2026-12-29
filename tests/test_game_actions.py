import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import main
import pygame


class GameActionsTests(unittest.TestCase):
    def setUp(self):
        with patch.object(main.Game, "load_progress", return_value=False):
            self.game = main.Game()

    def tearDown(self):
        pygame.quit()

    def test_selection_and_stale_actions(self):
        self.assertFalse(self.game.select_control("title.stage", "extra"))
        self.game.extra_unlocked = True
        self.assertTrue(self.game.select_control("title.stage", "extra"))
        self.assertTrue(self.game.select_control("title.character", "1"))
        self.assertTrue(self.game.invoke_control("title.start"))
        self.assertFalse(self.game.invoke_control("title.start"))
        self.assertFalse(self.game.select_control("title.character", "0"))
        self.assertTrue(self.game.encounter.extra)

    def test_pause_requires_focus_and_resume_is_explicit(self):
        self.game.invoke_control("title.start")
        self.game.handle_event(pygame.event.Event(pygame.WINDOWFOCUSLOST))
        self.assertFalse(self.game.invoke_control("pause.resume"))
        self.game.handle_event(pygame.event.Event(pygame.WINDOWFOCUSGAINED))
        self.assertEqual(self.game.state, "paused")
        self.assertTrue(self.game.invoke_control("pause.resume"))
        self.assertTrue(self.game.invoke_control("game.pause"))
        self.assertTrue(self.game.invoke_control("pause.title"))

    def test_readonly_status_and_save_retry(self):
        self.game.progress_unsaved = True
        self.assertIn(
            "progress.warning", [c.id for c in self.game.available_controls()]
        )
        self.assertFalse(self.game.invoke_control("progress.warning"))
        with patch.object(self.game, "save_progress", return_value=True):
            self.assertTrue(self.game.invoke_control("progress.retry"))
        self.assertFalse(self.game.progress_unsaved)
        self.assertFalse(self.game.invoke_control("progress.retry"))

    def test_requests_expire_when_screen_is_revisited(self):
        start = self.game.control_request("title.start")
        selection = self.game.control_request("title.character", "1")
        self.assertIsNotNone(start)
        self.assertIsNotNone(selection)
        self.assertTrue(self.game.apply_control_request(start))
        self.assertTrue(self.game.invoke_control("game.pause"))
        self.assertTrue(self.game.invoke_control("pause.title"))
        self.assertFalse(self.game.apply_control_request(start))
        self.assertFalse(self.game.apply_control_request(selection))
        self.assertTrue(
            self.game.apply_control_request(self.game.control_request("title.start"))
        )

    def test_request_checks_current_conditions(self):
        self.assertIsNone(self.game.control_request("title.character"))
        self.assertTrue(self.game.invoke_control("title.start"))
        pause = self.game.control_request("game.pause")
        self.game.handle_event(pygame.event.Event(pygame.WINDOWFOCUSLOST))
        resume = self.game.control_request("pause.resume")
        self.assertFalse(self.game.apply_control_request(pause))
        self.assertIsNone(resume)
        self.game.handle_event(pygame.event.Event(pygame.WINDOWFOCUSGAINED))
        resume = self.game.control_request("pause.resume")
        self.game.handle_event(pygame.event.Event(pygame.WINDOWMINIMIZED))
        self.assertFalse(self.game.apply_control_request(resume))
        self.game.handle_event(pygame.event.Event(pygame.WINDOWRESTORED))
        self.game.handle_event(pygame.event.Event(pygame.WINDOWFOCUSGAINED))
        self.assertFalse(self.game.apply_control_request(resume))
        self.assertTrue(
            self.game.apply_control_request(self.game.control_request("pause.resume"))
        )

    def test_close_invalidates_requests(self):
        request = self.game.control_request("title.start")
        with self.assertRaises(SystemExit):
            self.game.handle_event(pygame.event.Event(pygame.QUIT))
        self.assertFalse(self.game.apply_control_request(request))
        self.assertIsNone(self.game.control_request("title.start"))

    def test_selection_change_expires_pending_requests(self):
        selection = self.game.control_request("title.character", "1")
        start = self.game.control_request("title.start")
        self.assertTrue(self.game.select_control("title.stage", "hard"))
        self.assertFalse(self.game.apply_control_request(selection))
        self.assertFalse(self.game.apply_control_request(start))
        self.assertTrue(
            self.game.apply_control_request(
                self.game.control_request("title.character", "1")
            )
        )
