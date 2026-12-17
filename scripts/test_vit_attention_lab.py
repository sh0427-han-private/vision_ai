import json
import unittest
from html.parser import HTMLParser
from pathlib import Path
from vit_attention_lab import fixture, vit_attention_lab

ROOT = Path(__file__).resolve().parents[1]


class Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.nodes = []
    def handle_starttag(self, tag, attrs):
        self.nodes.append((tag, dict(attrs)))


class VitAttentionLabMarkup(unittest.TestCase):
    def test_exact_fixture_uses_original_image_indices_and_no_hidden_attn_scores(self):
        p = Markup()
        p.feed(vit_attention_lab())
        section = next(a for t, a in p.nodes if t == 'section')
        cfg = json.loads(section['data-va-fixture'])
        self.assertEqual(cfg, fixture())
        self.assertEqual((cfg['side'], cfg['patchSide']), (4, 2))
        self.assertEqual(len([a for t, a in p.nodes if t == 'rect']), 64)
        buttons = [a for t, a in p.nodes if t == 'button']
        for i in range(16):
            self.assertEqual(sum(a['data-va-button'] == str(i) for a in buttons), 3)
        self.assertNotIn('scores', cfg)
        self.assertNotIn('weights', cfg)
        self.assertTrue(all('aria-label' in a for a in buttons))

    def test_build_keeps_existing_links_and_only_vit_page_loads_lab(self):
        notes = ROOT / 'notes'
        html = (notes / 'vit.html').read_text()
        for anchor in ['patches', 'tokens', 'attention', 'encoder', 'limits', 'sources']:
            self.assertIn(f'id="{anchor}"', html)
        self.assertIn('id="patch-size"', html)
        self.assertIn('id="patch-canvas"', html)
        self.assertEqual(html.count('id="vit-token-lab"'), 1)
        for cited in ['https://arxiv.org/abs/2010.11929', 'https://arxiv.org/abs/1706.03762',
                      'https://github.com/google-research/vision_transformer']:
            self.assertIn(cited, html)
        for fn in ['vit-attention-lab.js', 'vit-attention-lab.css']:
            self.assertIn('../assets/'+fn, html)
            self.assertTrue((ROOT/'assets'/fn).exists())
        for path in notes.glob('*.html'):
            if path.name != 'vit.html':
                self.assertNotIn('vit-attention-lab.', path.read_text(), path.name)
        self.assertNotIn('fetch(', (ROOT/'assets'/'vit-attention-lab.js').read_text())
        self.assertIn('마스크 없음', html)
        self.assertIn('학습한 위치 임베딩', html)
        self.assertIn('결함 위치가 아닙니다', html)

if __name__ == '__main__':
    unittest.main()
