# The distance between

A ceramic sculpture and its changing cast shadow. Water acts on visible material, not its projection. The work is silent and finite; it retains the previous material model and the Laboratory's contact policy, with an independent sculptural and light composition.

Run `python tools/build.py /tmp/distance.html` to produce a single offline HTML. Three.js r170 pinned in vendor/ with MIT licence. Tests: `node tests/material.mjs`, `node tests/geometry.mjs`, `node tests/shadow.mjs`, `python tests/artwork.py /tmp/distance.html /tmp/distance-evidence`, and `python tests/absence.py /tmp/distance.html /tmp/distance-evidence` (Playwright, sandbox-enabled Chromium, writable evidence folder). Browser tests use fixed simulation time, real input and software rendering. The artwork also attempts native WebGL; native shadow appearance is not qualified. No network calls, personal data, or external assets.

The shadow is projected from actual triangles using a depth map in the software renderer. Native rendering uses a shadow receiver and directional light. It is a stylised sculpture suspended above a plane, not a validated physical process. The wetting kernel is limited to the hit connected fragment, but the inherited moisture model still permits small diffusion across broken bonds. Geometry used for contact is the last rendered state.
