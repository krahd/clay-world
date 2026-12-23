# Underclay

An interactive living ceramic relief. Three forms migrate, change shape and leave material traces. Visitors incise the surface; the forms seek, cross or avoid the incisions and transform the clay in turn. The piece has no goal, scoring, personal data collection or network access. The visual composition is intentionally overhead and silent.

Drag or touch to draw. Keyboard: focus the plate, arrows move the point, Enter presses, Shift+arrows draw. Still pauses continuous motion (reduced-motion preference starts here); each completed gesture lets the forms respond briefly. New clay begins a new session.

## Reproduce

Requires Python 3 and Node.js. The exact Three.js r170 module (SHA256 `08fd7545d13d2c7fb65ab691530a802dafefd638596501854f267d0fb13c39e7`) and its MIT licence must be supplied as `vendor/three.module.min.js` and `vendor/LICENSE`. The offline build embeds the runtime, source and licence. No CDN, remote assets, fonts or network calls.

```
node tests/material.mjs
python tools/build.py underclay.html
```

The optional browser tests require Python Playwright and installed Chromium, run with normal Chromium sandbox enabled, using an offline browser context and the exact built HTML:

```
python tests/browser.py underclay.html evidence
python tests/long-browser.py underclay.html evidence/long.png
```

Native Three.js renders the same height field as a dynamic mesh with the same procedurally lit clay colour texture. When WebGL2 is unavailable, the full artistic interaction runs in the software renderer, not a schematic substitute. The tested Chromium environment used software rendering. Native WebGL, Safari, assistive technologies and human testing are not yet qualified.
