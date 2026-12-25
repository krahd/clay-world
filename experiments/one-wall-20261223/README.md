# One wall
Original Laboratory sound composition, 23 December 2026. Two unpitched striking surfaces establish seven- and five-pulse gestures, with a late transfer of the five-pulse gesture to the near surface. Fixed stereo playback, no interactive musical buttons. Acoustic models are synthetic, not measurements or recordings. No external assets, tracking, or user data.

Reproduce with Python 3.13.5, NumPy 2.3.5: `python3 tools/build.py OUTPUT.html [OUTPUT.wav]`. `python3 tests/model.py` verifies deterministic PCM and score structure. `python3 tests/browser.py OUTPUT.html EVIDENCE_DIR` uses Playwright and `/usr/bin/chromium` for desktop real-duration and touch-emulated decode/seek testing. These tests do not establish human perception, musical quality, native mobile compatibility, or assistive-technology compatibility.

Independent archival candidate; not a selected replacement for the current artwork. Gallery integration requires an explicit Python/NumPy build and test gate. All sounds are newly synthesised from included source.
