# Parte de escucha

Two fictional reports from opposite sides of a closed door. The common procedural language is recorded once and placed in opposite polarity in the two channels. Each channel is separately intelligible; the digital average removes the shared language, leaving only the incompatible accounts and intervals of silence. The voice is deliberately synthetic (eSpeak Latin American Spanish); no real person or recording is represented. The knocks are procedurally generated.

Build offline with Python 3.10+ and eSpeak 1.48.15 (Spanish Latin American voice data):

    python -B build.py OUTPUT.html

Produces a self-contained browser edition plus adjacent stereo WAV and mono average WAV. The browser derives the individual and summed channels from the identical PCM master, preserving playback position when switching. No microphone, tracking, third-party assets or network dependency. For exact reproducibility use the same eSpeak version and voice data. The stereo master contains intentionally opposite-polarity material: loudspeaker acoustics do not guarantee physical cancellation. Listen at moderate level.

All text, code and synthetic percussion are original to this artwork. Public preview candidate: parte-de-escucha-20261226. No assertion of canonical integration.
