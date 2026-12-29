# Después de las cuatro

Original silent fixed-camera moving image (64 seconds). A room emptied of its contents; changing light crosses the remaining surface marks. No captured photographs or external assets. Geometry, surface materials, illumination and timing authored in `render.py`. Directional illumination projected through a geometric aperture; not a physically calibrated solar study. The render is stylised, not documentary.

Build: `python -B build.py OUTPUT.html` (Python 3, NumPy, SciPy, ffmpeg with libx264 and minterpolate). Generates standalone HTML plus silent MP4. 800×500, 3 computed frames per second interpolated to 12 fps. Use native playback controls. No autoplay, external requests, or tracking. A single viewing from beginning to end is intended, not automatic looping.
