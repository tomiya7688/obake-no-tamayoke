import math
import random
import unittest

from safe_path_stage import (
    ArenaBounds,
    ScheduledBullet,
    build_witness_path,
    bullet_clears_path,
    generate_safe_path_stage,
    min_clearance_to_path,
    position_at,
)


class SafePathStageTests(unittest.TestCase):
    def test_witness_path_stays_in_bounds_respects_speed_and_has_stops(self):
        bounds = ArenaBounds()
        max_speed = 280.0
        path = build_witness_path(
            duration=12.0,
            bounds=bounds,
            start=(480.0, 545.0),
            max_speed=max_speed,
            rng=random.Random(7),
        )
        self.assertEqual((path[0].x, path[0].y), (480.0, 545.0))
        self.assertAlmostEqual(path[-1].t, 12.0)

        has_stop = False
        has_move = False
        for start, end in zip(path, path[1:]):
            self.assertTrue(bounds.left <= end.x <= bounds.right)
            self.assertTrue(bounds.top <= end.y <= bounds.bottom)
            dt = end.t - start.t
            self.assertGreater(dt, 0.0)
            dist = math.hypot(end.x - start.x, end.y - start.y)
            if dist == 0.0:
                has_stop = True
            else:
                has_move = True
                self.assertLessEqual(dist / dt, max_speed + 1e-6)
        self.assertTrue(has_stop)
        self.assertTrue(has_move)

    def test_exact_clearance_catches_fast_tunneling_bullet(self):
        from safe_path_stage import Waypoint

        stationary = (Waypoint(0.0, 480.0, 500.0), Waypoint(1.0, 480.0, 500.0))
        tunneling = ScheduledBullet(
            spawn_t=0.0, x=0.0, y=500.0, vx=2000.0, vy=0.0, radius=7
        )
        self.assertAlmostEqual(min_clearance_to_path(tunneling, stationary, 1.0), 0.0)
        self.assertFalse(bullet_clears_path(tunneling, stationary, 1.0, 16.0, 4.0))

    def test_generated_stage_guarantees_every_bullet_clears_witness(self):
        def boss_pos(t: float) -> tuple[float, float]:
            return (480.0 + math.sin(t * 0.65) * 260.0, 165.0)

        stage = generate_safe_path_stage(
            duration=10.0,
            boss_position_fn=boss_pos,
            seed=42,
            ring_count=20,
            aimed_count=10,
            fire_interval=0.5,
        )
        self.assertGreater(len(stage.bullets), 50)
        for bullet in stage.bullets:
            clearance = min_clearance_to_path(bullet, stage.witness, stage.duration)
            self.assertGreaterEqual(
                clearance,
                stage.player_radius + bullet.radius + stage.margin - 1e-9,
            )
        # Sanity check position_at interpolation endpoints.
        self.assertEqual(
            position_at(stage.witness, 0.0),
            (stage.witness[0].x, stage.witness[0].y),
        )


if __name__ == "__main__":
    unittest.main()
