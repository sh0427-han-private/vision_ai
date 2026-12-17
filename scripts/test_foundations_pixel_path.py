from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SLUGS = 'scalar vector matrix tensor shape dot-product function'.split()


class FoundationsPixelPathTest(unittest.TestCase):
    def test_generated_notes_start_with_accessible_local_figure_and_keep_old_anchors(self):
        for slug in SLUGS:
            with self.subTest(slug=slug):
                html = (ROOT/'notes'/f'{slug}.html').read_text()
                first_section = html.split(f'id="{slug}"><h2>', 1)[1].split('</section>', 1)[0]
                self.assertIn('<figure data-p4-pixel=', first_section)
                self.assertRegex(first_section, r'<svg[^>]+role="img"[^>]+aria-labelledby="[^"]+"')
                self.assertIn('<figcaption>', first_section)
                self.assertLess(first_section.index('<figure data-p4-pixel='), first_section.index('<div class="diagram">'))
                for anchor in ['example', 'python', 'sources']:
                    self.assertIn(f'id="{anchor}"', html)

    def test_brighter_pixels_have_higher_gray_values(self):
        from foundations_pixels import cells
        graphic = cells(((2, 7),), 0, 0)
        self.assertIn('rgb(84,84,84)', graphic)
        self.assertIn('rgb(199,199,199)', graphic)

    def test_font_contrast_across_gray_levels(self):
        import re
        from foundations_pixels import cells

        def luminance(rgb):
            scaled = [channel / 255 for channel in rgb]
            linear = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in scaled]
            return sum(x * w for x, w in zip(linear, (.2126, .7152, .0722)))

        graphic = cells((tuple(range(10)),), 0, 0)
        pairs = re.findall(r'<rect[^>]+fill="rgb\((\d+),\d+,\d+\)"[^>]*/><text[^>]+fill="(#[0-9a-f]+)"', graphic)
        self.assertEqual(len(pairs), 10)
        for value, (gray, hex_ink) in enumerate(pairs):
            hex_ink = hex_ink[1:]
            if len(hex_ink) == 3:
                hex_ink = ''.join(x * 2 for x in hex_ink)
            ink = tuple(int(hex_ink[i:i+2], 16) for i in (0, 2, 4))
            dark, light = sorted([luminance(ink), luminance((int(gray),) * 3)])
            self.assertGreaterEqual((light + .05) / (dark + .05), 4.5, f'Gray value {value}')

    def test_shared_trace_preserves_values_coordinates_and_weighted_results(self):
        from foundations_pixels import trace
        t = trace()
        self.assertEqual(t['rgb'][0][1], (7, 1, 0))
        self.assertEqual(t['rgb'][0][1][0], t['nchw'][0][0][0][1])
        self.assertEqual(t['nchw'][0][0][0], (2, 7))
        self.assertEqual(t['wrong_first_row'], (2, 3))
        self.assertEqual(t['dots'], (-7, 7))
        self.assertEqual(t['terms'], ((2, -7, 4, -6), (7, -2, 6, -4)))
        self.assertEqual(t['relu'], (0, 7))
