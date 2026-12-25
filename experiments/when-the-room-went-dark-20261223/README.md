# When the room went dark

A 92-second silent moving image. A distant lamp goes out, but water on the near glass continues to carry the old light. The illuminated and dark scenes are entirely procedural; the delayed lenses are a fictional temporal effect, not a physical model or a photograph. No network, external media, tracking, storage, or user data. Desktop landscape presentation preferred; miniature details are difficult to discern on narrow portrait displays.

This is a distinct work derived from *The room in the rain* (2026-12-23), not a replacement of its source or the current artwork. The scene geometry and initial rendering code derive from that work; the temporal model and modified optical profiles are new.

Build with Python 3 standard library: `python3 tools/build.py OUTPUT.html`. Open the resulting standalone file in a modern browser. Reduced-motion preference pauses initially; the native button supports play, pause and replay. The score clock advances with visible elapsed time; hidden-tab handling is implemented but not independently tested across browsers.

Model qualification: `node tests/model.cjs`. Optional browser qualification with Python Playwright and `/usr/bin/chromium`: `python3 tests/browser.py OUTPUT.html EVIDENCE_DIR`; `python3 tests/timing.py OUTPUT.html TIMING.json`. Optional complete elapsed-time traversal: `python3 tests/playback.py OUTPUT.html PLAYBACK.json` (requires over 92 seconds of uninterrupted execution; not completed in the original qualification environment). Browser tests use in-memory HTML, not a served URL. No dependencies on sibling experiments or assets.
