# Handling

A stationary fragment of fictional impressed clay. The traces emerge when the viewer moves the illumination from directly above towards the edge. Move the light by dragging or tapping the surface; keyboard arrows rotate and incline the light, Home returns to overhead. No automatic motion, tracking, remote requests or storage. All impression fields are original mathematical constructions, not captured or person-derived biometric data.

## Build and qualify

Python 3.13.5; install pinned NumPy and Pillow in requirements.txt. `python tests/model.py` checks deterministic geometry and material fields. `python tools/build.py /absolute/path/output.html` renders and embeds all 25 images in a self-contained HTML. `CHROMIUM_EXECUTABLE=/usr/bin/chromium python tests/browser.py /absolute/path/output.html` uses Playwright and Chromium to check desktop, portrait and narrow profiles. Browser tests load the exact HTML in memory: direct file URLs were blocked by the test environment. Expected HTML SHA256: 5c76417bbb167d9fa24dbf5d0389afb711dd1ff321a1e2a2bec44ec86e8a9983. The artwork interpolates image intensities from 24 pre-rendered azimuths and overhead illumination; not a real-time ray tracer or physical artefact. No sibling dependencies or external assets.
