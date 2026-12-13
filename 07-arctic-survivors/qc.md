# QC report: video.mp4

**Result: FAIL: duration**

| check | result | detail |
|---|---|---|
| resolution | ok | 1920x1080 |
| aspect_ratio | ok | 1.7778 |
| frame_rate | ok | 30.00 fps |
| duration | FAIL | 460.19s (target 480-600s) |
| audio_stream | ok | 1 stream(s) |
| loudness | ok | -14.0 LUFS integrated |
| true_peak | ok | -1.2 dBTP |
| black_frames | ok | 0 black segment(s) [] |
| frozen_scenes | ok | 0 frozen segment(s) >1.5s [] |
| temporal_flicker | WARN | 9 large brightness jumps (cuts excluded only if <=2) |
| subject_movement | ok | 3% of sampled intervals nearly static |
| repeated_footage | WARN | 107 near-identical distant frame pairs |
| caption_sync | ok | 92% words matched by speech recognition, median offset 139 ms |
