"""Automated verification for offline emergency numbers dataset & ray-casting resolver."""

from __future__ import annotations

import math
import unittest

from resolver import load_dataset, resolve_by_coordinates, resolve_by_iso


class TestOfflineEmergencyNumbers(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.dataset = load_dataset()

    def test_dataset_schema_integrity(self) -> None:
        regions = self.dataset["regions"]
        self.assertEqual(self.dataset["schemaVersion"], 1)
        self.assertEqual(self.dataset["defaultIsoCode"], "INTL")
        self.assertGreaterEqual(len(regions), 17)

        seen_codes: set[str] = set()
        for region in regions:
            code = region["isoCode"]
            self.assertNotIn(code, seen_codes, f"Duplicate ISO code {code}")
            seen_codes.add(code)
            self.assertTrue(region["name"])
            self.assertTrue(region["localizedName"])
            self.assertTrue(region["primary"]["number"].isdigit())
            self.assertTrue(region["mountainRescueNote"])
            for sec in region["secondary"]:
                self.assertTrue(sec["number"].isdigit())
            for poly in region["geoPolygons"]:
                self.assertGreaterEqual(len(poly), 3, f"{code} polygon needs >= 3 points")
                for lat, lon in poly:
                    self.assertTrue(-90.0 <= lat <= 90.0, f"{code} lat out of bounds: {lat}")
                    self.assertTrue(-180.0 <= lon <= 180.0, f"{code} lon out of bounds: {lon}")

        self.assertIn("INTL", seen_codes)

    def test_mountain_and_landmark_coordinates(self) -> None:
        cases = [
            # (landmark, lat, lon, expected_iso, expected_primary_number)
            ("Yushan Main Peak, Taiwan", 23.4700, 120.9573, "TW", "119"),
            ("Kinmen, Taiwan", 24.4493, 118.3767, "TW", "119"),
            ("Mount Fuji, Japan", 35.3606, 138.7274, "JP", "119"),
            ("Sapporo, Hokkaido, Japan", 43.0618, 141.3545, "JP", "119"),
            ("Yosemite Valley, US", 37.7456, -119.5936, "US", "911"),
            ("Denali, Alaska, US", 63.0692, -151.0070, "US", "911"),
            ("Banff, Alberta, Canada", 51.1784, -115.5708, "CA", "911"),
            ("Zermatt / Matterhorn, Switzerland", 45.9766, 7.6586, "CH", "1414"),
            ("Hallasan, Jeju, South Korea", 33.3617, 126.5292, "KR", "119"),
            ("Lion Rock, Hong Kong", 22.3529, 114.1870, "HK", "999"),
            ("Blue Mountains, Australia", -33.7152, 150.3119, "AU", "000"),
            ("Milford Track, New Zealand", -44.7897, 167.7919, "NZ", "111"),
            ("Ben Nevis, Scotland, UK", 56.7969, -5.0036, "GB", "999"),
            ("Garmisch / Bavarian Alps, Germany", 47.4917, 11.0955, "DE", "112"),
            ("Chamonix / Mont Blanc, France", 45.9237, 6.8694, "FR", "112"),
            ("Cortina / Dolomites, Italy", 46.5405, 12.1357, "IT", "112"),
            ("Grossglockner, Austria", 47.0742, 12.6947, "AT", "140"),
            ("Bukit Timah, Singapore (precedence over MY)", 1.3547, 103.7764, "SG", "995"),
            ("Mount Kinabalu, Sabah, Malaysia", 6.0753, 116.5588, "MY", "999"),
            ("Pacific Ocean -> INTL fallback", 15.0000, -150.0000, "INTL", "112"),
        ]
        for label, lat, lon, expected_iso, expected_primary in cases:
            with self.subTest(label=label):
                region = resolve_by_coordinates(lat, lon, self.dataset)
                self.assertEqual(region["isoCode"], expected_iso)
                self.assertEqual(region["primary"]["number"], expected_primary)

    def test_invalid_coordinates_fallback_safely(self) -> None:
        for lat, lon in [
            (math.nan, 120.0),
            (23.5, math.inf),
            (95.0, 120.0),
            (-91.0, 0.0),
            (0.0, 181.0),
        ]:
            region = resolve_by_coordinates(lat, lon, self.dataset)
            self.assertEqual(region["isoCode"], "INTL")
            self.assertEqual(region["primary"]["number"], "112")

    def test_polygon_boundary_edges_and_vertices(self) -> None:
        # Kinmen rectangular polygon: [[24.37, 118.21], [24.37, 118.48], [24.53, 118.48], [24.53, 118.21]]
        for label, lat, lon in [
            ("top horizontal edge", 24.53, 118.35),
            ("bottom horizontal edge", 24.37, 118.35),
            ("right vertical edge", 24.45, 118.48),
            ("left vertical edge", 24.45, 118.21),
            ("top-right vertex", 24.53, 118.48),
            ("bottom-left vertex", 24.37, 118.21),
        ]:
            with self.subTest(label=label):
                self.assertEqual(resolve_by_coordinates(lat, lon, self.dataset)["isoCode"], "TW")

    def test_empty_dataset_raises_value_error(self) -> None:
        empty = {"schemaVersion": 1, "defaultIsoCode": "INTL", "regions": []}
        with self.assertRaises(ValueError):
            resolve_by_coordinates(23.47, 120.95, empty)
        with self.assertRaises(ValueError):
            resolve_by_iso("TW", empty)

    def test_iso_lookup_case_insensitive_and_fallback(self) -> None:
        self.assertEqual(resolve_by_iso("ch", self.dataset)["primary"]["number"], "1414")
        self.assertEqual(resolve_by_iso(" JP ", self.dataset)["secondary"][0]["number"], "110")
        self.assertEqual(resolve_by_iso("ZZ", self.dataset)["isoCode"], "INTL")


if __name__ == "__main__":
    unittest.main()
