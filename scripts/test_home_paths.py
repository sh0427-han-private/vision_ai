"""The home navigation uses only authored, resolvable note links."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import unittest

ROOT = Path(__file__).resolve().parents[1]

class Anchors(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids, self.links = set(), []
        self.feed(path.read_text(encoding='utf-8'))

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if 'id' in attrs:
            self.ids.add(attrs['id'])
        if tag == 'a':
            self.links.append(attrs)

class HomePathsTest(unittest.TestCase):
    def test_ordered_home_routes_above_the_existing_topic_catalog(self):
        home = (ROOT / 'index.html').read_text(encoding='utf-8')
        self.assertEqual(home.count('id="learning-paths"'), 1)
        for topic in ('overview', 'ai', 'vision'):
            self.assertEqual(home.count(f'data-topic-panel="{topic}"'), 1)
        self.assertLess(home.index('id="learning-paths"'), home.index('class="contents-grid"'))
        self.assertIn('assets/home-paths.css', home)
        self.assertIn('data-topic-tab="ai"', home)
        self.assertIn('data-topic-tab="vision"', home)
        for slug, label in [('start','완전 처음'), ('inspection','검사 문제부터'), ('evidence','통계 검증')]:
            self.assertIn(f'data-learning-path="{slug}"',home)
            self.assertIn(label,home)
        self.assertNotIn('id="learning-paths"', (ROOT / 'notes/cnn.html').read_text(encoding='utf-8'))

    def test_all_three_ordered_paths_and_optional_stops_exist_at_native_note_anchors(self):
        home = Anchors(ROOT / 'index.html')
        links = [el for el in home.links if 'data-path-step' in el or 'data-path-extra' in el]
        self.assertEqual(sum('data-path-step' in el for el in links), 9)
        self.assertEqual(sum('data-path-extra' in el for el in links), 2)
        for link in links:
            href = urlsplit(link['href'])
            self.assertFalse(href.scheme or href.netloc or href.query)
            self.assertTrue(href.path.startswith('notes/') and href.fragment)
            self.assertIn(href.fragment, Anchors(ROOT / href.path).ids, link['href'])
        self.assertNotIn('cnn-3d', ' '.join(link['href'] for link in links))
