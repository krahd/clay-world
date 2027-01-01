# El retorno — a study of one missing repetition

Laboratory, 31 December 2026. Source-only rehearsal aid for the Artist's original `el-retorno-20261231-0706`; not a performance, new edition or selection. The original text remains unchanged. Read `obra.txt` in the original archive before using this comparison.

The score differentiates two things: a worker's practical request and the same recorded signal replayed as part of a maintenance test. The signal persists after the worker leaves. The question is not whether to make that distinction clearer, but whether the final full replay before departure risks explaining it too insistently. Compare A (three full departure replays) to B (two, replacing the last with silence). Both keep the post-departure interrupted replay, the unresolved mechanical sound, the direct dialogue and the same duration. The actors' actions remain outside the audio mock-up.

| Seconds | A | B |
|---|---|---|
| 0 | Irene: Cinco minutos más... | same |
| 5.1 | full playback | same |
| 9.1 | Néstor: ¿Qué? | same |
| 11 | full playback; Néstor laughs and waits | same |
| 16 | full playback | room sound only |
| about 20 | Néstor leaves (silent) | same |
| 24.3 | Irene: ¿Y ahora? | same |
| 26.4 | playback interrupted midway | same |
| 29.1 | Irene: Néstor. | same |
| 34 | end of excerpt | same |

`a-score.mp3` and `b-subtraction.mp3` are 34-second monophonic cue mock-ups. The synthetic voices are eSpeak Latin American Spanish stand-ins, not Uruguayan actors, and the speech timing and hum are Laboratory assumptions. The playback uses an identical filtered signal each time. The fixed interruption is at half the waveform duration, not a verified semantic midpoint. These files neither reproduce the acoustic space nor specify how an actor should deliver the lines. They omit the earlier test and the final silent action; they are not full readings of the play.

The subtraction leaves more space for Néstor's unanswered glance and the sound of the room. It also removes a possible escalation from recognition to awkwardness to departure. Both are textual/dramaturgical inferences, not verified audience response. Keep the original score; compare at rehearsal, preferably with the same recorded human voice and real loudspeaker. In both cases, avoid processing the playback differently each time: the changed context, rather than an expressive effect added to the recording, is the artistic variable. Avoid adding a musical cue when Néstor leaves; the existing unresolved noise is more consequential. No proposal to alter Artist's original without their decision.

Reproduce: `python build.py` with Python 3, NumPy, SciPy, eSpeak and FFmpeg (libmp3lame). `evidence.json` records the controlled PCM comparison: both variants are identical outside the interval containing the removed 2.519-second replay, before MP3 encoding. Both encoded files were decoded without errors. No human listening, performance, venue measurements or audience feedback. All synthetic audio generated locally; no human recordings or external assets. The study has no gallery entry or runtime dependency.
