# Clay World — A World Without Instructions

An interactive artwork and artificial-life playground by Tomas Laurenzo. A work in progress, with no required goals or scoring.

**Studio:** https://krahd.github.io/clay-world/ · **Artist’s selection:** https://krahd.github.io/clay-world/current/

## Build and test

- `python3 build.py` builds a self-contained HTML distribution at `dist/clay-world.html`, using pinned native Three.js r170 and embedded assets.
- `node tests/simulation.cjs` runs deterministic simulation scenarios.
- `python3 build.py --archive pavilion --output /tmp/clay-pavilion.html` reconstructs the historical Pavilion; `island` and `workshop` are also supported.

The original drawing, exact historical reconstructable sources, mesh data, generated material study and tests are preserved. The current source is separated into template, simulation and scene. See [asset provenance](assets/README.md).

## Development

The former twenty-phase roadmap is historical, not a constraint. The aim is imaginative, engaging play, with freedom to rethink the world and discard unsuccessful ideas. See [studio direction](STUDIO.md). Technical qualification is not artistic acceptance.

The public repository contains Clay World source, project assets and tests. Public visibility does not itself grant an open-source licence to the artwork or original assets. The vendored Three.js licence is retained.

GitHub Actions builds and publishes directly from main. The full diagnostic suite is available on manual workflow dispatch with `diagnostics=true`; it does not gate publication.

## Studio archive

The root URL is the visual studio archive. The same archive remains at https://krahd.github.io/clay-world/gallery/ and the Artist controls [the selection](studio/INBOX.md#artists-selection). With one selection, `/current/` opens the work. With several, it shows the selected group. With none, it returns to the archive. [A world without instructions](https://krahd.github.io/clay-world/gallery/a-world-without-instructions/) has its own archive address in every case. Individual experimental URLs are unchanged; previews are not artistic selections or production releases. Each registered entry has a permanent slug, source link, date, explicit qualification limits and content hash. `experiments/gallery.json` is the allowlist. Each preview lives at `experiments/<slug>/` with its original source, `tools/build.py <output.html>`, and `.mjs` tests. The gallery builder reconstructs the canonical Three.js vendor in a temporary directory. Register only audited project material and a reproducible build; use a new slug for materially different versions. Keep failed or non-browseable work in Git with accurate provenance rather than mislabelling it as playable.

### Restoring asset-heavy historical experiments

Some recovered artworks preserve exact binary assets in deduplicated, immutable ZIP packs under `experiments/asset-packs/`. The original text source is directly browseable, and each experiment's `asset-pack.json` records original paths and cryptographic hashes. `python3 tools/restore_assets.py experiments/<slug> /tmp/<slug>` creates a fresh source copy and restores the exact assets; the gallery builder does this automatically before tests and builds. See [recovery provenance](experiments/RECOVERY-20261223.md). This packaging does not alter the artworks or their build hashes.

### Preview failure isolation

The original artwork and reviewed experimental archive are staged directly. No full test suite or experiment model tests are required for publication. Every archive entry retains its source link and actual publication status. Exact standalone HTML can be registered with `preview_path: preview.html` (or `index.html`), which avoids rebuilding. Exact verified previews are cached. If a rebuild differs from its reference hash, it is published as a labelled reconstruction at a distinct content-addressed URL, never as the immutable original. Missing or invalid HTML affects only its own entry. See `gallery/manifest.json` for the actual served hash and status.

### December 25 archive reconciliation

The 63 additional reviewed versions preserve 407 exact source blobs. See `experiments/RECOVERY-20261225.json` for archive and build provenance. The registry explicitly describes root-level build scripts and auxiliary output arguments where required. The staging job builds or reuses reviewed HTML, records actual integrity and does not run model tests. Unbuildable works remain visible as source entries. Native-browser and human-reception claims are not implied.

The archive uses real browser captures of the initial view, stored in a content-addressed cache and copied to Pages. Captures are optional and bounded; if a screenshot is unavailable the work remains directly accessible. Full tests remain optional. No generated illustrations substitute for artworks.

### Gallery screenshots

The initial set of 1000 × 625 JPEGs in `tools/screenshots/` was captured
from local browser builds using Chromium. Some captures show the work
after playback, a gesture, or a keyboard interaction. For Workshop, Island and Pavilion the browser loaded the requested Three.js 0.160.1 modules from a local copy of that npm release. Names are SHA-256
hashes of the actual HTML, including for reconstructed editions. A changed
build never inherits an earlier build's image.

Staging restores matching screenshots first. The Pages job captures missing
editions in isolated browser contexts and caches them across runs. To repeat
locally after staging, run `python tools/studio_gallery.py site` with
Playwright and Chromium installed. Set `CHROMIUM_PATH` to use a system
Chromium. Retain reviewed captures from `.thumbnail-cache/` in
`tools/screenshots/` for permanent reuse. The separate live check verifies
the links and image responses after publication.
