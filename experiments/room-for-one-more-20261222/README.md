# Room for one more

A silent 68-second stop-motion moving image. A single sentence engraved in a ceramic tablet is repeated 144 times. No row is removed; as the finite field fills, the words become vertically compressed. The work ends in stillness. Replay is optional. The image is procedural, not a physical ceramic simulation.

Build from this directory: `python tools/build.py /tmp/room-for-one-more.html` (stdlib, included exact frame assets). The HTML is standalone and requires no external runtime or connection. Browser memory and loading costs depend on the device (about 22 MB encoded HTML). The source is original. No collection or transmission of viewer data. No font files are included.

Tests: `node tests/model.cjs`; `python tests/assets.py` (Pillow); `python tests/browser.py /tmp/room-for-one-more.html /tmp/evidence desktop` (or `portrait`, `full`) using Playwright and Chromium with sandbox enabled as an unprivileged user. The browser test uses offline in-memory navigation. Full mode is intended for a runner permitting more than 68 seconds uninterrupted execution. Direct-file navigation was blocked by this environment's browser policy.

To regenerate frames use `python tools/render.py` with the versions in requirements-render.txt and installed DejaVu Serif (font SHA256 8cb29f7db250ebb2551a6ce2c1e0bfd5a0eb520e9e233370db0493e82e1f36f7; no font distributed). Exact regeneration equality has not been qualified; supplied frame bytes are the authoritative build inputs.
