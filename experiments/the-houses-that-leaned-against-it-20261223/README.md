# The houses that leaned against it

A single original computational print. Standalone HTML includes the lossless drawing generated from code, without imported images, fonts, or network services. A fictional place, not a documentary reconstruction.

Build: `python3 tools/build.py OUTPUT.html` (Python 3.13.5, NumPy 2.3.5, Pillow 12.3.0). Model: `python3 tests/model.py`. Browser qualification: `python3 tests/browser.py OUTPUT.html EVIDENCE_DIR` (Playwright and local Chromium at `/usr/bin/chromium`; reviewed offline content only). Gallery stage requires explicit Python dependencies/model gate. Display font varies by system; generated image pixels do not.
