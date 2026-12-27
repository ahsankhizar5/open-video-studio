# Open Video Studio — $0 Any-Niche AI Content Creation System

An end-to-end, **$0-budget, low-hardware AI video production studio** designed to reverse-engineer *any* viral channel style and produce studio-grade YouTube Shorts (`1080×1920`, `1:00–1:30`) and long-form documentaries (`1920×1080`) with **100% real animated motion** — zero paid video APIs and zero high-end local GPU required.

---

## Core Architecture: Style-First, 3 Proven `$0` Production Modes

1. **Reverse-Engineer Any Style Once (`STYLE_BIBLE.md`):** Feed 1–3 reference videos from any channel → `video-analyzer` (free **Gemini 2.5 Flash** Vision + `PySceneDetect` + `faster-whisper`) generates a reusable `styles/<niche>/STYLE_BIBLE.md` + contact sheet + stylistic fingerprint.
2. **Route Visuals Across 3 Real-Motion Production Modes:**
   - **Mode 1 — Local 3D Code / WebGL (`Three.js` + `Remotion` + `Playwright` D3D11 GPU):** Driven by `studio/webgl_render.py` (`--gl d3d11`, `~0.46s/frame` on legacy AMD/Intel GPUs with WebGL-decimated `.glb` LODs). Renders full 48–60s HD 3D explainers **100% locally in ~10 minutes** with zero cloud queues (*You Engineered It*, *Rick's Clips*, *Pixel 3D*, *Roblox stories*, mechanical cutaways).
   - **Mode 2 — Upgraded Cloud GPU Blender 4.2.3 LTS (`studio/blender_mode2_kit.py` + `cloud-render/blender_cloud_render.ipynb`):** True raytraced **Cycles OPTIX + GPU OpenImageDenoise** (`36` samples, automatic **parallel `2×T4`** dual-worker speedup on Kaggle or single `T4` on Colab). Includes real Bokeh **Depth-of-Field**, **Motion Blur**, organic handheld cinema camera rigs, CC0 `.glb` props & Poly Haven HDRI/PBR environments, steel W-beam highway guardrails/lamps/organic trees, and **Mixamo / Plask** rigged human character support.
   - **Mode 3 — 2D / Motion-Graphics Code (`Remotion` + `Lemo-Opuscar`):** Fast 100% local React/SVG/Canvas motion graphics for *Vox / Netflix* documentaries, maps, data/finance explainers, and painterly art styles (~3 min local).
3. **Anti-Static Camera Choreography (`studio/camera_choreographer.py`):** 12 cinema camera moves (`dolly_in/out`, `orbit_left/right`, `crane_up/down`, `dutch_whip`, `handheld_push`, `parallax_pan`, `impact_punch`, `rack_focus_drift`) preventing consecutive static or repeated shots.
4. **100% Free Broadcast Audio & Captions:** Unlimited neural voiceovers (`Edge-TTS`, 6 narrator presets), exact millisecond caption timestamps (`faster-whisper`), 28 starter SFX (`assets/sfx/`) + 5 royalty-free mood music beds (`assets/music/`), automatic sidechain music ducking, and **`-14 LUFS`** YouTube mastering.
5. **Automated Visual QA Gate:** Inspects 6-to-8-frame contact sheets (`critique_render.py` / `webgl_render.py --mode qa`) before and after full renders to catch framing, lighting, clipping, or caption issues early.

---

## Niche-Isolation Rule (Keep Core Files Clean!)

To prevent changes for one niche from breaking another niche:
- **Never edit core system files** (`studio/`, `cloud-render/`, `video-analyzer/`, `.agents/skills/`) for single-video tweaks.
- Keep every niche's style rules inside `styles/<niche-slug>/STYLE_BIBLE.md` and every episode's working files inside `D:\VideoStudio\projects\<episode>\` (or gitignored `projects/`).
- The factory baseline is tagged as **`v1.0-clean-baseline`** — restore anytime with `git checkout v1.0-clean-baseline -- studio/ cloud-render/ video-analyzer/`.

---

## Repository Structure

```text
├── studio/                        # Unified CLI & core production scripts
│   ├── studio.cmd                 # One-command Windows entrypoint
│   ├── cli.py                     # Subcommand dispatcher (8 commands)
│   ├── style_cloner.py            # 1-3 ref links -> styles/<niche>/STYLE_BIBLE.md
│   ├── critique_render.py         # Demo Visual Critique Agent (Gemini Vision)
│   ├── tts_edge.py                # Free Edge-TTS narrator + faster-whisper word sync
│   ├── master_audio.py            # FFmpeg VO + sidechain-ducked music + SFX -> -14 LUFS
│   ├── camera_choreographer.py    # 12 anti-static cinema camera presets & validator
│   ├── webgl_render.py            # Mode 1: Local Three.js + Remotion + Playwright D3D11 renderer
│   └── blender_mode2_kit.py       # Mode 2: Blender DoF, Motion Blur, Mixamo/GLB & highway env kit
├── cloud-render/                  # Free Cloud GPU Blender Kit
│   ├── blender_cloud_render.ipynb # Parallel 2xT4 Kaggle & Colab T4 Cycles OPTIX + GPU OIDN notebook
│   └── pack_for_cloud.py          # Packs .blend or .py (+ Mode 2 kit) + assets into cloud ZIP
├── video-analyzer/                # Upgraded BrightWayAI video-analyzer (free Gemini/Groq/OpenRouter/Offline)
├── .agents/skills/                # 18 modular agent skills (rea-video, shot-director, hooks, lemo-opuscar, etc.)
├── Few Viral Shorts Formats/      # 12 ready-to-use viral niche format playbooks
├── assets/
│   ├── sfx/                       # 28 starter sound effects
│   ├── music/                     # 5 royalty-free mood beds + CREDITS.md
│   └── FREE_ASSETS_GUIDE.md       # CC0 3D/HDRI/PBR/Mixamo/Audio sources
├── renderer/                      # Lightweight FFmpeg shim
├── styles/                        # Niche STYLE_BIBLE.md library (_template + you-engineered-it)
├── AGENTS.md                      # Always-on studio quality & storage rules
└── setup-windows.ps1              # 1-command Windows environment restorer (keeps C: clean on D:)
```

---

## Quick Start (Windows)

### 1. Restore Environment on Any Machine
```powershell
.\setup-windows.ps1
```
Then add your free Vision key (`GEMINI_API_KEY` from [Google AI Studio](https://aistudio.google.com/apikey), or free `GROQ_API_KEY` / `OPENROUTER_API_KEY`) to `video-analyzer\.env`.

### 2. Run the Studio Pipeline
```powershell
# 1. Reverse-engineer any channel into a reusable STYLE_BIBLE.md
.\studio\studio.cmd style-clone --niche my-niche "https://youtube.com/shorts/REF1" "https://youtube.com/shorts/REF2"

# 2. Generate free neural VO + exact word-level caption JSON
.\studio\studio.cmd tts --script script.txt -o D:\VideoStudio\projects\ep01\vo.mp3 --preset shorts_energetic --sync

# 3. Mix VO + sidechain-ducked music bed + SFX cues -> -14 LUFS
.\studio\studio.cmd master-audio --vo vo.mp3 --music assets\music\tech_upbeat_digital_infinity.mp3 --sfx cues.json -o master.wav

# 4a. (Mode 1 — Local 3D WebGL) QA + Render Remotion Three.js bundle on local D3D11 GPU
.\studio\studio.cmd webgl-render D:\VideoStudio\projects\ep01\bundle -c MyComp -n 1164 --mode qa -o D:\VideoStudio\projects\ep01\stills
.\studio\studio.cmd webgl-render D:\VideoStudio\projects\ep01\bundle -c MyComp -n 1164 --mode render --audio master.wav -o output\ep01_FINAL.mp4

# 4b. (Mode 2 — Cloud Blender CG) Pack scene + Mode 2 kit for Kaggle 2xT4 / Colab T4
.\studio\studio.cmd pack-cloud scene.py --assets-dir assets\ --samples 36 -o D:\VideoStudio\temp\ep01_cloud_bundle.zip

# 5. Audit your demo MP4 before full render
.\studio\studio.cmd critique demo.mp4 --style styles\my-niche\STYLE_BIBLE.md
```

---

## License & Credits
- Core studio scripts & workflows: MIT License.
- Embedded `video-analyzer`: MIT License (originally by BrightWayAI, extended here with free Gemini/Groq/OpenRouter/Offline multi-provider support + Node.js yt-dlp EJS runtime).
- Background music licenses and attributions: see [`assets/music/CREDITS.md`](assets/music/CREDITS.md).
