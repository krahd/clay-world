# Lo que ocupa un lugar

A two-minute silent moving shadow. One fixed mathematical volume is defined by the Cartesian products of the horizontal cross-sections of two original silhouettes. Parallel projection turns through 180 degrees: person, empty chair, reversed person. No physical object is claimed. No external assets or runtime requests. The animation stops at the end; pause, seek and replay are available. Reduced-motion preference starts paused.

Build (Python 3.13.5; install pinned requirements; Cairo system library required):

```
python build.py OUTPUT.html
python test_model.py OUTPUT.html
```

Optional offline browser qualification with Playwright and Chromium at `/usr/bin/chromium`:

```
python test_browser.py OUTPUT.html EVIDENCE_DIR
```

The HTML is self-contained. No sibling dependencies or registry modifications. Model/browser validation is not a claim of physical shadow fidelity or viewer reception.
