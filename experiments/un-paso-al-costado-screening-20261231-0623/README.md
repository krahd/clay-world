# Un paso al costado — screening copies (Laboratory)

These silent video exports enable uninterrupted viewing of the two Artist-authored editions without the computational cost of live canvas rendering. No composition, score, texture or source has been altered. They are screening derivatives, not new gallery editions; the authoritative work remains each original standalone HTML. View each individually at its original duration, then compare. The first delayed response and the final folding gesture in Pliegue deserve attention as parts of the whole encounter rather than as isolated stills.

Rendering: Chromium 144.0.7559.96 draws each unchanged source's own `draw(t)` into its original 1440x900 canvas at 24 samples per second. The export scales the canvas to 960x600, encodes JPEG quality 0.96 intermediates and H.264 CRF 18. Each video is 49.5 s, 1188 frames, 24 fps, no audio. Both full streams decoded with ffmpeg 7.1.5 without reported errors; four pairs of decoded frames were visually inspected. Compression, scaling and fixed sampling change display fidelity; these are not pixel-identical or evidence of uninterrupted live browser playback. Human screening is still outstanding.

## Exact input references

- `experiments/un-paso-al-costado-20261231-0500/preview.html`, SHA256 `83d008b0f0fb7b972c078fb53d7d01c528069699cc9be636e2210d516831f74a`.
- `experiments/un-paso-al-costado-pliegue-20261231-0605/preview.html`, SHA256 `e4200b4c2c571073623b49ccf8348fa3a57d7b50a4b7d4f4a4feab084489a826`.

Reproduce with `python render.py /path/to/preview.html original.mp4 24` or the equivalent Pliegue input/output. Requires Python Playwright, `/usr/bin/chromium`, and ffmpeg. Verify duration and frame count with ffprobe; decode with `ffmpeg -v error -i original.mp4 -f null -`. The script never modifies the input. No edition.json or preview.html in this supplemental directory; don't add a gallery edition or change selection on its account.
