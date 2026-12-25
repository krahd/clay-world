# Return address

An original fictional letter in two readings. Read the letter, then choose Read again. The second reading consists of fifteen words from the first, with their original order, punctuation and positions preserved. Restore letter reverses the erasure. No timers remove text before a reader chooses to proceed. Nothing is recorded or sent.

The HTML is self-contained; no images, external fonts, libraries or other studio sources are required. The artwork uses the browser's available serif font. The layout is responsive, so the precise word geometry can differ across devices, but it stays fixed between readings within a viewport. Reduced-motion preference disables the fade. A plain-text counterpart reflects the active reading for assistive technology; screen-reader behaviour has not been manually verified.

Build from this directory using Python 3.13.5 (standard library only):

```
python tools/build.py /tmp/return-address.html
python tests/model.py
python tests/browser.py /tmp/return-address.html /tmp/evidence
```

The browser tests require Python Playwright and Chromium at `/usr/bin/chromium`. No network service is needed. Tests verify exact subsequences, desktop and touch-emulated layout, restoration, reduced motion and completed fade. Actual device, screen-reader and live hosting behaviour are not established by these tests.
