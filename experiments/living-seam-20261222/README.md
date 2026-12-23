# Living Seam

A ceramic relief inhabited by a single travelling fold. Draw an incision and the fold seeks and slowly smooths it. The fold leaves a paired groove and ridge behind; its wake gradually settles. Silent, no remote requests or storage, no objectives. Touch or drag; keyboard arrows and Enter or Shift+arrows; Still/Let move and New clay.

Build: supply exact Three.js runtime and MIT licence under `vendor/` (the canonical gallery staging tool supplies these from its vetted runtime). `python tools/build.py /absolute/path/living-seam.html`. `node tests/material.mjs` checks a matched model incision and idle path, deterministic replay, bounded and finite geometry. With installed Playwright and Chromium, use `python tests/browser.py /absolute/path/living-seam.html /writable/evidence` under an ordinary sandbox-enabled user. `tests/long-browser.py` uses an injected test-only fixed-step function to capture five minutes of simulation in actual browser rendering; this is not five minutes of real-time viewing or human playtesting.

Original procedural artwork developed from the Underclay source. All intended interaction is available in shaded Canvas2D mode when native Three.js cannot initialise. Native WebGL, Safari and assistive-technology behaviour are not qualified. The heightfield simulation is an artistic material model, not a validated conservation law.
