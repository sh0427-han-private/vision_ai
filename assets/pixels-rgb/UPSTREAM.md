# Park photo RGB experiment · upstream record

The site owns the optional wrapper (lab.js, lab.css, and scripts/pixels_rgb_lab.py). The renderer and source photo are pinned byte-for-byte from the separate Vision AI lecture project. The deployed note never fetches that repository.

| Here | Lecture source at [PR #144 merged commit 6c0564f72f1e12bcac41b3bb83c354c4f32c79f3](https://github.com/sh0427-han-private/vision_ai_lecture/commit/6c0564f72f1e12bcac41b3bb83c354c4f32c79f3) | SHA-256 |
|---|---|---|
| park-renderer.js | slidev/lesson/park-renderer.js | 714702049b22a0ed5c808ca7d6bf40b3489c4d95a3dfbd9af8180f69413cfa3c |
| park-1280.png | slidev/figures/park-1280.png | 8473b68d435a26e2b640a107fcf9b9428c39b15ec4524f051c305f05dca54975 |

**Photo:** Paul Harrison, [Central Park in Autumn](https://commons.wikimedia.org/wiki/File:Central_Park_in_Autumn.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The original lecture photo is copied here without changing the PNG bytes; the renderer crops, magnifies, and separates channels on screen. Give the same credit and license for those adaptations.

**Synchronization:** make rendering/math changes in the lecture renderer first. When adopting a new version, copy the agreed current bytes into this folder, update this record and the hash assertions in scripts/test_pixels_rgb.py, and verify the actual six-stage note in a desktop and mobile browser. Study-only layout, labels and navigation stay in the wrapper; don't make note-specific edits to the snapshot.
