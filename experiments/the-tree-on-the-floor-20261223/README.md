# The tree on the floor

A suspended drawing of a winter tree, on paper that can be cut anywhere. Disconnected portions fall and remain visible below the suspended drawing. No prescribed cut or completion condition. Drag to cut, or use arrow keys and Space. Shift changes the keyboard step; New sheet starts a fresh drawing. Reduced motion places detached fragments at rest immediately.

All imagery is original procedural Canvas2D drawing; no external images, network calls, or stored visitor data. The connected-component model is adapted from the previous Clay World paper experiment. The simulation is a planar theatrical representation, not a validated physical model: fragments may overlap, floor contact uses bounding boxes, and cut dust is accounted for but not rendered.

Build: `python3 tools/build.py OUTPUT.html` (standard library, no sibling dependencies). Validate: `node tests/model.cjs`; `python3 tests/browser.py OUTPUT.html EVIDENCE_DIR` (Python Playwright, installed Chromium, optional CHROMIUM_EXECUTABLE). Verified using Node 22 and Python 3.13, Chromium desktop and touch emulation. Actual devices and assistive technology not tested.
