"""Tests for core/geo.py (FL-031). Run with: python manage.py test core"""

import math
from decimal import Decimal

from django.test import SimpleTestCase

from core.geo import EARTH_RADIUS_KM, bounding_box, distance_km, round_distance_km

# 1 degree of latitude in km with the mean Earth radius (about 111 km)
ONE_DEGREE_KM = EARTH_RADIUS_KM * math.pi / 180


def point_at(lat, lng, distance, bearing_deg):
    """Return the (lat, lng) that is ``distance`` km from a point along a bearing (test helper)."""
    delta = distance / EARTH_RADIUS_KM
    theta = math.radians(bearing_deg)
    phi1, lam1 = math.radians(lat), math.radians(lng)
    phi2 = math.asin(math.sin(phi1) * math.cos(delta) + math.cos(phi1) * math.sin(delta) * math.cos(theta))
    lam2 = lam1 + math.atan2(
        math.sin(theta) * math.sin(delta) * math.cos(phi1),
        math.cos(delta) - math.sin(phi1) * math.sin(phi2),
    )
    return math.degrees(phi2), (math.degrees(lam2) + 540) % 360 - 180


class DistanceKmTests(SimpleTestCase):
    def test_same_point_is_zero(self):
        self.assertEqual(distance_km(12.9716, 77.5946, 12.9716, 77.5946), 0.0)

    def test_one_degree_of_latitude_is_about_111_km(self):
        self.assertAlmostEqual(distance_km(0, 0, 1, 0), 111.195, places=2)
        self.assertAlmostEqual(distance_km(12, 77, 13, 77), 111.2, delta=0.1)

    def test_one_degree_of_longitude_at_equator_is_about_111_km(self):
        self.assertAlmostEqual(distance_km(0, 0, 0, 1), 111.195, places=2)

    def test_one_degree_of_longitude_at_60_north_is_about_half(self):
        self.assertAlmostEqual(distance_km(60, 10, 60, 11), 55.6, delta=0.1)

    def test_known_city_distances(self):
        # Straight-line (great-circle) distances
        self.assertAlmostEqual(distance_km(28.6139, 77.2090, 19.0760, 72.8777), 1148, delta=5)  # Delhi to Mumbai
        self.assertAlmostEqual(distance_km(51.5074, -0.1278, 48.8566, 2.3522), 344, delta=2)  # London to Paris
        self.assertAlmostEqual(distance_km(12.9716, 77.5946, 12.2958, 76.6394), 128, delta=3)  # Bengaluru to Mysuru

    def test_opposite_sides_of_the_earth(self):
        self.assertAlmostEqual(distance_km(0, 0, 0, 180), math.pi * EARTH_RADIUS_KM, places=3)
        self.assertAlmostEqual(distance_km(90, 0, -90, 0), math.pi * EARTH_RADIUS_KM, places=3)

    def test_distance_is_symmetric(self):
        a = distance_km(12.9352, 77.6245, 12.9719, 77.6412)
        b = distance_km(12.9719, 77.6412, 12.9352, 77.6245)
        self.assertAlmostEqual(a, b, places=9)

    def test_accepts_decimal_values(self):
        d = distance_km(Decimal("12.935200"), Decimal("77.624500"), Decimal("12.971900"), Decimal("77.641200"))
        self.assertAlmostEqual(d, distance_km(12.9352, 77.6245, 12.9719, 77.6412), places=6)

    def test_crossing_the_180th_meridian_is_short(self):
        self.assertAlmostEqual(distance_km(0, 179.5, 0, -179.5), ONE_DEGREE_KM, places=2)

    def test_out_of_range_values_raise(self):
        with self.assertRaises(ValueError):
            distance_km(91, 0, 0, 0)
        with self.assertRaises(ValueError):
            distance_km(0, 181, 0, 0)
        with self.assertRaises(ValueError):
            distance_km(0, 0, -90.5, 0)


