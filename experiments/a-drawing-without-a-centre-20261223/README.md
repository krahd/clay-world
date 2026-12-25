# A drawing without a centre

An incomplete hand drawn by cutting a suspended sheet. Closing an outline causes the enclosed material to fall, carrying its interior marks with it. Any cut that disconnects paper from the mounting rail removes that piece. The artwork contains no recordings, external assets, telemetry, or persistence of visitor actions. The initial hand is a constructed vector contour, not an individual's hand tracing.

Drag or touch to cut; a new sheet is available explicitly. Keyboard: focus the sheet, arrows move the blade, Shift accelerates, Space toggles cutting. Reduced-motion preference suppresses the falling animation while preserving the cut. The material is represented by a four-connected 320 x 420 raster, not a physical paper solver; detached fragments use stylised gravity and rotation, no collision. Small pieces disappear without animation. The retained top row is fixed.

## Reproduce

- `node tests/model.cjs` (Node 22 tested)
- `python3 tools/build.py OUTPUT` (Python standard library only)
- `CHROMIUM_EXECUTABLE=/usr/bin/chromium python3 tests/browser.py OUTPUT EVIDENCE_DIR` (Playwright/Chromium, local headless browser)

The build is a standalone HTML file, with no dependencies at runtime. No sibling source dependencies. Browser tests load exact HTML in memory; real served and native devices are not tested. No claim of physical paper fabrication.
