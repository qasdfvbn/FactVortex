# Fact Vortex cinematic engine: tools, infrastructure, limits

The production machine is a **GitHub-hosted runner**: 4 CPU cores, 16 GB RAM, no GPU.
This is free for public repositories. All tests below were actually run, either in this
repository's Actions or in the development container (Ubuntu 24.04, 4 CPU cores, no GPU).

## Tool evaluation

| Tool | Status | Runs on GitHub runner? | Notes |
|---|---|---|---|
| FFmpeg / FFprobe | **in use** | yes | encode, mix, sidechain ducking, loudnorm, ebur128, blackdetect, freezedetect |
| Pillow, NumPy | **in use** | yes | |
| SciPy 1.18 | **in use** | yes | audio filters (Butterworth) |
| OpenCV (headless) 5.1 | **in use** | yes | grading LUTs, bloom, defocus, transitions |
| skia-python 144.1 | **in use, main renderer** | yes (needs `libegl1`) | anti-aliased vector rendering, gradients, blur; about 0.3–0.45 s per 1080x1920 frame |
| faster-whisper 1.2 | **in use (QC)** | yes, CPU int8 | checks caption sync. The model comes from huggingface.co, which is blocked in the dev container, so the check is skipped there |
| edge-tts | **in use** | yes | natural voice. Blocked in the dev container, which falls back to espeak-ng (test only) |
| rembg + onnxruntime | tested | yes | subject cut-out for 2.5D animation of AI stills (about 0.8 s per image). Not wired into the default path yet |
| Blender 4.0 (headless) | tested | Cycles CPU only | Cycles on CPU: about 3 s per frame for a single sphere at 16 samples, so a real scene would take 10–30 s per frame (hours per Short). Eevee needs a GPU/OpenGL: it failed with EGL errors on a headless CPU runner. **Not used for routine production.** |
| Manim Community 0.19 | available (pip) | yes | suitable for equation/diagram scenes; not needed yet because Skia covers diagrams |
| MoviePy | not installed | yes | redundant with direct FFmpeg piping |
| Remotion / Three.js | not installed | yes, but slow (headless Chrome, software WebGL) | redundant with Skia; would add Node/Chrome to every run |
| Piper TTS 1.9 | installed, not used | yes | offline voice. Its voice models are on huggingface.co (blocked here); a possible free fallback for edge-tts |
| WhisperX | not installed | CPU possible but heavy (PyTorch) | faster-whisper already covers alignment QC |
| PyTorch | not installed | CPU only | only needed by GPU models below |
| ComfyUI, Wan Video, LTX-Video | **not active** | **no**: needs an NVIDIA GPU (8–24 GB VRAM) | would need a paid GPU service (e.g. a cloud GPU at about $0.5–2 per hour). Not activated: no billing without owner approval |
| Cloud video APIs (Runway, Kling, Luma, Veo) | **not active** | n/a | paid per second of video; not activated |

## What the engine does (all CPU, all free)

- **Rigged procedural animation.** An octopus with 8 FK-chain arms (28 bones each) and FABRIK IK reach. It has breathing, a jet-propulsion swim gait, blinking, gaze, and horizontal pupils kept level.
- **Other animals.** Jellyfish (bell contraction plus verlet-rope tentacles), anglerfish (FK lure, jaw) and fish schools (body-wave swimming, photophores).
- **Scientific visualisation.** X-ray cutaway with gills, two branchial hearts and the systemic heart, with heart contraction and particle blood flow from pale (deoxygenated) to blue. Nerve cords with travelling impulses. A molecular hemocyanin scene where Cu₂ binds O₂. A blood comparison scene. Labels with animated leader lines.
- **Camera.** Dolly, tracking with parallax, crane, push-in, rack focus, match moves (parameters blend across shots) and macro-zoom transitions.
- **Environment.** Depth-graded water, volumetric rays, caustics, marine snow at several depths, kelp and coral, and bubbles. The documentary includes a continuous descent with a depth meter.
- **Finishing.** Filmic tone curve, split toning, bloom, vignette and grain.
- **Sound.** Original synthesised score, underwater ambience and SFX, plus heartbeats locked to the on-screen systole. Music ducks under the voice, with two-pass loudnorm to −14 LUFS.
- **Pipeline.** Script → storyboard JSON (entities and events per sentence) → shots → QC (resolution, fps, duration, loudness, black, frozen and repeated frames, motion, caption sync) → manifest.

## Honest limits

- **The look is stylised 2D/2.5D vector animation, not photoreal 3D.** Photoreal 3D (PBR, subsurface scattering, global illumination) would need Blender with a GPU.
- **Every new animal needs a rig module.** Today there are rigs for the octopus, jellyfish, anglerfish and fish. Shorts about other subjects still use the older 2.5D illustrated pipeline (`yt/`) until their rigs are built.
- **Some documentary visual modules are not built yet.** Paragraphs whose module is missing fall back to the open-water descent; they are listed in `manifest.json → modules_missing`.

## Reproducible install

```bash
sudo apt-get install -y ffmpeg libegl1 espeak-ng
pip install -r requirements.txt -r requirements-studio.txt
python -m studio.make_short content/cinematic/035-octopus-three-hearts.json
python -m studio.doc content/documentaries/01-deep-ocean.json --seconds 60
```
