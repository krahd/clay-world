# The shadow was left behind

A single digital photographic print. A chair and two shadows, one separated from its object. This is an authored synthetic scene, not documentary photography. A fixed camera samples one continuously translated chair from left to right; the light is fixed. The earlier floor shadow is recorded before the chair moves, the chair and its later shadow afterwards. No extra chair or shadow object is introduced.

Source derived from the reviewed `two-exposures-20261223` procedural renderer (exact parent archive SHA256 `9737f4d988ff0fad3a2426f1a8e60f17f7c670bd73e72ecbea96158b07a7cab5`); all required source and final raster are included here. No sibling dependencies, external assets, data or network calls.

Build `python3 tools/build.py OUTPUT.html` (stdlib); `OPENBLAS_NUM_THREADS=1 python3 tests/model.py` (Python 3.13.5, NumPy 2.3.5, Pillow 12.3.0); `python3 tests/browser.py OUTPUT.html EVIDENCE_DIR` (Python Playwright and Chromium). Regenerate original plate with `OPENBLAS_NUM_THREADS=1 python3 tools/render.py --width 1200 --samples 4 --plate first`. The default gallery view is the finished print, not a simulation interface. Keep the original raster as exact build input. Optional static reference plates are for comparison, not part of the work.
