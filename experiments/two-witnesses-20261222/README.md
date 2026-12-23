# Two witnesses

A ceramic body casts two different portraits on perpendicular walls. Rotate the body and the portraits approach, turn away, or lose their agreement. The two wall projections are evaluated from the same rotating implicit volume, not overlaid portrait images. The two lamps are idealised directional shadow projections with separately shaded walls and sculpture, not a physically complete two-light optical simulation.

Drag horizontally, or focus the artwork and use arrow keys (Shift for larger steps), Home/End, and Space. Rotate/Hold and Return are also available. Reduced-motion preference disables initial autoplay. No external requests, collection or storage. The full 180-view sequence is pre-rendered; there is no free camera or native WebGL requirement.

## Reproduce

`python tools/build.py /tmp/two-witnesses.html` uses only Python standard library and checked-in 1000x660 JPEG frames; it embeds all assets in one HTML file. Renderer regeneration: Python with `requirements-render.txt`, then `NUMBA_NUM_THREADS=6 python tools/render.py` (or pass explicit frame indices 0 through 179). Regeneration may vary across CPU/library platforms; exact HTML reproducibility is from the committed frame bytes. Run `python tests/geometry.py` with renderer dependencies; run `python tests/browser.py /tmp/two-witnesses.html /tmp/witness-evidence` with Playwright and installed Chromium with sandbox available. The browser test loads exact HTML via offline set_content, not a deployed site. No third-party image assets or portrait references; profiles are invented and all artwork is procedurally authored.
