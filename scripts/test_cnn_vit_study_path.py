import math
import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
class Article(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids = {}
        self.assets = []
        self.paths = []
        self.feed(text)
    def handle_starttag(self, name, attrs):
        d = dict(attrs)
        if d.get('id'):
            self.ids[d['id']] = name
        if name in ('img','script','link','a'):
            value = d.get('src') or d.get('href')
            if value:
                self.assets.append(value)
        if d.get('data-learning-path'):
            self.paths.append(d['data-learning-path'])

class StudyPathTests(unittest.TestCase):
    def text(self, note):
        return (ROOT/'notes'/f'{note}.html').read_text()

    def test_native_cnn_path_preserves_anchors_figures_interactions_and_sources(self):
        html = self.text('cnn')
        page = Article(html)
        wanted = {
            'overview','kernel','convolution','channels','shape','nonlinear','pooling','architectures',
            'resnet_problem','residual_block','residual_shape','resnet_bottleneck','resnet_scope','sources',
            'conv-position','conv-input','conv-output','conv-value',
        }
        self.assertTrue(wanted <= page.ids.keys())
        for src in ('../assets/diagrams/convolution-step.svg','../assets/diagrams/resnet-skip.svg','https://arxiv.org/abs/1512.03385'):
            self.assertIn(src,page.assets)
        self.assertEqual(page.paths,['cnn'])
        self.assertIn('가까운 숫자를 비교',html)
        self.assertIn('−2 → 0, 0.5 → 0.5',html)
        self.assertIn('[2.3, −0.8]',html)
        self.assertIn('[B,128,28,28]',html)
        self.assertIn('칸의 위치 정보 일부',html)
        self.assertNotIn('<iframe', html)
        self.assertNotIn('cnn-visual', html)

    def test_native_vit_path_preserves_live_lab_and_real_source_scope(self):
        html = self.text('vit')
        page = Article(html)
        self.assertTrue({
            'problem','patches','tokens','attention','encoder','limits','sources','patch-size','patch-result','vit-token-lab'
        } <= page.ids.keys())
        for ref in ('https://arxiv.org/abs/2010.11929','https://arxiv.org/abs/1706.03762','../assets/vit-attention-lab.js'):
            self.assertIn(ref,page.assets)
        self.assertEqual(page.paths,['vit'])
        self.assertIn('A2와 D3',html)
        self.assertIn('토큰 순서열',html)
        self.assertIn('14.25',html)
        self.assertIn('위치 임베딩은 순서와 연결된 학습 가능한 값',html)
        self.assertIn('학습 때 보지 못한 카메라',html)
        self.assertNotIn('Vision-AI-CNN-Apple-Softmax',html)

    def test_compact_same_example_before_background_and_wide_diagrams(self):
        for model, anchor, link, snippets in (
            ('cnn', 'overview', '#convolution', ('반응 3', '반응 0')),
            ('vit', 'problem', '#vit-token-lab', ('A2', 'D3', '0.82')),
        ):
            with self.subTest(model=model):
                section = self.text(model).split(f'id="{anchor}"><h2>', 1)[1].split('</section>', 1)[0]
                figure = section.split(f'data-first-model-example="{model}"', 1)
                self.assertEqual(len(figure), 2, 'a useful small example must open each note')
                self.assertNotIn('paper-figure', figure[0])
                initial, _ = figure[1].split('</figure>', 1)
                for mark in ('처음 예시', 'viewBox="0 0 320 ', 'figcaption', f'href="{link}"', *snippets):
                    self.assertIn(mark, initial)

    def test_same_cnn_input_and_vit_coordinates_as_the_live_labs(self):
        from model_openings import CONV_ROW, CONV_KERNEL
        from vit_attention_lab import fixture
        js = (ROOT/'assets'/'site.js').read_text()
        source = json.loads(re.search(r'const input_values = (.*?);', js)[1])
        weights = json.loads(re.search(r'const kernel = (.*?);', js)[1])
        self.assertEqual(source, [list(CONV_ROW)]*5)
        self.assertEqual(weights, [list(x) for x in CONV_KERNEL])
        self.assertEqual([sum(w*source[r][s+c] for r,row in enumerate(weights)
                              for c,w in enumerate(row)) for s in (0,2)], [3, 0])
        x = fixture()
        def patch(i):
            row, col = divmod(i,x['side'])
            return [x['image'][row*2+y][col*2+c] for y in range(2) for c in range(2)]
        self.assertEqual(patch(x['query']), [0.82,.19,.79,.24])
        self.assertEqual(patch(x['key']), patch(x['query']))

    def test_independent_worked_values(self):
        a=[2,-1];b=[.3,.2]
        self.assertEqual([x+y for x,y in zip(a,b)],[2.3,-.8])
        self.assertEqual([max(0,x+y) for x,y in zip(a,b)],[2.3,0])
        def spatial(n,k,p=0,s=1,d=1):return (n+2*p-d*(k-1)-1)//s+1
        self.assertEqual((spatial(5,3),spatial(5,3,s=2),spatial(5,3,p=1)),(3,2,5))
        self.assertEqual(spatial(56,1,s=2),28)
        self.assertEqual((224//16)**2+1,197)
        self.assertEqual((448//16)**2+1,785)
        logits=[2,1,0];weights=[math.exp(v)/sum(math.exp(w) for w in logits) for v in logits]
        self.assertEqual(round(sum(x*y for x,y in zip(weights,[10,20,30])),2),14.25)
        self.assertEqual(197**2,38809)
        self.assertEqual(785**2,616225)

if __name__ == '__main__':
    unittest.main()
