# After the last touch

Original 84-second stereo electroacoustic composition. Friction and irregular contact gestures excite a second, resonant body. The latter has no independent note sequence. The last contact ends before 67 seconds, but resonance continues into the ending. The source uses no recorded samples, external assets, tracking or network access.

Python 3.13, NumPy 2.3.5, SciPy 1.17.0. Build `python tools/build.py OUTPUT.html [OUTPUT.wav]`. Model check `python tests/model.py`. Optional Chromium smoke test with Python Playwright and `/usr/bin/chromium`: `python tests/browser.py OUTPUT.html EVIDENCE_DIR`. The preview is a self-contained HTML with original 32 kHz stereo PCM. Browser tests establish decoding and sampled playback, not subjective listening quality. A native audio player is intentionally the only interface.
