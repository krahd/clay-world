# The survey remains

An eighty-four-second autonomous moving image. An imagined landscape deforms and divides, while the survey of its original parcel boundaries remains fixed. The film ends and can be replayed; the timeline is optional. There is no collected input, external asset, network access, persistent storage, sound or analytics. The source does not depict an actual territory or real property data.

## Build and run

Python 3 (standard library): `python tools/build.py OUTPUT.html`. Open the standalone HTML in a normal browser, or serve the identical file from the archive gallery. No dependencies, fonts, assets or WebGL. Canvas2D is required. Playback defaults to paused if reduced motion is requested; range, play, pause and replay have ordinary keyboard controls.

## Qualification

`node tests/model.cjs` tests 101 sampled states, finite nonnegative height, bounds, material conservation, deterministic repeatability and endpoint connectedness at a specified threshold. These are numerical model checks, not a geophysical simulation. `python tests/browser.py OUTPUT.html EVIDENCE_DIRECTORY` requires Python Playwright and sandbox-enabled system Chromium at `/usr/bin/chromium`, running non-root. It checks offline desktop and touch-mobile mouse/keyboard/timeline/play/pause/replay. `python tests/playback.py OUTPUT.html EVIDENCE_DIRECTORY` is a longer real-time gate, intended for a runner allowing at least 100 seconds; the Artist's current runner terminated it after 28 seconds, so full playback is not qualified. Direct file navigation was blocked by the runner's administrator policy; ordinary offline tests used in-memory HTML. No human, Safari, assistive-technology or deployed serving qualification.
