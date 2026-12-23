# The table is already downstairs

An original fictional conversation in four parts. The two speakers occupy separate positions in the page, with spaces between utterances and a final silence. No timing, interaction, network, external assets, or runtime dependencies. The work is not a transcript of an actual recording. The narrative takes one strand of the earlier *The photographs are in order* as material but uses no prior code or assets.

Build from this directory with `python tools/build.py OUT.html`. `node tests/model.cjs` checks the score. `python tests/browser.py OUT.html EVIDENCE` tests the exact HTML offline with Playwright and Chromium. The browser test uses set_content, not live serving. The container used no-sandbox against reviewed local source only; do not run an unsandboxed browser on untrusted content. No external font is used; system serif and sans-serif appearance will vary. All public source is contained in this directory.
