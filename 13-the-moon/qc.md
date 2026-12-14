# QC report: video.mp4

**Result: FAIL: black_frames**

| check | result | detail |
|---|---|---|
| resolution | ok | 1920x1080 |
| aspect_ratio | ok | 1.7778 |
| frame_rate | ok | 30.00 fps |
| duration | ok | 508.24s (target 480-600s) |
| audio_stream | ok | 1 stream(s) |
| loudness | ok | -14.0 LUFS integrated |
| true_peak | ok | -1.3 dBTP |
| black_frames | FAIL | 1 black segment(s) [('46.7', '46.966667')] |
| frozen_scenes | ok | 0 frozen segment(s) >1.5s [] |
| temporal_flicker | WARN | 28 large brightness jumps (cuts excluded only if <=2) |
| subject_movement | ok | 9% of sampled intervals nearly static |
| repeated_footage | ok | 79 near-identical distant frame pairs |
| caption_sync | ok | 93% words matched by speech recognition, median offset 145 ms |
