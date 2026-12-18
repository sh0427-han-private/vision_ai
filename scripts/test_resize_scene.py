"""Generated study pages keep their existing geometry figures and one native footer."""
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]
AUTHOR='메모리 설비/부품기술팀 한상훈(sh0427.han)'

class StudyResizeTests(unittest.TestCase):
    def test_visible_after_four_geometry_cards(self):
        page=(ROOT/'notes/pixels.html').read_text()
        body=page.split('id="resize"',1)[1].split('id="illumination"',1)[0]
        self.assertIn('data-resize-scene',body)
        self.assertEqual(body.count('class="resize-photo-card '),4)
        self.assertLess(body.index('resize-pad'),body.index('data-resize-scene'))
        self.assertLess(body.index('data-resize-scene'),body.index('<details'))
        self.assertIn('24 × 24',body)
        self.assertIn('96 × 96',body)
        self.assertEqual(body.count('viewBox="80 8 24 24"'),2)
    def test_one_visible_credit_without_metadata(self):
        pages=[p for p in [ROOT/'index.html',*(ROOT/'notes').glob('*.html')] if '<footer class="footer"' in p.read_text()]
        self.assertEqual(len(pages),18)
        for p in pages:
            html=p.read_text()
            self.assertEqual(html.count(AUTHOR),1,p)
            self.assertIn('class="site-author">'+AUTHOR+'</span></footer>',html,p)
            self.assertNotIn(AUTHOR,html.split('</head>')[0],p)
            self.assertEqual('assets/resize/scene.js' in html,p.name=='pixels.html',p)
