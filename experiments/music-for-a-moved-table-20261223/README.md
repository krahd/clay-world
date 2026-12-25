# Music for a moved table

Original fixed stereo composition, 74.12 seconds. Not recorded table sounds: the model is an idealised resonant body. Two upper voices and a lower supporting register share a common timbral material. The score is hand-composed, not procedurally generated from data. The artwork contains no visualiser or compulsory interaction.

## Rebuild

Python 3.13, NumPy 2.3.5 (tested). No internet access required when NumPy is installed. `python3 tools/build.py OUTPUT.html` builds an independent HTML with embedded 32kHz 16-bit stereo PCM. `python3 tools/synth.py OUTPUT.wav` produces the exact soundtrack. `python3 tests/model.py` checks score bounds, deterministic synthesis, duration, dynamics and stereo signal. `python3 tests/browser.py OUTPUT.html EVIDENCE_DIR` checks offline Chromium decoding and sampled playback. Tested on Chromium at `/usr/bin/chromium` with Playwright. Use explicit Python qualification, not the default `.mjs` gate. Byte identity across other NumPy/platform builds is not assumed.

All score, signal and interface source here is original to this experiment; no external assets, recorded voices, telemetry or private material. No build dependency on previous experiments. Proposed archival preview, not a replacement for the root work.
