"""Derive the pinned native embed from the approved offline v6 (no inference)."""
import argparse
import base64
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APPROVED = "a24aa711209e5c52d06bbb893bf1c28cebfe68a48ff48984c78d38c4a0a5f759"


def sha(value):
    return hashlib.sha256(value if isinstance(value, bytes) else value.encode()).hexdigest()


def build(offline, out):
    raw = offline.read_bytes()
    if sha(raw) != APPROVED:
        raise ValueError('Only the independently reviewed educational CNN v6 is accepted')
    html = raw.decode()
    font = base64.b64decode(re.search(r'src:url\(data:font/woff2;base64,([^)]*)\)', html)[1], validate=True)
    images = dict(re.findall(r'<img id="([^"]+)"[^>]+src="(data:image/png;base64,[^"]+)"', html))
    if 'apple' not in images:
        raise ValueError('Missing approved input image')
    data, renderer = re.search(r'<script id="data" type="application/json">([\s\S]*?)</script><script>([\s\S]+)</script>', html).groups()
    renderer = renderer.rstrip('\n')
    # The sole orchestration substitution is delaying the last boot() call
    # until host + local font are ready. End-of-line spaces are normalized;
    # metadata records the original and normalized source hashes.
    normalized = '\n'.join(line.rstrip() for line in renderer.split('\n'))
    check, footer = normalized.rsplit('\n', 1)
    if footer != 'boot();' or 'function move(n)' not in check:
        raise ValueError('Unexpected source lifecycle')
    scope = (ROOT / 'scripts/cnn-embed-shell.mjs').read_text()
    module = (
        scope.replace('@@RENDERER@@', check+'\nconst rendererReady = boot();')
        .replace('@@PAYLOAD@@', json.dumps(data, ensure_ascii=False))
        .replace('@@IMAGES@@', json.dumps(images))
    )
    if re.search(r'@@\w+@@', module):
        raise ValueError("Unreplaced token")
    out.mkdir(parents=True, exist_ok=True)
    (out / 'v6.mjs').write_text(module, encoding='utf-8')
    (out / 'pretendard.woff2').write_bytes(font)
    payload = json.loads(data)
    provenance = {
        'upstream_html_sha256': APPROVED, 'renderer_sha256': sha(renderer),
        'renderer_normalized_sha256': sha(normalized),
        'invoked_renderer_sha256': sha(check+'\nconst rendererReady = boot();'), 'payload_sha256': sha(data), 'bundle_sha256': sha(module),
        'font_sha256': sha(font), 'images_sha256': {key:sha(base64.b64decode(value.split(',',1)[1]))
            for key,value in images.items()},
        'image': payload['asset'], 'model': payload['model'], 'trained': payload['trained'],
        'input_shape': payload['input'], 'layer_shapes': [(layer['tag'], layer['shape']) for layer in payload['layers']],
        'calculation_checks': payload['checks'], 'educational_output_scores': payload['top'],
        'runtime': 'Same precomputed educational CNN v6. Standalone page shell scoped for native Canvas reuse only. No online inference.',
    }
    (out / 'v6-provenance.json').write_text(json.dumps(provenance, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('approved_html', type=Path)
    parser.add_argument('--out', type=Path, default=ROOT / 'assets/cnn-visual')
    args = parser.parse_args()
    build(args.approved_html, args.out)
