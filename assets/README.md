# Clay World visual sources

The **original six-character drawing** by Tomas Laurenzo is the canonical authority for character identity, silhouettes, unusual marks and proportions. Generated clay-looking images are material studies, **not** alternate character designs. In particular, do not replace the drawn faceless flower with a stock smiling daisy or simplify the asymmetric animals into stock toys.

## Original drawing

- Original conversation filename: `Untitled_Artwork(1).png`.
- Image dimensions: 2732 × 2048, PNG RGBA, 839,780 bytes.
- SHA-256: `a9d15c156fdc474275d99327c68e602018add369e9a6f8b9fe73e0442af3edaa`.
- Stored losslessly across `original-six-characters.png.b64.part-01` through `part-03` because GitHub's text Contents API has a per-file input limit. Concatenate the ASCII parts in order, base64-decode them, and verify the SHA-256 before use. `node tests/reference-source.cjs` performs that check.

## Materials study

- `material-atlas.webp.b64` is a compressed 2 × 2 derivative of the user-generated texture-study image, cropped into clay, crackle glaze, terracotta and moss. It is not the original high-resolution 1254 × 1254 PNG.
- Derivative WebP size: 158,746 bytes; SHA-256 `0cbb854a7e71c7ada047f7d51c666e1444103bf69b5276c5b4242b4b3f309617`.
- Modest seam blending was applied to each 384 × 384 tile, then the four tiles were repacked to 768 × 768. These materials are aesthetic references; roughness and bump maps derived from luminance are uncalibrated.
- The original full-resolution source is preserved losslessly in `material-study-original.png.b64.part-01` through `part-12` (12 ASCII base64 chunks of 400,000 characters except the final chunk). Its exact PNG is 1254 × 1254, 3,562,684 bytes, SHA-256 `6018967d30a636759503b0b15ac623f4e15ffe51184edd304750c94d762b04c3`. Concatenate the parts in numerical order, base64-decode, and verify with `node tests/material-source.cjs` before use. It is a generated material reference, never authority for character proportions or identity.

## Lossless extraction

Run `python3 assets/recover_source.py drawing --verify-only` or `python3 assets/recover_source.py materials --verify-only` from the Clay World project root to check both primary image archives without creating files. To recover a real editable PNG, use `--output` with an explicitly named new path, for example `python3 assets/recover_source.py drawing --output original-drawing.png`; existing files are never overwritten. This is a source-recovery operation, not a recreation or upscaling.

The renderer embeds these records into its standalone offline HTML. No third-party texture CDN or API is needed.
