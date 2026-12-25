# The seam does not end

A reversible digital textile presented as two plates. Both derive from one interleaved two-layer crossing model. At the boundaries the layers exchange order. No external imagery or network dependency.

Build with Python and Pillow 12.3.0: `python build.py OUTPUT.html`. To produce separate plates and the binary crossing structure: `python weave.py OUTPUT_DIRECTORY`. The crossing structure is a discrete model, not a loom-ready pattern; no physical fabrication or tension validation is claimed.

Tests: `python test_model.py`; `python test_browser.py OUTPUT.html EVIDENCE_DIR` (Playwright, Chromium at /usr/bin/chromium). The built HTML is self-contained. This is a separate work, not a replacement for the principal Clay World release.
