"""Caption title/alt names stay stable independently of figure placement."""
import re
from html import unescape
from pathlib import Path
import unittest
from paper_figures import PAPER_FIGURE_META

ROOT = Path(__file__).resolve().parents[1]

class PaperFigureCaptionsTest(unittest.TestCase):
    def test_all_18_diagrams_display_the_same_named_caption_and_alt_without_a_conflicting_index(self):
        note_captions = {}
        for name in ('cnn','vit','patchcore'):
            html = (ROOT/'notes'/f'{name}.html').read_text()
            captions = re.findall(r'<figure class="paper-figure"><img src="../assets/diagrams/paper/([^"]+)" alt="([^"]+)" [^>]+><figcaption>([^<]*)<strong>(.*?)</strong>',html)
            self.assertEqual(len(captions),6,name)
            for filename,alt,spacing,label in captions:
                self.assertNotIn(filename,note_captions)
                self.assertEqual(spacing.strip(),"")
                # The ViT glossary can nest a definition inside an existing title.
                label = re.sub(r'<span class="term-explain">[^<]*</span>', '', label)
                label = unescape(re.sub(r'<[^>]+>', '', label))
                alt = unescape(alt)
                self.assertNotRegex(label,r'^Figure\s+\d+')
                note_captions[filename] = (alt,label)
        self.assertEqual(set(note_captions),set(PAPER_FIGURE_META))
        for image,(title,_) in PAPER_FIGURE_META.items():
            with self.subTest(image=image):
                self.assertEqual(note_captions[image],(title,title))
