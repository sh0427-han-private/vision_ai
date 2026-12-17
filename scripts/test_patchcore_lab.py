"""Verify that every edge in the slide's static nearest-neighbor figure is exact."""
import json
import re
from html import unescape
import unittest
from xml.etree import ElementTree as ET

from paper_figures import _pc_nearest
from patchcore_lab import patchcore_lab


class PatchcoreFigureTests(unittest.TestCase):
    def test_nearest_edges_end_at_closest_normal_centers(self):
        tree = ET.fromstring(_pc_nearest())
        nodes = list(tree.iter())
        normals = [
            (int(x.attrib["cx"]), int(x.attrib["cy"]))
            for x in nodes
            if x.tag.endswith("circle") and x.attrib.get("r") == "9"
        ]
        paths = [x.attrib["d"] for x in nodes
                 if x.tag.endswith("path") and "stroke-dasharray" in x.attrib]
        self.assertEqual(len(paths), 2)
        self.assertEqual(len(normals), 32)
        for path in paths:
            x, y, ex, ey = map(int, re.findall(r"\d+", path))
            nearest = min(normals, key=lambda n: (x - n[0])**2 + (y - n[1])**2)
            self.assertEqual((ex, ey), nearest)


class PatchcoreFixtureTests(unittest.TestCase):
    def test_html_exposes_same_16_patches_in_both_views_and_one_changed_descriptor(self):
        markup = patchcore_lab()
        fixture = json.loads(unescape(re.search(r'data-pc-fixture="([^"]+)"', markup)[1]))
        self.assertEqual(fixture["side"], 4)
        self.assertEqual(len(fixture["base"]), 16)
        self.assertEqual(re.findall(r'data-pc-patch="(\d+)"', markup),
                         [str(i) for i in range(16)] * 2)
        self.assertEqual(markup.count('aria-pressed="true"'), 2)
        target = fixture["target"]
        self.assertEqual(target, 10)
        self.assertEqual(fixture["base"][target], fixture["scenarios"]["intact"]["xy"])
        self.assertNotEqual(fixture["base"][target], fixture["scenarios"]["nick"]["xy"])
        self.assertTrue(all("정상" in row["source"] for row in fixture["bank"]))
        self.assertNotIn(fixture["extra"], fixture["bank"])


if __name__ == "__main__":
    unittest.main()
