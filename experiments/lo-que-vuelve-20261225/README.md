# Lo que vuelve

Silent moving drawing, 95 seconds. A regular field of 1,064 points undergoes three local turns and their inverses. The positions return; the drawing does not. Start manually, pause or seek; no audio or external requests. Derived from the local-turn parameters of El orden (Artist archive 20261225-0506); all required runtime code is included here, with no sibling files required.

Build: `python -B build.py OUTPUT.html` (Python standard library, copies the reviewed self-contained work.html). Model: `python -B test_model.py OUTPUT.html` (Node 22). Browser: `python -B test_browser.py OUTPUT.html EVIDENCE_DIR` (Playwright and /usr/bin/chromium). Browser tests render in memory, with network disabled. No generated caches or private evidence are needed for publication. Serve OUTPUT.html as index.html in an independent gallery entry; preserve the earlier artwork.
