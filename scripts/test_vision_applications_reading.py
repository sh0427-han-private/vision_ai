from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def note(name):
    return (ROOT / 'notes' / f'{name}.html').read_text()


def block(page, anchor):
    return page.split(f'id="{anchor}"', 1)[1].split('</section>', 1)[0]


class VisionApplicationReadingTest(unittest.TestCase):
    def test_each_main_section_has_visible_opening_then_details(self):
        chapters = {
            'pixels': ('overview', 'pixels', 'layout', 'resize', 'illumination', 'normalization'),
            'tasks': ('overview', 'visual', 'pipeline', 'iou', 'segmentation_context',
                      'unet_architecture', 'unet_original', 'unet_scope'),
        }
        for page, anchors in chapters.items():
            article = note(page)
            for anchor in anchors:
                with self.subTest(page=page, anchor=anchor):
                    strong, detail = block(article, anchor).split('<details data-study-depth="detail">', 1)
                    self.assertIn('<h3>쉽게 보기</h3>', strong)
                    self.assertIn('<summary>자세히 보기', detail)

    def test_pixels_keeps_the_two_distinct_exercises_visible_in_the_easy_route(self):
        page = note('pixels')
        opening = block(page, 'overview').split('<details', 1)[0]
        self.assertIn('[173, 9, 13]', opening)
        self.assertIn('설명용 한 칸의 빨강·초록·파랑은 <strong>[173, 9, 13]</strong>', opening)
        self.assertIn('직접 자르고 검산한 값이 아닙니다', opening)
        self.assertLess(opening.index('pixel-sample-readout'), opening.index('chapter-pixel-grid'))
        park_window = page.split('id="pixels"', 1)[1].split('id="layout"', 1)[0]
        park, expert = park_window.split('<details data-study-depth="detail">', 1)
        self.assertEqual(page.count('id="rgb-3d"'), 1)
        self.assertIn('id="rgb-3d"', park)
        self.assertIn('130, 122, 103', park)
        self.assertIn('원본 (x 428, y 320): RGB (163, 9, 6)', park)
        self.assertNotIn('park-1280.png', page)
        brightness = block(page, 'illumination').split('<details data-study-depth="detail">', 1)[0]
        self.assertIn('id="brightness"', brightness)
        self.assertIn('합성', brightness)
        self.assertIn('170 × 1.8', brightness)

    def test_tasks_links_outputs_and_counts_overlap_before_formula(self):
        page = note('tasks')
        scene = block(page, 'overview').split('<details', 1)[0]
        self.assertEqual(scene.count('data-vision-output='), 3)
        self.assertIn('무엇?', scene)
        self.assertIn('어디?', scene)
        self.assertIn('어떤 픽셀?', scene)
        simple, technical = block(page, 'iou').split('<details data-study-depth="detail">', 1)
        self.assertEqual(simple.count('data-iou-tile='), 14)
        for labels in ('정답만 20', '겹침 80', '예측만 40'):
            self.assertIn(labels, simple)
        self.assertIn('160/220', technical)
        self.assertIn('unet-flow.svg', page)
        self.assertIn('388 × 388', page)

    def test_responsive_styling_only_targets_these_two_notes(self):
        for slug in ('pixels','tasks'):
            self.assertIn('assets/vision-applications-reading.css', note(slug))
        for slug in ('cnn','vit','statistics','prml'):
            self.assertNotIn('assets/vision-applications-reading.css', note(slug))
