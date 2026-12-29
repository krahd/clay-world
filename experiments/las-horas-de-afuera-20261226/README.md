# Las horas de afuera

Original 40-bar musical composition for two synthetic resonators, not an illustration of El acompañamiento. The explicit score specifies both voices, dynamics and attack offsets; the renderer supplies restrained timing variation and a simulated small room. No samples, third-party composition, private data, or network.

Build from this directory: `python -B build.py OUTPUT.html`. Requires Python 3.10+, NumPy, SciPy and ffmpeg with libmp3lame. Writes self-contained HTML and lossless stereo PCM WAV alongside it. No browser or server dependencies. Browser edition uses native audio controls. All pitches are MIDI note numbers, durations are determined by resonator decay, offsets are in quarter-note beats. No autoplay. The WAV is the master; MP3 is the listening edition.
