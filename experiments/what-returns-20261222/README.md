# What returns

An independent sound work. Play a short phrase using D, F, A, C (buttons or keys 1-4), then wait. The other opening returns it after a gap, in temporal retrograde and pitch inversion, in another register and timbre. The image does not react to the notes. No score, rewards, telemetry, external assets, recording of microphone audio, persistence or network. Clear phrase stops all scheduled sound. Leaving the page cancels the phrase.

Build: `python tools/build.py index.html` (Python stdlib, no other build dependencies). The built HTML is self-contained. Model: `node tests/model.cjs`. Deterministic synthesis sample: `node tools/example.cjs example.wav`. Browser: `python tests/browser.py index.html evidence` (Python Playwright 1.57.0, Chromium 144, non-root with sandbox; browser test sets content offline rather than file or server navigation). Standalone SHA256 `4cf863b71fbc1a8dd77edbdcee6e87e43303700d50d6014d4b756798ba128219`.

The score is contingent on local input, not stored, and each phrase is finite. The two sounds are authored modal synthesis, not a physical acoustic model. Proposed independent gallery entry only; no main artwork replacement or claim of publication.
