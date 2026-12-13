# QC report: video.mp4

**Result: FAIL: black_frames**

| check | result | detail |
|---|---|---|
| resolution | ok | 1920x1080 |
| aspect_ratio | ok | 1.7778 |
| frame_rate | ok | 30.00 fps |
| duration | ok | 546.07s (target 480-600s) |
| audio_stream | ok | 1 stream(s) |
| loudness | ok | -14.0 LUFS integrated |
| true_peak | ok | -1.4 dBTP |
| black_frames | FAIL | 2 black segment(s) [('368.2', '369.5'), ('369.666667', '369.933333')] |
| frozen_scenes | ok | 0 frozen segment(s) >1.5s [] |
| temporal_flicker | WARN | 40 large brightness jumps (cuts excluded only if <=2) |
| subject_movement | ok | 4% of sampled intervals nearly static |
| repeated_footage | ok | 16 near-identical distant frame pairs |
| caption_sync | ok | 92% words matched by speech recognition, median offset 140 ms |
