# A gap in common

Two separate clay-like fragments generate a shared spectrum. Drag the right fragment horizontally or vertically (or focus the surface and use arrow keys); the gap between their facing edges changes the splitting of three pairs of sinusoidal partials. Begin sound is explicit; Silence and Return are available. No microphone, network, persistence, external assets or analytics.

The geometric proximity is an authored coupling parameter, not a physical acoustic simulation. The two oscillator frequencies in each pair follow a two-by-two symmetric matrix's eigenvalue splitting, with arbitrary baseline detuning and coupling strengths. No physical calibration; no human listening claims. The surface is a procedural Canvas2D illustration; it does not visualise the sound.

Build: `python tools/build.py /tmp/gap.html`. Model checks: `node tests/model.cjs`. Offline browser checks: `python tests/browser.py /tmp/gap.html /tmp/gap-evidence` (Python Playwright, sandbox-enabled Chromium, non-root). No runtime dependencies. No external assets.
