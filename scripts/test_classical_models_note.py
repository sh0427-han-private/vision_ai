from html.parser import HTMLParser
from pathlib import Path
import json
import unittest

from classical_models_note import fit_line, load_fixture

ROOT = Path(__file__).resolve().parents[1]


class NoteParser(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.ids, self.hrefs, self.controls = set(), set(), set()
        self.feed(html)

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if 'id' in attrs:
            self.ids.add(attrs['id'])
        if tag == 'a' and 'href' in attrs:
            self.hrefs.add(attrs['href'])
        if tag == 'select':
            self.controls.add(attrs.get('id'))


class ClassicalModelsNoteTest(unittest.TestCase):
    def test_measured_minus_predicted_residual_and_ordinary_least_squares(self):
        pairs = load_fixture()['regression']
        fit = fit_line(pairs)
        self.assertAlmostEqual(fit['slope'], 1.8)
        self.assertAlmostEqual(fit['intercept'], 1.5)
        self.assertAlmostEqual(fit['predictions'][1], 5.1)
        self.assertAlmostEqual(fit['residuals'][1], -1.1)
        self.assertAlmostEqual(fit['sse'], 1.8)

    def test_discoverable_native_note_with_three_lab_choices_and_no_blanket_sidebar(self):
        path = ROOT / 'notes/classical-models.html'
        self.assertTrue(path.is_file(), 'the native classical-models article was not generated')
        html = path.read_text()
        probe = NoteParser(html)
        self.assertTrue({'features', 'compare', 'distance', 'logistic-rule',
                         'regression', 'decisions', 'sources'} <= probe.ids)
        self.assertEqual(probe.controls, {'ml-probe', 'ml-mode', 'ml-threshold'})
        self.assertIn('data-page="classical-models"', html)
        self.assertEqual(html.count('data-ml-knn-svg'), 1)
        self.assertEqual(html.count('data-ml-logistic-svg'), 1)
        self.assertIn('training.html#split', probe.hrefs)
        self.assertIn('prml.html#ch4', probe.hrefs)
        for relative in ('notes/training.html','notes/prml.html'):
            self.assertIn('classical-models.html#features', NoteParser((ROOT / relative).read_text()).hrefs)
        self.assertIn('notes/classical-models.html', NoteParser((ROOT/'index.html').read_text()).hrefs)
        self.assertNotIn('classical-models.html', (ROOT/'notes/cnn.html').read_text())
        serialized = html.split('id="classical-ml-fixture">',1)[1].split('</script>',1)[0]
        self.assertEqual(json.loads(serialized), load_fixture())
