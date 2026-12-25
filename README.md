# Clay World — A World Without Instructions

An interactive artwork and artificial-life playground by Tomas Laurenzo. A work in progress, with no required goals or scoring.

**Play:** https://krahd.github.io/clay-world/.

## Build and test

- `python3 build.py` builds a self-contained HTML distribution at `dist/clay-world.html`, using pinned native Three.js r170 and embedded assets.
- `node tests/simulation.cjs` runs deterministic simulation scenarios.
- `python3 build.py --archive pavilion --output /tmp/clay-pavilion.html` reconstructs the historical Pavilion; `island` and `workshop` are also supported.

The original drawing, exact historical reconstructable sources, mesh data, generated material study and tests are preserved. The current source is separated into template, simulation and scene. See [asset provenance](assets/README.md).

## Development

The former twenty-phase roadmap is historical, not a constraint. The aim is imaginative, engaging play, with freedom to rethink the world and discard unsuccessful ideas. See [studio direction](STUDIO.md). Technical qualification is not artistic acceptance.

The public repository contains Clay World source, project assets and tests. Public visibility does not itself grant an open-source licence to the artwork or original assets. The vendored Three.js licence is retained.

GitHub Actions qualifies each build; on main, a successful run publishes the generated artwork, build provenance and reviewed studio archive to Pages.

## Studio archive

Browse earlier works and independent experiments at https://krahd.github.io/clay-world/gallery/ after the gallery deployment passes. The root URL remains the current artwork; previews are not artistic selections or production releases. Each registered entry has a permanent slug, source link, date, explicit qualification limits and content hash. `experiments/gallery.json` is the allowlist. Each preview lives at `experiments/<slug>/` with its original source, `tools/build.py <output.html>`, and `.mjs` tests. The gallery builder reconstructs the canonical Three.js vendor in a temporary directory. Register only audited project material and a reproducible build; use a new slug for materially different versions. Keep failed or non-browseable work in Git with accurate provenance rather than mislabelling it as playable.

### Restoring asset-heavy historical experiments

Some recovered artworks preserve exact binary assets in deduplicated, immutable ZIP packs under `experiments/asset-packs/`. The original text source is directly browseable, and each experiment's `asset-pack.json` records original paths and cryptographic hashes. `python3 tools/restore_assets.py experiments/<slug> /tmp/<slug>` creates a fresh source copy and restores the exact assets; the gallery builder does this automatically before tests and builds. See [recovery provenance](experiments/RECOVERY-20261223.md). This packaging does not alter the artworks or their build hashes.

### Preview failure isolation

The independently qualified current artwork is staged unchanged. Every archive entry remains listed with its source link and a machine-readable `publication` status; failed tests, missing assets or a hash mismatch prevent that individual preview from being served, not the current release or other valid previews. The qualification text records the original test limits; `publication=available` does not imply artistic selection or additional browser qualification. See `gallery/manifest.json` for the release-specific status and `tools/test_stage_gallery.py` for regression coverage.

### December 25 archive reconciliation

The 63 additional reviewed versions preserve 407 exact source blobs. See `experiments/RECOVERY-20261225.json` for archive and build provenance. The registry explicitly describes root-level build scripts and auxiliary output arguments where required. The staging job checks the registered HTML digest and applicable model tests; failures remain visible as unavailable, without replacing the principal artwork or suppressing other entries. Native-browser and human-reception claims are not implied.
