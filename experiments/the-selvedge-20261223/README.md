# The selvedge

A silent, independently looping browser artwork. An imagined woven surface turns slowly, carrying an opening that never closes materially. Original procedural geometry and colour; not a cloth-physics simulation. No network, external assets, personal data or storage. Pause/resume; reduced motion starts paused.

Build: `python3 tools/build.py OUTPUT.html` (standard library only). Test: `node tests/model.mjs`; `python3 tests/browser.py OUTPUT.html EVIDENCE_DIR` (Playwright, Chromium at /usr/bin/chromium). Model validates one-second samples and exact analytic cycle closure, not every raster frame. Software render speed and native Safari/mobile remain unqualified. No external runtime dependencies.
