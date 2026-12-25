# The water has no single present

A computational slit photograph. The slit is stationary, twelve centimetres from the centre of a single localised vertical-velocity impulse in shallow water. The horizontal image coordinate is time (-0.20 to 2.60 seconds at the nominal edges); the vertical coordinate is position. The divergent bands are a record of the passage of radial gravity-capillary waves, not a depiction of a water surface at one instant. No acquired photographs or external assets are used.

## Reproduce

Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0, Pillow 12.3.0. Use single-threaded BLAS for the reference render. Browser verification uses Python Playwright and Chromium (`/usr/bin/chromium`).

```
OPENBLAS_NUM_THREADS=1 python tools/render.py --output /tmp/slit.png
cmp /tmp/slit.png plates/slit.png
OPENBLAS_NUM_THREADS=1 python tests/model.py
python tools/build.py /tmp/preview.html
python tests/browser.py /tmp/preview.html /tmp/evidence
```

`plates/slit.png` is the selected 1800 x 1278 RGB print; the self-contained preview embeds those exact bytes. No sibling dependency. Other acquisition modes are comparison tools, not editions. This is a linear wave approximation with stylised near-normal reflection and seeded grain, not a calibrated optical or hydrodynamic experiment.
