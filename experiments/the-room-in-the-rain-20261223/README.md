# The room in the rain

A silent, finite browser artwork, 78 seconds of score time. A dim room across a courtyard is visible only as an indistinct mass except in the lenses of water on glass. The water gradually leaves the pane. The last, enlarged droplet briefly contains an inverted miniature of the room. All imagery is constructed procedurally from original geometry and colour; no photographic sources or external dependencies. The optics and runoff are stylised, not a physically calibrated model.

Build: `python3 tools/build.py /tmp/rain.html`. Open the generated standalone HTML in a modern browser. Pause/Play/Replay; reduced-motion starts paused. Frame-time capping can extend wall-clock duration on slow devices. No network, permissions, user data or installation required.

Qualification: `node tests/model.cjs`; `python3 tests/browser.py /tmp/rain.html /tmp/rain-evidence` with Python Playwright and Chromium at `/usr/bin/chromium`. The latter renders in memory; file navigation was blocked in the test environment. Native browsers and full-duration timing not verified.
