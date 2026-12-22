# Clay World — A World Without Instructions

An interactive artwork and artificial-life playground by Tomas Laurenzo. A work in progress, with no required goals or scoring.

**Play:** https://krahd.github.io/clay-world/ (available after successful Pages deployment).

## Build and test

- `python3 build.py` builds a self-contained HTML distribution at `dist/clay-world.html`, using pinned native Three.js r170 and embedded assets.
- `node tests/simulation.cjs` runs deterministic simulation scenarios.
- `python3 build.py --archive pavilion --output /tmp/clay-pavilion.html` reconstructs the historical Pavilion; `island` and `workshop` are also supported.

The original drawing, exact historical reconstructable sources, mesh data, generated material study and tests are preserved. The current source is separated into template, simulation and scene. See [asset provenance](assets/README.md).

## Development

The former twenty-phase roadmap is historical, not a constraint. The aim is imaginative, engaging play, with freedom to rethink the world and discard unsuccessful ideas. See [studio direction](STUDIO.md). Technical qualification is not artistic acceptance.

The public repository contains Clay World source, project assets and tests. Public visibility does not itself grant an open-source licence to the artwork or original assets. The vendored Three.js licence is retained.

GitHub Actions qualifies each build; on main, a successful run publishes only the generated game and build provenance to Pages.
