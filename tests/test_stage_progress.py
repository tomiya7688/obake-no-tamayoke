import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from stage_progress import (
    DEPARTURE_SECONDS,
    ENTRY_SECONDS,
    PHASE_SECONDS,
    StageProgress,
)
import main
import pygame


class StageProgressTests(unittest.TestCase):
    def test_middle_boss_leaves_before_last_boss_starts(self):
        stage = StageProgress()
        self.assertFalse(stage.advance(PHASE_SECONDS))
        self.assertEqual(stage.label, "中ボス")
        self.assertTrue(stage.departing)
        self.assertFalse(stage.advance(DEPARTURE_SECONDS / 2))
        self.assertAlmostEqual(stage.departure_fraction, 0.5)
        self.assertTrue(stage.advance(DEPARTURE_SECONDS / 2))
        self.assertEqual(stage.label, "ラストボス")
        self.assertFalse(stage.complete)
        self.assertEqual(stage.elapsed, 0)

    def test_stage_clear_requires_last_boss_departure(self):
        stage = StageProgress()
        stage.advance(PHASE_SECONDS + DEPARTURE_SECONDS)
        stage.advance(PHASE_SECONDS)
        self.assertFalse(stage.complete)
        self.assertTrue(stage.departing)
        stage.advance(DEPARTURE_SECONDS)
        self.assertTrue(stage.complete)
        self.assertFalse(stage.advance(100))

    def test_extra_also_has_two_bosses_and_handles_spanning_frames(self):
        stage = StageProgress(extra=True)
        self.assertEqual(stage.phase, 2)
        stage.advance(stage.duration + DEPARTURE_SECONDS + 0.25)
        self.assertEqual(stage.phase, 3)
        self.assertAlmostEqual(stage.elapsed, 0.25)
        stage.advance(stage.duration + DEPARTURE_SECONDS)
        self.assertTrue(stage.complete)

    def test_invalid_time_is_rejected_without_changing_progress(self):
        for dt in (-1, float("inf"), float("-inf"), float("nan")):
            stage = StageProgress()
            before = (
                stage.phase,
                stage.elapsed,
                stage.departure_remaining,
                stage.complete,
            )
            with self.subTest(dt=dt), self.assertRaises(ValueError):
                stage.advance(dt)
            self.assertEqual(
                (
                    stage.phase,
                    stage.elapsed,
                    stage.departure_remaining,
                    stage.complete,
                ),
                before,
            )

    def test_small_frames_eventually_clear_without_rounding_stall(self):
        stage = StageProgress()
        for _ in range(4000):
            stage.advance(1 / 60)
        self.assertTrue(stage.complete)


class GameEncounterTests(unittest.TestCase):
    def setUp(self):
        self.saved = patch.object(main.Game, "save_progress").start()
        patch.object(main.Game, "load_progress", return_value=False).start()
        self.addCleanup(patch.stopall)
        self.game = main.Game()
        self.game.start()

    def tearDown(self):
        pygame.quit()

    def test_new_boss_enters_before_first_shot(self):
        self.game.update(ENTRY_SECONDS / 2)
        self.assertFalse(self.game.bullets)
        self.assertLess(self.game.boss_position().y, 165)
        self.game.update(ENTRY_SECONDS / 2)
        self.assertTrue(self.game.bullets)
        self.assertEqual(self.game.boss_position().y, 165)

    def test_departure_keeps_player_collision_active(self):
        self.game.encounter.advance(PHASE_SECONDS)
        self.game.bullets = [main.Bullet(self.game.player.x, self.game.player.y, 0, 0)]
        self.game.update(0.01)
        self.assertEqual(self.game.lives, main.INITIAL_LIVES - 1)

    def test_hit_before_final_departure_can_cause_game_over(self):
        self.game.encounter.advance(2 * PHASE_SECONDS + DEPARTURE_SECONDS * 2 - 0.025)
        self.game.lives = 1
        self.game.bullets = [
            main.Bullet(self.game.player.x - 30, self.game.player.y, 400, 0)
        ]
        self.game.update(0.05)
        self.assertEqual(self.game.state, "gameover")
        self.assertEqual(self.game.lives, 0)

    def test_middle_departure_checks_hits_and_carries_remaining_time(self):
        self.game.encounter.advance(PHASE_SECONDS + DEPARTURE_SECONDS - 0.025)
        self.game.bullets = [
            main.Bullet(self.game.player.x - 30, self.game.player.y, 400, 0)
        ]
        self.game.update(0.05)
        self.assertEqual(self.game.lives, main.INITIAL_LIVES - 1)
        self.assertEqual(self.game.phase, 1)
        self.assertAlmostEqual(self.game.encounter.elapsed, 0.025)

    def test_bullet_reaching_player_after_departure_is_removed(self):
        self.game.encounter.advance(PHASE_SECONDS + DEPARTURE_SECONDS - 0.005)
        self.game.bullets = [
            main.Bullet(self.game.player.x - 30, self.game.player.y, 400, 0)
        ]
        self.game.update(0.05)
        self.assertEqual(self.game.lives, main.INITIAL_LIVES)
        self.assertEqual(self.game.phase, 1)

    def test_extra_clear_does_not_unlock_or_save_again(self):
        self.game.difficulty = 3
        self.game.extra_selected = True
        self.game.start()
        self.game.encounter.advance(
            2 * self.game.encounter.duration + DEPARTURE_SECONDS
        )
        self.game.update(DEPARTURE_SECONDS)
        self.assertEqual(self.game.state, "clear")
        self.assertFalse(self.game.extra_unlocked)
        self.saved.assert_not_called()

    def test_departure_stops_new_shots_but_existing_bullets_move(self):
        self.game.encounter.advance(PHASE_SECONDS)
        self.game.bullets = [main.Bullet(50, 200, 10, 0)]
        self.game.spawn_clock = 0
        with patch.object(self.game, "fire_pattern") as fire:
            self.game.update(0.1)
            fire.assert_not_called()
        self.assertAlmostEqual(self.game.bullets[0].x, 51)
        self.assertLess(self.game.boss_position().y, 165)
        self.game.draw()

    def test_pause_freezes_departure_and_retry_resets_it(self):
        self.game.encounter.advance(PHASE_SECONDS)
        self.game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_p))
        self.game.update(1)
        self.assertEqual(self.game.encounter.departure_remaining, DEPARTURE_SECONDS)
        self.game.draw()
        self.game.state = "gameover"
        self.game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r))
        self.assertEqual(self.game.phase, 0)
        self.assertFalse(self.game.encounter.departing)

    def test_lunatic_unlock_occurs_only_after_final_departure(self):
        self.game.difficulty = 3
        self.game.encounter.advance(2 * PHASE_SECONDS + DEPARTURE_SECONDS)
        self.game.update(0.01)
        self.saved.assert_not_called()
        self.game.update(DEPARTURE_SECONDS)
        self.assertEqual(self.game.state, "clear")
        self.assertTrue(self.game.extra_unlocked)
        self.saved.assert_called_once()
        self.game.draw()

    def test_extra_patterns_do_not_depend_on_main_difficulty_selection(self):
        self.game.extra_selected = True
        patterns = []
        for difficulty in (0, 3):
            self.game.difficulty = difficulty
            self.game.start()
            self.game.fire_pattern()
            patterns.append([(b.x, b.y, b.vx, b.vy) for b in self.game.bullets])
        self.assertEqual(patterns[0], patterns[1])
        self.assertEqual(self.game.phase, 2)
        self.game.encounter.advance(self.game.encounter.duration + DEPARTURE_SECONDS)
        self.game.draw()


if __name__ == "__main__":
    unittest.main()
