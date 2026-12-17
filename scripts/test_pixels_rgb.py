"""Contracts for the lazy, native RGB experiment in the Pixel note."""
from hashlib import sha256
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PixelRgbTest(unittest.TestCase):
    def test_pixels_owns_one_native_lab_and_tensor_only_links_to_it(self):
        pixels = (ROOT / "notes/pixels.html").read_text(encoding="utf-8")
        tensor = (ROOT / "notes/tensor.html").read_text(encoding="utf-8")
        self.assertEqual(pixels.count('id="rgb-3d"'), 1)
        section = pixels.split('id="pixels"', 1)[1].split('id="layout"', 1)[0]
        self.assertIn('id="rgb-3d"', section)
        self.assertIn('rgb-photo-grid', section)
        self.assertIn('href="pixels.html#rgb-3d"', tensor)
        self.assertNotIn('id="rgb-3d"', tensor)
        self.assertIn('id="brightness"', pixels)
        self.assertIn('[H,W,C]', pixels)
        self.assertNotIn('<iframe', section)
        self.assertNotIn('park-1280.png', pixels, "the browser must not fetch the photo on normal note entry")
        self.assertIn('CC BY-SA 4.0', section)
        self.assertIn('1 / 6', section)
        self.assertNotIn('data-rgb-flow', section)
        self.assertNotIn('data-rgb-answer', section)
        self.assertRegex(section, r'<details[^>]*class="rgb-study"[^>]*>')

    def test_source_image_and_study_renderer_revision_are_pinned(self):
        assets = ROOT / "assets/pixels-rgb"
        for name, expected in {
            "park-renderer.js": "829224ec402f75fe9b21d9b795514fc0ac225d0a0c30190d65d9ab7900143d8c",
            "park-1280.png": "8473b68d435a26e2b640a107fcf9b9428c39b15ec4524f051c305f05dca54975",
        }.items():
            self.assertEqual(sha256((assets / name).read_bytes()).hexdigest(), expected)
        script = (assets / "lab.js").read_text(encoding="utf-8")
        self.assertRegex(script, r"import\('\./park-renderer\.js'\)")
        self.assertIn('Vision AI는 그 숫자에서 단서를 찾습니다.', script)
        self.assertNotIn('같은 사진, 다른 질문', script)
        self.assertIn("outlineChannelCells: true", script)
        self.assertNotIn("document.addEventListener('keydown'", script)
        self.assertNotRegex(script, r"import\(['\"]https?://")
        license_note = (assets / "UPSTREAM.md").read_text(encoding="utf-8")
        self.assertIn("6c0564f72f1e12bcac41b3bb83c354c4f32c79f3", license_note)
        self.assertIn("714702049b22a0ed5c808ca7d6bf40b3489c4d95a3dfbd9af8180f69413cfa3c", license_note)


if __name__ == "__main__":
    unittest.main()
