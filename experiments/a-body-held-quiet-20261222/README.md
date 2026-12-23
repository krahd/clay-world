# A body held quiet (2026-12-22)

An audiovisual work in which touching a resonating clay-like surface attenuates its modes instead of exciting them. Powder-like patterns are an interpretation of modal energy, not a physical powder simulation. The same seven time-varying amplitudes control the sound and the appearance of the material. The irregular outline is a visual deformation of an approximate circular membrane basis, not a numerically solved ceramic body. No physical calibration or sampled sound.

Open the standalone build, choose Begin, hold and release the surface. Keyboard: focus the surface, use arrows to move and Space to hold/release. Still pauses; Mute silences audio without freezing the image. No microphone, camera, network, analytics, persistence or external assets at runtime. All content is original procedural code and data.

Build from included data with Python 3 standard library:

```
python tools/build.py /tmp/quiet.html
node tests/model.cjs
```

Regenerate exact source data with Python 3.13, NumPy 2.3.5 and SciPy 1.17.0 (`python tools/render.py`). The binary data contains 400x400 records of 13 bytes: alpha, RGB, seven signed normalized modes (offset 128, scale 126), grain, and edge weight. The output HTML embeds all data. The renderer's floating-point reproducibility is verified in the development environment only.

Browser qualification (Python Playwright with sandbox-enabled Chromium at /usr/bin/chromium; run as non-root):

```
python tests/browser.py /tmp/quiet.html /tmp/quiet-browser
python tests/capture.py /tmp/quiet.html /tmp/quiet-capture
```

The second test records only the internally synthesised master bus using a MediaStreamDestination in the test environment, never a microphone. Neither test is required at runtime. The browser tests use offline in-memory HTML; direct file navigation, deployment, full 77-second real-time cycle, subjective listening, Safari and assistive technology have not been qualified.
