# Silt register

An independent Clay World laboratory study. A suspended porous ceramic screen intercepts a finite fall of dust above a moving sheet. Move the screen left or right; the openings progressively clog, so similar movements make different marks. The image is an indirect record of elapsed time rather than a direct drawing or stamp.

Build: `python tools/build.py silt-register.html`. Open the resulting self-contained HTML offline. No dependencies, external assets, network requests, or data collection. The Canvas2D rendering is a deliberate sketch, not a native Three.js implementation. Drag the screen or use arrow keys; space or Hold time pauses; New sheet resets.

Tests: `node tests/model.cjs`; `python tests/browser.py silt-register.html evidence` (Python Playwright and sandbox-enabled non-root Chromium, `/usr/bin/chromium`); `python tests/timing.py silt-register.html` is a bounded timing sample; `python tests/journey.py silt-register.html evidence` attempts a full ordinary-time desktop journey. The latter was not fully qualified in the laboratory. Browser screenshots of complete matched model states use accelerated stepping, not human playtesting. No audio. The transport and clog equations are artistic approximations, not a measured physical process.
