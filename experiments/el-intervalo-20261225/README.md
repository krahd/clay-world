# El intervalo

One sheet, two people. Every mark connects two simultaneous contacts; withdrawing either contact interrupts the drawing. Motion accumulates fine lines, and the finished sheet may be saved as an SVG. Primary medium: a shared touchscreen laid flat, with two participants. Keyboard alternative: focus the sheet, hold F and move with WASD; the other person holds Enter and moves with the arrow keys. The same sheet is shared, with no private view, score, imposed duration or stored data. No external assets or runtime network dependencies.

Build: `python -B build.py OUTPUT.html` (Python standard library). Open the standalone HTML locally or serve it statically. Optional synthetic browser qualification: `python -B test_browser.py OUTPUT.html EVIDENCE_DIR` (Playwright, system Chromium, Pillow). Native touch and two-person performance require independent testing.
