# De un solo lado

Silent computational film, 56 seconds. One cloth with an indigo band, suspended from two points, gradually changes shape before one support is released. The empty cord remains visible.

Build the standalone browser edition from the exact approved master: `python -B build.py OUTPUT.html` (standard library). To regenerate the master separately: `OPENBLAS_NUM_THREADS=1 python -B render.py OUTPUT_DIR` with Python 3.13.5, NumPy 2.3.5, OpenCV 4.13.0, Numba 0.65.1 and FFmpeg 7.1.5 with libx264. No external assets. The position-based cloth model lacks self-collision and is not a material engineering simulation. The master is 640×640, 8 fps, H.264, silent. This low frame rate is an execution compromise, most noticeable during release.
