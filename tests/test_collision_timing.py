import unittest

from collision_timing import ContactInterval, circle_contact_interval


class CircleContactIntervalTests(unittest.TestCase):
    def test_crossing_has_open_boundaries(self):
        self.assertEqual(
            circle_contact_interval((-2, 0), (2, 0), 1),
            ContactInterval(0.25, 0.75, False, False),
        )

    def test_stationary_inside_and_outside(self):
        self.assertEqual(
            circle_contact_interval((0, 0), (0, 0), 1),
            ContactInterval(0, 1, True, True),
        )
        self.assertIsNone(circle_contact_interval((1, 0), (1, 0), 1))

    def test_tangent_does_not_overlap(self):
        self.assertIsNone(circle_contact_interval((-2, 1), (2, 1), 1))

    def test_endpoint_overlap_is_included(self):
        self.assertEqual(
            circle_contact_interval((-2, 0), (0, 0), 1),
            ContactInterval(0.5, 1, False, True),
        )

    def test_boundary_entering_is_open_and_leaving_never_overlaps(self):
        self.assertEqual(
            circle_contact_interval((-1, 0), (0, 0), 1),
            ContactInterval(0, 1, False, True),
        )
        self.assertIsNone(circle_contact_interval((-1, 0), (-2, 0), 1))


if __name__ == "__main__":
    unittest.main()
