import hashlib
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APPROVED = "a24aa711209e5c52d06bbb893bf1c28cebfe68a48ff48984c78d38c4a0a5f759"


class CnnEmbedTests(unittest.TestCase):
    def test_generated_article_contains_one_inline_native_visual_and_keeps_legacy_links(self):
        text = (ROOT / "notes/cnn.html").read_text()
        self.assertEqual(text.count('id="cnn-3d"'), 1)
        section = text.split('id="cnn-3d"', 1)[1].split("</section>", 1)[0]
        self.assertIn("data-cnn-host", section)
        self.assertIn("../assets/cnn-visual/study.js", section)
        self.assertNotIn("<iframe", section)
        for anchor in ("overview", "kernel", "pooling", "architectures", "resnet_problem"):
            self.assertIn(f'id="{anchor}"', text)

    def test_shared_bundle_carries_exact_reviewed_model_input_and_renderer(self):
        directory = ROOT / "assets/cnn-visual"
        provenance = json.loads((directory / "v6-provenance.json").read_text())
        self.assertEqual(provenance["upstream_html_sha256"], APPROVED)
        bundle = (directory / "v6.mjs").read_bytes()
        self.assertEqual(hashlib.sha256(bundle).hexdigest(), provenance["bundle_sha256"])
        renderer = bundle.split(b"/* UPSTREAM_RENDERER_BEGIN */\n", 1)[1].split(b"\n/* UPSTREAM_RENDERER_END */", 1)[0]
        self.assertEqual(hashlib.sha256(renderer).hexdigest(), provenance["invoked_renderer_sha256"])
        self.assertTrue(renderer.endswith(b"const rendererReady = boot();"))
        self.assertEqual(hashlib.sha256(renderer.replace(b"const rendererReady = boot();", b"boot();")).hexdigest(), provenance["renderer_normalized_sha256"])
        raw = re.search(rb"^const DATA_TEXT = (.*);$", bundle, re.M)[1]
        payload = json.loads(raw)
        self.assertEqual(hashlib.sha256(payload.encode()).hexdigest(), provenance["payload_sha256"])
        data = json.loads(payload)
        self.assertEqual(len(data["layers"]), 6)
        self.assertIs(data["trained"], False)
        self.assertEqual(data["top"][0]["name"], "초록 사과 예시")
        self.assertAlmostEqual(data["top"][0]["score"], 1.27677977085, places=6)
        self.assertEqual(data["input"], [32,32,3])
        self.assertEqual([tuple(data["layers"][i]["shape"]) for i in (0,1,2,3)],[
            (32,32,4),(16,16,4),(16,16,16),(8,8,16),
        ])
        self.assertEqual(data["layers"][4]["shape"], [1024])
        self.assertEqual(data["layers"][5]["shape"], [3])
        self.assertEqual(len(data["layers"][2]["tiles"]), 16)
        self.assertTrue(data["layers"][1]["pool"])
        self.assertTrue(data["layers"][3]["pool"])
        self.assertTrue(data["layers"][4]["flat"])
        self.assertEqual(provenance["image"]["rights"], "공개 도메인")


if __name__ == "__main__":
    unittest.main()
