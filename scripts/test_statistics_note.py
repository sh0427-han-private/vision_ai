from html.parser import HTMLParser
from pathlib import Path
import re
from xml.etree import ElementTree
import unittest

from statistics_note import fixtures, evaluate

ROOT = Path(__file__).resolve().parents[1]


class FigureProbe(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.ids = set()
        self.links = set()
        self.plot_markers = {}
        self.feed(page)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.add(attrs['id'])
        if tag == 'a' and 'href' in attrs:
            self.links.add(attrs['href'])
        if 'data-plot' in attrs:
            self.plot_markers[attrs['data-plot']] = attrs.get('aria-label')


class StatisticsNoteTest(unittest.TestCase):
    def test_paired_effect_is_different_from_zero_but_may_miss_practical_target(self):
        paired = evaluate()['paired']
        self.assertEqual(len(fixtures()['paired']), 8)
        self.assertAlmostEqual(paired['estimate'], 0.925)
        self.assertAlmostEqual(paired['sd'], 0.25495097568)
        self.assertAlmostEqual(paired['se'], 0.09013878189)
        self.assertAlmostEqual(paired['t'], 10.2619536302)
        self.assertEqual(paired['df'], 7)
        self.assertAlmostEqual(paired['p'], 0.00001803658314183056, places=11)
        self.assertAlmostEqual(paired['ci'][0], 0.71185565034)
        self.assertAlmostEqual(paired['ci'][1], 1.13814434966)
        self.assertGreater(paired['ci'][0], 0)
        self.assertLess(paired['ci'][0], 1)
        self.assertGreater(paired['ci'][1], 1)

    def test_welch_uses_unequal_dispersions_and_samples_without_fabricated_pairs(self):
        welch = evaluate()['welch']
        a, b = fixtures()['welch']
        self.assertEqual((len(a), len(b)), (6, 7))
        self.assertAlmostEqual(welch['estimate'], 0.60)
        self.assertAlmostEqual(welch['sd_a'], 1.18321595662)
        self.assertAlmostEqual(welch['sd_b'], 0.25166114784)
        self.assertAlmostEqual(welch['df'], 5.38852125443)
        self.assertAlmostEqual(welch['t'], 1.21871457936)
        self.assertAlmostEqual(welch['p'], 0.27360332059)
        self.assertAlmostEqual(welch['ci'][0], -0.63859482387)
        self.assertAlmostEqual(welch['ci'][1], 1.83859482387)

    def test_anova_compares_between_and_within_mean_squares(self):
        anova = evaluate()['anova']
        self.assertEqual(tuple(map(len, fixtures()['anova'])), (6, 6, 6))
        for actual, expected in zip(anova['means'], (4.5, 3.6, 4.3)):
            self.assertAlmostEqual(actual, expected)
        self.assertAlmostEqual(anova['ss_between'], 2.68)
        self.assertAlmostEqual(anova['ss_within'], 2.10)
        self.assertAlmostEqual(anova['ms_between'], 1.34)
        self.assertAlmostEqual(anova['ms_within'], 0.14)
        self.assertEqual(anova['df'], (2, 15))
        self.assertAlmostEqual(anova['f'], 9.57142857143)
        self.assertAlmostEqual(anova['p'], 0.00209380140028)

    def test_easy_route_precedes_each_optional_detail(self):
        article = (ROOT / 'notes/statistics.html').read_text()
        self.assertIn('먼저 쉽게 → 자세한 계산', article)
        for anchor in ('sampling', 'describe', 'paired', 'welch', 'intervals', 'anova', 'choose'):
            with self.subTest(anchor=anchor):
                block = article.split(f'id="{anchor}"', 1)[1].split('</section>', 1)[0]
                easy, detail = block.split('<details data-stats-level="detail">', 1)
                self.assertIn('<h3>쉽게 보기</h3>', easy)
                self.assertIn('<summary>자세히 보기', detail)
                self.assertNotIn('<math', easy)
                if anchor != 'choose':
                    self.assertIn('role="img"', easy)
                if anchor in ('describe', 'paired', 'welch'):
                    self.assertIn('<math display="block"', detail)

    def test_welch_plot_keeps_two_equal_observations_visible(self):
        article = (ROOT / 'notes/statistics.html').read_text()
        xml = re.search(r'<svg data-plot="welch".*?</svg>', article, re.S).group()
        dots = ElementTree.fromstring(xml).findall('circle')
        self.assertEqual(len(dots), 13)
        b = [(dot.attrib['cx'], dot.attrib['cy']) for dot in dots if dot.attrib['fill'] == '#11796c']
        self.assertEqual(len(b), 7)
        self.assertEqual(len({x for x, _ in b}), 6)
        self.assertEqual(len(set(b)), 7, "Equal errors are separate wafers and must not cover one another.")

    def test_intro_and_interval_guide_are_usable_without_disclosure(self):
        article = (ROOT / 'notes/statistics.html').read_text()
        opening = article.split('id="sampling"', 1)[1].split('<details data-stats-level="detail">', 1)[0]
        self.assertIn('3.6', opening)
        self.assertIn('3.1', opening)
        for href in ('#paired', '#welch', '#anova'):
            self.assertIn(f'href="{href}"', opening)
        chart = article.split('id="intervals"', 1)[1].split('<details data-stats-level="detail">', 1)[0]
        self.assertIn('0.71~1.14', chart)
        self.assertIn('차이 없음', chart)
        self.assertIn('최소 목표 +1', chart)
        self.assertIn('아직 확인할 수 없어요', chart)

    def test_native_page_is_discoverable_from_ai_and_both_neighbor_notes(self):
        article = (ROOT / 'notes/statistics.html').read_text()
        probe = FigureProbe(article)
        self.assertTrue({'sampling', 'describe', 'paired', 'welch', 'intervals',
                         'anova', 'choose', 'sources'} <= probe.ids)
        self.assertEqual(set(probe.plot_markers), {'sampling', 'spread', 'paired', 'welch', 'intervals', 'anova'})
        self.assertTrue(all(probe.plot_markers.values()))
        self.assertTrue({'training.html#split', 'prml.html#ch1'} <= probe.links)
        self.assertIn('data-page="statistics"', article)
        self.assertEqual(article.count('<math display="block"'), 3)
        self.assertIn('role="region" aria-label="조명별 오차 관측값" tabindex="0"', article)
        for path in ('notes/training.html', 'notes/prml.html'):
            self.assertIn('statistics.html#sampling', FigureProbe((ROOT / path).read_text()).links)
        self.assertIn('notes/statistics.html', FigureProbe((ROOT / 'index.html').read_text()).links)
        self.assertNotIn('statistics.html', (ROOT / 'notes/tensor.html').read_text())
