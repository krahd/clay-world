# Punto fijo

Fiction in Spanish, 25 December 2026. An original reading work, without external assets, audio, interaction requirements or personal records. The place, people, events and measurements are invented. The story is fixed; the browser edition uses ordinary reflowable HTML with print styling.

From this directory, run `python -B build.py OUTPUT.html` (Python 3 standard library). Open the resulting standalone page in a browser. `python -B test_model.py OUTPUT.html` checks exact title, language and paragraph text against the source. Optional `python -B test_browser.py OUTPUT.html EVIDENCE_DIR` uses Playwright with system Chromium. No network or sibling dependency. Build files only; the public gallery should link to the resulting standalone HTML. The reading edition is the artwork, not the private draft, evidence or brief.
