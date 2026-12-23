# Landscape in orbit

Independent Laboratory study of Landscape in transit. The same procedural ink-density field and paper are traversed by one outward superelliptic spiral instead of a row-wise path. A passing interval shows at most 36% of the path over 94 seconds; the start and end are blank. Begin, pause, resume and restart are available. No automatic repeat.

Build: `python tools/build.py /tmp/landscape-in-orbit.html` (standard library only). Expected HTML SHA256: `e8784166bd9ce64369ff6334876d6f5329b3068f72dc64b3e22abc32a29a3378`. The supplied images are the exact inherited Artist procedural assets. Optional regeneration: `python tools/render.py` with pinned render requirements; no guarantee of identical encoder output on other platforms. No runtime network dependencies or personal data.

Tests: `node tests/model.cjs`; `python tests/browser.py /tmp/landscape-in-orbit.html /tmp/orbit-evidence` (non-root sandboxed Chromium, Playwright). Actual desktop and portrait touch emulation passed sampled states, short ordinary-time playback, controls, 239 exact joins and blank endpoints. Full uninterrupted ordinary-time playback of this variant remains unqualified; the inherited test is available at `tests/full-playback.py`.

Proposed archival slug if Development elects to publish: `landscape-in-orbit-20261222`. Source path `experiments/landscape-in-orbit-20261222/`. Build adapter `python tools/build.py <output>`. This is a rejected comparative study, not a principal artwork recommendation. Retain the original; no requirement for publication to continue artistic work.
