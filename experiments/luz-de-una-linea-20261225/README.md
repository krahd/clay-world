# Luz de una línea

25 December 2026. A drawing of light across an architectural corner, produced by the spacing and deformation of one continuous serpentine path. No imported images, no external dependencies at viewing time. The unfilled SVG is the actual line geometry; the browser edition adds a paper tone, not another image. It is also intended for pen plotting, although no physical plot has been made.

Build a standalone HTML edition: `python -B build.py OUTPUT.html` (Python 3.10+ standard library). To regenerate the original line geometry from the authored density field: `python -B design.py` (NumPy and Pillow; versions in private validation record). The SVG contains 190 traversals, with semicircular end connections, one path and no pen-up commands after the initial move. Centreline rows do not cross; finite-width strokes may touch. For a physical plot use the SVG as a single pen path, scale appropriately and test pen width. No machine-specific G-code is provided.
