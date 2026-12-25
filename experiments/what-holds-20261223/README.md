# What holds

A 38-second finite kinetic artwork. The position-based cloth approximation has two initial supports; one releases when accumulated constraint correction crosses a tuned threshold. No keyframed cloth geometry, but the loose thread after release is drawn analytically. Gravity, damped wind and constraint relaxation determine the folds; no self-collision or calibrated physical material model. Generated textile, no external assets.

Build: `python3 tools/build.py /tmp/what-holds.html` (Python 3.13.5, Node 22.16.0, little-endian runtime). Run `node tests/model.mjs`; optional `python3 tests/browser.py /tmp/what-holds.html /tmp/what-holds-review` (Playwright and Chromium). Expected HTML SHA256 `5fc8ecdcba593614b8c835511ff2c152d075433d77ad739d651887d6dfcd2275`. Independent motion-data substitution verified; complete second simulation-to-HTML build timed out. No external network or private assets.
