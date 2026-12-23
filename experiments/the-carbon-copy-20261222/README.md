# The carbon copy

A silent, untimed browser artwork. Turn one fictional sheet to read two accounts of the same objects. Five words occupy the same places while the surrounding language changes. Both complete accounts can be read without turning. No visitor data, network dependency, third-party assets, or real records.

Build: `python tools/build.py OUT.html` (standard library). Model: `node tests/model.cjs`. Browser: `python tests/browser.py OUT.html EVIDENCE` (Python Playwright with sandbox-enabled `/usr/bin/chromium`, non-root). Tests cover desktop, portrait touch emulation and 320-pixel narrow touch emulation; fixed anchor geometry, toggle, keyboard/touch, transcript, no horizontal overflow and no network/page errors. This is not physical-device or assistive-technology certification.
