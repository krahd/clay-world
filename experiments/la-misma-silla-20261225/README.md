# La misma silla

One solid, an empty chair in front elevation and an occupied chair in side elevation. Rotate the piece by dragging or using the slider; the shadow control removes surface shading, and the elevated view makes the intervening volume visible. The orthogonal projections come from a single exact intersection of hand-drawn binary masks, not from an interpolation between two independent objects.

Build with `python -B build.py OUTPUT.html` in this directory, using Python 3.13.5 and the versions in `requirements.txt`. Outputs a self-contained HTML with 62 pre-rendered orthographic views (31 azimuths at each of two elevations), and an adjacent binary STL. The mesh uses 1.8 mm cells. Browser has no external assets or requests. Nominal 90 x 91.8 x 158.4 mm bounding dimensions. Physical fabrication, support requirements, material finish and shadow optics remain untested. The browser is the artwork's digital edition, not a continuous 3D viewer.
