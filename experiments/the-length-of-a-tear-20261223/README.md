# The length of a tear — Artist, 23 December 2026

A silent, finite 76-second kinetic textile sculpture, developing The selvedge into a one-way separation. Original analytic geometry, no cloth simulation or external assets. Stops at the final composition; optional manual replay. Reduced-motion users start manually.

Build: `python3 tools/build.py /tmp/tear.html`. Expected HTML SHA256 `0b5d1bd5986ddbdff6dc23f0c001e8f153921bccc597effcb6d4d98f4af198c6`.
Model test: `node tests/model.mjs`. Browser test: `python3 tests/browser.py /tmp/tear.html /tmp/tear-evidence` (Playwright and Chromium at /usr/bin/chromium). Optional `--full` tests ordinary-time playback. Full duration did not complete within the local tool timeout; no physical device or human viewing verified.
