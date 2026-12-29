import math
import unittest

from bullet_patterns import DIFFICULTY_PROFILES, generate_pattern, profile_for


class BulletPatternTests(unittest.TestCase):
    def test_difficulty_order_scales_monotonically(self):
        order = ("easy", "normal", "hard", "lunatic", "extra")
        profiles = [DIFFICULTY_PROFILES[name] for name in order]
        for prev, curr in zip(profiles, profiles[1:]):
            self.assertLess(prev.count_scale, curr.count_scale)
            self.assertLess(prev.speed_scale, curr.speed_scale)
            self.assertGreater(prev.interval, curr.interval)

    def test_extra_ignores_normal_difficulty(self):
        self.assertEqual(
            profile_for("easy", extra=True), profile_for("lunatic", extra=True)
        )
        easy_extra, easy_interval = generate_pattern(
            "easy", 0, 0, 1.0, 480, 165, 480, 500, extra=True
        )
        lunatic_extra, lunatic_interval = generate_pattern(
            "lunatic", 0, 0, 1.0, 480, 165, 480, 500, extra=True
        )
        self.assertEqual(easy_extra, lunatic_extra)
        self.assertEqual(easy_interval, lunatic_interval)

    def test_mid_and_last_boss_alternate_finite_nonzero_bullets(self):
        for phase in (0, 1):
            counts = []
            for wave_index in (0, 1):
                bullets, interval = generate_pattern(
                    "lunatic", phase, wave_index, 2.5, 480, 165, 520, 520
                )
                self.assertGreater(len(bullets), 0)
                self.assertGreater(interval, 0.0)
                counts.append(len(bullets))
                for bullet in bullets:
                    speed = math.hypot(bullet.vx, bullet.vy)
                    self.assertTrue(math.isfinite(speed))
                    self.assertGreater(speed, 0.0)
                    self.assertGreater(bullet.radius, 0)
            self.assertNotEqual(counts[0], counts[1])

    def test_aimed_shot_skipped_when_target_equals_origin(self):
        bullets, _ = generate_pattern("normal", 1, 0, 0.0, 480, 165, 480, 165)
        self.assertTrue(all(b.radius != 8 for b in bullets))


if __name__ == "__main__":
    unittest.main()