class BoundingBoxTests(SimpleTestCase):
    def test_one_degree_radius_at_equator_gives_one_degree_each_way(self):
        box = bounding_box(0, 0, ONE_DEGREE_KM)
        self.assertAlmostEqual(box.min_lat, -1, places=6)
        self.assertAlmostEqual(box.max_lat, 1, places=6)
        self.assertAlmostEqual(box.min_lng, -1, places=6)
        self.assertAlmostEqual(box.max_lng, 1, places=6)

    def test_longitude_range_widens_away_from_the_equator(self):
        box = bounding_box(60, 10, ONE_DEGREE_KM / 2)
        self.assertAlmostEqual(box.max_lng - box.min_lng, 2.0, delta=0.01)

    def test_zero_radius_is_the_point_itself(self):
        box = bounding_box(12.9716, 77.5946, 0)
        self.assertAlmostEqual(box.min_lat, 12.9716, places=9)
        self.assertAlmostEqual(box.max_lat, 12.9716, places=9)
        self.assertAlmostEqual(box.min_lng, 77.5946, places=9)
        self.assertAlmostEqual(box.max_lng, 77.5946, places=9)

    def test_matching_radius_steps_around_bengaluru(self):
        for radius in (3, 5, 10):
            box = bounding_box(12.9716, 77.5946, radius)
            self.assertAlmostEqual((box.max_lat - box.min_lat) / 2 * ONE_DEGREE_KM, radius, delta=0.01)
            self.assertLess(box.min_lat, 12.9716)
            self.assertGreater(box.max_lat, 12.9716)

    def test_every_point_inside_the_radius_is_inside_the_box(self):
        centres = [(0, 0), (12.9716, 77.5946), (60, 10), (80, 20), (-33.9, 151.2), (0, 179.9), (45, -179.8)]
        for lat, lng in centres:
            for radius in (3, 5, 10, 500):
                box = bounding_box(lat, lng, radius)
                for bearing in range(0, 360, 15):
                    p_lat, p_lng = point_at(lat, lng, radius * 0.999, bearing)
                    with self.subTest(centre=(lat, lng), radius=radius, bearing=bearing):
                        self.assertLessEqual(distance_km(lat, lng, p_lat, p_lng), radius)
                        self.assertTrue(box.min_lat <= p_lat <= box.max_lat)
                        self.assertTrue(box.min_lng <= p_lng <= box.max_lng)

    def test_circle_over_a_pole_uses_all_longitudes(self):
        box = bounding_box(89, 10, 500)
        self.assertEqual((box.min_lng, box.max_lng), (-180.0, 180.0))
        self.assertEqual(box.max_lat, 90.0)

    def test_circle_crossing_the_180th_meridian_uses_all_longitudes(self):
        box = bounding_box(0, 179.9, 50)
        self.assertEqual((box.min_lng, box.max_lng), (-180.0, 180.0))

    def test_accepts_decimal_values(self):
        box = bounding_box(Decimal("12.9716"), Decimal("77.5946"), Decimal("3"))
        self.assertEqual(box, bounding_box(12.9716, 77.5946, 3))

    def test_invalid_input_raises(self):
        with self.assertRaises(ValueError):
            bounding_box(0, 0, -1)
        with self.assertRaises(ValueError):
            bounding_box(95, 0, 3)


class RoundDistanceTests(SimpleTestCase):
    def test_rounds_to_nearest_half_km(self):
        self.assertEqual(round_distance_km(1.2), 1.0)
        self.assertEqual(round_distance_km(1.3), 1.5)
        self.assertEqual(round_distance_km(2.4), 2.5)
        self.assertEqual(round_distance_km(0.1), 0.0)
        self.assertEqual(round_distance_km(0.25), 0.5)

    def test_custom_step_and_bad_step(self):
        self.assertEqual(round_distance_km(7.3, step=1), 7.0)
        with self.assertRaises(ValueError):
            round_distance_km(1, step=0)
