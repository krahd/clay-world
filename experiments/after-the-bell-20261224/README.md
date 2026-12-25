# After the bell

Original fixed stereo composition for two fictive resonant bodies, 3:06. No samples, external recordings, network services or runtime dependencies in the browser edition.

Build from this directory: `python build.py OUTPUT_DIRECTORY`. Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0, FFmpeg 7.1.5 with libmp3lame. Produces 44.1 kHz stereo 16-bit PCM WAV, 192 kbps MP3, and self-contained HTML. A full render/encode may take over 45 seconds; use an adequately bounded execution time. `python test_model.py OUTPUT_DIRECTORY`; optional browser verification `python test_browser.py OUTPUT_DIRECTORY/after-the-bell.html EVIDENCE_DIRECTORY` with Playwright and `/usr/bin/chromium`. Serve the HTML as the independent gallery preview. The MP3 is embedded. No change to the current artwork is required.
