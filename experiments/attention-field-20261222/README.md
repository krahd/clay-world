# What everyone sees

A silent interactive experiment in collective attention. Hold a location; nearby ceramic figures turn towards it, and neighbouring figures gradually respond to one another. Release to leave the field to its own dynamics. Pause and reset are available. Reduced-motion mode starts still; touching or dragging then advances discrete steps. Keyboard focus, arrows and Space select and direct nearby figures. No marks or markers depict the target.

The figures occupy fixed sites; this is a coupled orientation model, not a physical crowd simulation, social-scientific model or reconstruction of actual people. Procedural Canvas2D, no external dependencies, network, user data or private assets.

Build: `python build.py /tmp/what-everyone-sees.html`. Model: `node tests/model.cjs`. Browser: `python tests/browser.py /tmp/what-everyone-sees.html /tmp/attention-evidence` (Python Playwright and `/usr/bin/chromium`, sandbox enabled, non-root). The test exercises actual offline desktop and portrait touch, keyboard, reduced motion, pause/resume and exact reset. Not human evaluation, Safari, screen-reader or native WebGL qualification.
