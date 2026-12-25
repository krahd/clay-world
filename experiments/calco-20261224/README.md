# Calco

Original interactive drawing, December 2026. An imagined handwritten note remains as pressure marks on a sheet of paper after the written sheet has been removed. Move the light by moving a mouse over the page, tapping the sheet on touchscreens, or using the two sliders. A separate transcription is available.

No scan, external imagery, font asset, actual personal note, network access or stored viewer input. The surface normals and unmarked albedo are generated from original stroke geometry; the browser shades the surface from the chosen light direction. This is an approximation of paper relief, not a physical optical model.

Build with Python 3.13.5, NumPy 2.3.5 and Pillow 12.3.0:

```
python build.py OUTPUT.html
python test_model.py OUTPUT.html
python test_browser.py OUTPUT.html EVIDENCE_DIR
```

The third command optionally requires Python Playwright and Chromium at `/usr/bin/chromium`. The output is self-contained and can be served as an independent gallery entry. No sibling source or asset dependency.
