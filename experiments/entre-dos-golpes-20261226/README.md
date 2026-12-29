# Entre dos golpes

Original 98-second stereo electroacoustic composition. Three scored voices (metal, wood, friction) are rendered with synthesized resonances and noise; no recordings or external assets. The listening edition is self-contained, with no network, autoplay, or tracking.

Build: `python -B build.py OUTPUT.html` from this directory (standard library, exact approved MP3). To regenerate the lossless master: `python -B render.py OUTPUT.wav` (Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0). To compress: `ffmpeg -i OUTPUT.wav -codec:a libmp3lame -b:a 192k OUTPUT.mp3` (FFmpeg 7.1.5; encoding may differ with version). The included MP3 is authoritative for the browser build. The score gives time in seconds, frequency in Hz, relative amplitude and stereo position; friction entries also give gesture duration and starting/ending filter frequencies.
