# Video editing patterns (what our engines do)

- Real-footage Shorts: a cut about every 2.4 s, strongest shot first, subject-aware reframing,
  push-in transitions, karaoke captions, count-up fact cards, loop ending (`yt/realmedia.py`, `yt/run.py`).
- Documentaries: soft dissolves, chapter cards, callouts, ambience bed, never a black frame
  (a clip without frames holds the previous shot), 480-600 s (`studio/realdoc.py`).
- Creative styles: drawing synced to narration words, one diagram per beat, max 6 words of
  on-screen text per beat (`studio/creative.py`).
- QC on every render: black/frozen frames, loudness, duration, captions, voice engine (`studio/qc.py`).
Evidence: craft-guidance, plus our own analytics once styles have 7-day readings.
