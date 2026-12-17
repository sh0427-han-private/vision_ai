"""Check reader-facing additions, actual quantities, and preserved navigation."""
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
TRAINING = ROOT / "notes" / "training.html"
ATLAS = ROOT / "notes" / "cs231n.html"
EXPERT_ANCHORS = ("map", "classification", "linear", "optimization", "nn", "training",
                  "cnn", "architectures", "visualization", "transfer", "modern", "study-path", "sources")


class Index(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.items = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        self.items.append((tag, dict(attrs)))

    def matches(self, attr):
        return [attrs for _, attrs in self.items if attr in attrs]

    def anchors(self):
        return tuple(attrs["id"] for tag, attrs in self.items if tag == "section")


class LearningPathsTests(unittest.TestCase):
    def test_new_opening_charts_reuse_later_worked_examples(self):
        training = Index(TRAINING.read_text())
        atlas = Index(ATLAS.read_text())
        self.assertEqual([mark["data-learning-opening"] for mark in training.matches("data-learning-opening")],
                         ["training"])
        self.assertEqual([mark["data-learning-opening"] for mark in atlas.matches("data-learning-opening")],
                         ["cs231n"])
        expected = [(row["data-teaching-threshold"], row["data-fp"], row["data-fn"])
                    for row in training.matches("data-teaching-threshold")]
        actual = [(row["data-opening-cutoff"], row["data-fp"], row["data-fn"])
                  for row in training.matches("data-opening-cutoff")]
        self.assertEqual(actual, expected)
        differences = [int(mark["data-cs-delta"]) for mark in atlas.matches("data-cs-delta")]
        self.assertEqual(differences, [1, 0, 2])
        figure = atlas.matches("data-learning-opening")[0]
        self.assertEqual(float(figure["data-l1"]), sum(abs(d) for d in differences))
        self.assertAlmostEqual(float(figure["data-l2"]), sum(d*d for d in differences) ** .5)

    def test_opening_and_charts_use_actual_math(self):
        training = Index(TRAINING.read_text())
        self.assertEqual(training.anchors(), ("start", "loop", "split", "cv", "metrics", "report", "sources"))
        move = training.matches("data-weight-step")[0]
        self.assertEqual(float(move["data-from-prediction"]), 2.0)
        self.assertAlmostEqual(float(move["data-to-prediction"]), 3.6)
        self.assertEqual(float(move["data-from-loss"]), 4.0)
        self.assertAlmostEqual(float(move["data-to-loss"]), .16)
        folds = training.matches("data-validate-fold")
        self.assertEqual([row["data-validate-fold"] for row in folds], ["A", "B", "C"])

    def test_static_threshold_example_reuses_current_browser_fixture(self):
        training = Index(TRAINING.read_text())
        site = (ROOT / "assets" / "site.js").read_text()
        fixture = [(int(y), float(score)) for y, score in re.findall(r"\{y:(\d),p:(\.\d+)\}", site)]
        self.assertEqual(len(fixture), 10)
        points = [(int(point["data-true"]), float(point["data-teaching-score"]))
                  for point in training.matches("data-teaching-score")]
        self.assertCountEqual(points, fixture)
        examples = training.matches("data-teaching-threshold")
        self.assertEqual([float(row["data-teaching-threshold"]) for row in examples], [.50, .70])
        for row in examples:
            threshold = float(row["data-teaching-threshold"])
            matrix = {"tp": 0, "fp": 0, "fn": 0, "tn": 0}
            for known, score in fixture:
                matrix[{(1, True): "tp", (0, True): "fp", (1, False): "fn", (0, False): "tn"}[
                    (known, score >= threshold)
                ]] += 1
            for key in matrix:
                self.assertEqual(int(row[f"data-{key}"]), matrix[key])

    def test_atlas_has_paths_with_expert_anchors_and_figures_intact(self):
        text = ATLAS.read_text()
        atlas = Index(text)
        self.assertEqual(atlas.anchors(), EXPERT_ANCHORS)
        self.assertEqual(len(atlas.matches("data-cs-reading-path")), 4)
        self.assertEqual(tuple(el["data-cs-checkpoint"] for el in atlas.matches("data-cs-checkpoint")),
                         EXPERT_ANCHORS[1:-2])
        self.assertIn("cs231n-learning-loop.svg", text)
        self.assertIn("https://cs231n.github.io/classification/", text)
        self.assertIn("reference-visuals", text)
        for anchor in EXPERT_ANCHORS[1:-2]:
            self.assertIn(f'href="#{anchor}"', text)


if __name__ == "__main__":
    unittest.main()
