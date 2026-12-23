# An object in five voices

A fixed ceramic-like relief is an audible score: 46 incisions on five rings are traversed by a moving reader. Touch or use the radius control to listen to a different ring or the overlap of adjacent rings; reverse the reading direction. Explicit Listen starts local synthesized audio; Pause and hiding the page stop playback. No external media, network, storage or tracking. This is an authored mapping from material geometry to sound, not an acoustic simulation or a recording of clay.

## Build

`python tools/build.py /tmp/voices.html` (Python standard library; includes the supplied PNG and score). Open the self-contained HTML in a browser. To regenerate the original procedural texture: `python tools/render.py /tmp/plate.png` (NumPy 2.3.5, SciPy 1.17.0, Pillow 12.3.0 in reference environment); compare with `assets/plate.png`. Exact HTML reproduction uses the included PNG, so renderer dependencies are not required for the gallery build.

## Qualification

`node tests/model.cjs /tmp/reading.wav` (optional deterministic mono sample of an outward reading, not a recording of browser audio).
`python tests/browser.py /tmp/voices.html /tmp/browser-evidence` (Playwright, installed Chromium at /usr/bin/chromium, sandbox-enabled non-root runner).
`python tests/revolution.py /tmp/voices.html /tmp/revolution-evidence` (same; actual file navigation and one full revolution, allow at least 20 seconds; append --memory if the testing environment blocks file navigation).

The score is shared by the renderer and audio model. Read direction, chunking, modal signal and bounded peak are checked by the model test. No physical acoustic fidelity, human listening or cross-browser qualification is implied. Source and asset are original procedural work.
