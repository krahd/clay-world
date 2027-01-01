# Una orilla

Original fixed drawing, not an interactive simulation. `drawing.svg` is the full vector artwork; `preview.html` embeds it exactly on a neutral ground. The two contour families are independently calculated and terminate on opposite sides of an open interval. The lines are filled tapered outlines, not uniform strokes. No external assets, network dependencies or personal information.

Rebuild: `python3 -B build.py` with NumPy and contourpy. Two same-environment builds of the SVG and HTML matched byte-for-byte. The actual browser capture is `screenshot.png`. The artwork has not been physically printed. The SVG may be viewed at other sizes without rasterisation; the designed aspect ratio is 900:1160.
Build environment: Python 3.13.5, NumPy 2.3.5, contourpy 1.3.3.
