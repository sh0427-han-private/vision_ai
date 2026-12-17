# Park photo RGB experiment · upstream record

Study owns the optional wrapper (lab.js, lab.css, and scripts/pixels_rgb_lab.py). The renderer and photo are based on the separate Vision AI lecture project. The deployed note never fetches that repository.

| File | Lecture source at [PR #144 merged commit 6c0564f72f1e12bcac41b3bb83c354c4f32c79f3](https://github.com/sh0427-han-private/vision_ai_lecture/commit/6c0564f72f1e12bcac41b3bb83c354c4f32c79f3) | Lecture SHA-256 | Study SHA-256 |
|---|---|---|---|
| park-renderer.js | slidev/lesson/park-renderer.js | 714702049b22a0ed5c808ca7d6bf40b3489c4d95a3dfbd9af8180f69413cfa3c | 829224ec402f75fe9b21d9b795514fc0ac225d0a0c30190d65d9ab7900143d8c |
| park-1280.png | slidev/figures/park-1280.png | 8473b68d435a26e2b640a107fcf9b9428c39b15ec4524f051c305f05dca54975 | Identical |

**Study renderer change:** an opt-in annotation outlines each RGB plane's corresponding center cell using its projected edges, in both 2D and WebGL. This replaces only the line and the dots drawn over the digits in the compact note. The default renderer behavior, source pixels, array values and all animation math and timing stay unchanged.

**Photo:** Paul Harrison, [Central Park in Autumn](https://commons.wikimedia.org/wiki/File:Central_Park_in_Autumn.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The lecture PNG is copied byte for byte; the renderer crops, magnifies, and separates channels on screen. Give the same credit and license for those adaptations.

**Synchronization:** adopt the agreed lecture rendering/math changes and reapply the study-only annotation if still needed. Update both hashes in this record and the Study asset pins in scripts/test_pixels_rgb.py. Verify all six stages in a desktop browser and a portrait 2D fallback, including all three unoccluded center values. Layout and navigation stay in the study wrapper.
