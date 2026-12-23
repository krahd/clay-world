# Four rooms at once

An original silent browser artwork, 96 seconds. Four fictional voices occupy one building while its contents disappear. Select a room to read its current fragment; other voices advance on the same clock. Pause and return are available; an untimed complete text is provided below the artwork. Reduced-motion visitors can select a room without starting the clock. The work stores no visitor information and makes no network requests. All drawings and text are original procedural/vector or authored material. No third-party assets.

Build: `python tools/build.py OUT.html` (Python standard library, no network). Test: `node tests/model.cjs`; `python tests/browser.py OUT.html EVIDENCE` (requires Python Playwright and sandbox-enabled Chromium at `/usr/bin/chromium`, run as a non-root user). Browser test uses offline in-memory HTML and controlled-time samples plus short actual playback. This is not a full-duration playback or hosted navigation test.
