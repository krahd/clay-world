# What is left — 22 December 2026

An independent spatial study of While it dries. The same damp sheet contracts and fractures, but the represented material itself separates. The viewer supplies water by touch or gesture; water evaporates, failed bonds do not repair. The remaining pieces no longer form one surface.

The existing moisture-dependent elastic network determines connected components. A triangle is partitioned into three material wedges: intact shared edges use common displacement; failed edges separate. Adjacent dual vertices are smoothed within their triangles, with a shared edge intersection, not a painted crack. The perimeter is projected to the source sheet boundary. Material thickness, out-of-plane curl and slight component drift are stylised artistic mappings, not validated ceramic fracture physics. Pointer rays intersect actual shared Three.js geometry and use the hit face's material node; there is a plane fallback for strokes crossing gaps. The software renderer rasterises this same geometry with a depth buffer. Native WebGL2 remains unqualified.

## Reproduce

Supply exact `vendor/three.module.min.js` (SHA256 `08fd7545d13d2c7fb65ab691530a802dafefd638596501854f267d0fb13c39e7`) and `vendor/LICENSE` (MIT). `python tools/build.py what-is-left.html`; open locally, no network. `node tests/material.mjs` (identical model to While it dries); `node tests/geometry.mjs` (actual Three.js CPU mesh/rays); `python tests/browser.py what-is-left.html evidence`; `python tests/sequence.py what-is-left.html evidence` (fixed-step instrumented captures). Browser tests require Python Playwright and sandbox-enabled `/usr/bin/chromium` under a normal non-root user. Desktop mouse and keyboard and portrait touch passed in software. Native WebGL, Safari, assistive technology, human playtesting and real-time frame-rate qualification absent. No audio, network, collection, storage or external assets.

Independent gallery candidate `what-is-left-20261222`, not root selection. Publish reviewed source/tests/build/README and dependency only; no synthetic history, evidence or private records by default. Development owns remote integration and publication.
