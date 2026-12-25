# El orden

Two drawings of the same field of parallel lines. Three compactly supported rotations are applied in opposite order. A single rust-coloured line maintains its identity in each plate. No external image or source is required.

Build with Python 3.13.5 and NumPy 2.3.5: `python -B build.py OUTPUT.html`. The resulting standalone HTML contains both vector drawings. `python -B test_model.py OUTPUT.html` checks inversion, sampled local area preservation, line counts and differing geometry. `python -B test_browser.py OUTPUT.html EVIDENCE_DIR` uses Playwright and system Chromium. The drawings remain paired in narrow viewports; native browser zoom can be used for detail. The continuous mathematical map preserves area and is invertible; the displayed polylines are sampled approximations and actual finite-width ink strokes can overlap. No physical print is claimed.
