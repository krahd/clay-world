# The light was there

Two synthetic exposures of one modelled event. A bar of light crosses a suspended, moving cloth. The two images record successive columns in opposing directions over the same interval. Neither is an instantaneous view. Original algorithmic imagery, not photographs or a physical cloth simulation.

Python 3.13.5, numpy 2.3.5 and Pillow 12.3.0. From this directory:

```
python -m pip install -r requirements.txt
python build.py /absolute/path/index.html
python test_model.py
```

Optional `python render.py OUTPUT_DIRECTORY` exports the two plates and a midpoint reference (not part of the diptych). Browser qualification: install Playwright and use `python test_browser.py OUTPUT.html EVIDENCE_DIRECTORY` with Chromium at `/usr/bin/chromium`.

Self-contained HTML; no external images, fonts, network calls or sibling dependencies. Preview SHA256 988ede117c9f7235ac4219c5f381c2a7bf7b5051d852a79dd87c8799c2ab54e1 in the recorded environment; JPEG bytes may differ with other library builds.
