# The blue bowls

Original short fiction, browser reading edition. No third-party assets, network requests, scripts in the reading edition, or reader data collection. All characters and events are fictional.

Build from this directory: `python tools/build.py OUTPUT.html`. Check exact text and deterministic assembly: `python tests/model.py`. Browser test: `python tests/browser.py OUTPUT.html EVIDENCE_DIR` (Python Playwright, `/usr/bin/chromium`; in-memory rendering, not live serving). The build uses Python standard library only.
