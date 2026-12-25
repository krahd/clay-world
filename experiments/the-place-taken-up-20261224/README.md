# The place taken up

Original stereo composition, 48 seconds. A single phrase is played four times identically in an imaginary room. The only audible signal is the difference between the reflected sound with and without a moving occluder. The fourth phrase is inaudible. The model is artistic, not calibrated room acoustics. No microphone, external source, network, or private material is used.

Dependencies: Python 3.13 and NumPy 2.3.5 (reference render). Build `python tools/build.py OUTPUT.html` (self-contained). Render WAV `python tools/sound.py OUTPUT.wav`. Model test `python tests/model.py`. Browser test `python tests/browser.py OUTPUT.html EVIDENCE_DIR` (Playwright, system Chromium). Exact bytes may vary across numerical-library versions; the manifest preserves the reference build. No sibling source dependencies.
