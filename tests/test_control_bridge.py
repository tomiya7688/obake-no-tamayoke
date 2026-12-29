import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import main
import pygame
from control_bridge import ControlBridge, ControlSnapshot


class ControlBridgeTests(unittest.TestCase):
    def setUp(self):
        with patch.object(main.Game, "load_progress", return_value=False):
            self.bridge = ControlBridge()
            self.game = main.Game(self.bridge)
        self.addCleanup(pygame.quit)
        self.addCleanup(self.bridge.close)
        self.bridge.publish(
            ControlSnapshot(
                self.game._control_generation, self.game.available_controls()
            )
        )

    def test_requests_run_only_when_drained_and_stale_requests_fail(self):
        snapshot = self.bridge.snapshot()
        request = snapshot.request("title.start")
        first = self.bridge.submit(request)
        second = self.bridge.submit(request)
        self.assertFalse(first.done())
        self.assertEqual(self.game.state, "title")
        self.bridge.drain(self.game.apply_control_request)
        self.assertTrue(first.result())
        self.assertFalse(second.result())
        self.assertEqual(self.game.state, "playing")
        self.assertIsNone(snapshot.request("title.character"))
        self.assertIsNotNone(snapshot.request("title.character", "1"))

    def test_close_rejects_pending_and_future_requests(self):
        request = self.bridge.snapshot().request("title.start")
        pending = self.bridge.submit(request)
        self.bridge.close()
        self.assertFalse(pending.result())
        self.assertIsNone(self.bridge.snapshot())
        self.assertFalse(self.bridge.submit(request).result())

    def test_cancelled_request_is_not_applied(self):
        request = self.bridge.snapshot().request("title.start")
        pending = self.bridge.submit(request)
        self.assertTrue(pending.cancel())
        self.bridge.drain(self.game.apply_control_request)
        self.assertEqual(self.game.state, "title")

    def test_queue_is_bounded(self):
        request = self.bridge.snapshot().request("title.start")
        pending = [self.bridge.submit(request) for _ in range(64)]
        self.assertFalse(self.bridge.submit(request).result())
        self.bridge.close()
        self.assertTrue(all(not future.result() for future in pending))
