"""Chapter jump targets are unique on native notes and stay in article order."""
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest
ROOT = Path(__file__).resolve().parents[1]

class AttrParser(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.ids = []
        self.links = []
        self.feed(source)
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag=='a' and attrs.get('href','').startswith('#'):
            self.links.append(attrs['href'][1:])

class ChapterNavigationTest(unittest.TestCase):
    def test_only_native_notes_have_one_chapter_list_with_existing_section_ids(self):
        count = 0
        for path in (ROOT/'notes').glob('*.html'):
            html = path.read_text()
            if 'data-legacy-redirect="true"' in html:
                self.assertNotIn('id="chapter-jumps"',html,path.name)
                continue
            count += 1
            self.assertEqual(html.count('id="chapter-jumps"'),1,path.name)
            self.assertEqual(html.count('aria-label="이 페이지 목차"'),1,path.name)
            self.assertLess(html.index('</header><details'),html.index('class="article-section"'),path.name)
            inside=html.split('id="chapter-jumps"',1)[1].split('</details>',1)[0]
            targeted = AttrParser(inside).links
            sections = re.findall(r'<section class="article-section" id="([^"]+)"',html)
            self.assertEqual(targeted,sections,path.name)
            self.assertEqual(len(targeted),len(set(targeted)),path.name)
        self.assertGreaterEqual(count,17)
        self.assertNotIn('id="chapter-jumps"',(ROOT/'index.html').read_text())
