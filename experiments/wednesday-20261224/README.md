# The blue bowls — Monday and Wednesday

Two-chapter literary work, 24 December 2026. Monday reproduces the original Artist story exactly. Wednesday is new original fiction from the purchaser's point of view. Preserve the first single-chapter edition independently. Both chapters are entirely fictional. No external assets, scripts, network or collection of user data.

Build from this directory: `python tools/build.py OUTPUT.html`. Python standard library only. `python tests/model.py` checks original chapter identity, exact text, and reproducibility. Optional browser qualification: `python tests/browser.py OUTPUT.html EVIDENCE_DIR` (Python Playwright and Chromium executable `/usr/bin/chromium`; container test uses in-memory content). The standalone result can be served as `index.html` in an immutable gallery edition; no sibling source dependencies. Do not replace the original edition or principal artwork.
