# Three impressions

A digital triptych, 24 December 2026. Three successive impressions of the same scribed field, with local variation in contact and the depletion of simulated pigment. All marks are computed; no physical printing process or external source image is represented as having taken place.

Build with Python 3.13.5 and the versions in `requirements.txt`:

```
python build.py index.html three-impressions.png
python test_model.py index.html three-impressions.png
```

`index.html` is self-contained; the PNG is the fixed horizontal composition (2580 × 1240). At narrow viewport widths the browser edition displays the three impressions vertically to preserve legibility. Optional offline browser qualification: `python test_browser.py index.html evidence` with Playwright and Chromium installed. No runtime dependency, network request or interaction required.
