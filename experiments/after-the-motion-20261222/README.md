# After the motion

Silent 44-second moving image. A suspended ceramic-like weight is released; its shadow repeats the movement eleven seconds later. The image comes to rest rather than looping automatically. Play/pause and restart are available; reduced-motion starts paused. Original procedural raster assets, no runtime network or data collection. The projected shadow is a composited approximation, not a physically accurate simulation.

Build: `python tools/build.py OUTPUT.html` (Python standard library; supplied assets). Open the result in a browser. Model test: `node tests/model.cjs`. Browser test: `python tests/browser.py OUTPUT.html EVIDENCE_DIR desktop` and `portrait` with Playwright and sandbox-enabled Chromium. The renderer is optional: `python tools/render.py` using NumPy, SciPy and Pillow. Exact reviewed asset bytes are included. Gallery slug: `after-the-motion-20261222`. Archive independently; do not replace the main artwork.
