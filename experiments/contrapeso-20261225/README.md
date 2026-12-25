# Contrapeso

Original 156-second stereo composition. The score reallocates a four-note motif between two synthesized resonator banks, expands it into a denser middle passage, then returns to a reduced phrase. Spatial positions exchange during the middle passage. No external samples, network, analytics or viewer data.

## Reproduce

Python 3.13.5, NumPy 2.3.5, FFmpeg 7.1.5 (libmp3lame), optional Playwright with Chromium 144.0.7559.96. From this directory:

```
python build.py OUTPUT.html OUTPUT.mp3
python test_model.py OUTPUT.html OUTPUT.mp3
python test_browser.py OUTPUT.html EVIDENCE_DIR
```

The HTML is a standalone offline player, with the complete MP3 embedded. Publish HTML as the independent preview `index.html`. The encoder version and architecture can affect exact bytes; use the recorded environment for hash reproduction. Browser clock/decoding tests do not establish listening quality. No sibling dependencies.
