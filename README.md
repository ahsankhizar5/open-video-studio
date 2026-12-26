# Open Video Studio — $0 Any-Niche AI Content Creation System

An end-to-end, **$0-budget, low-hardware AI video production studio** designed to reverse-engineer *any* viral channel style and produce studio-grade YouTube Shorts (`1080×1920`, `1:00–1:30`) and long-form documentaries (`1920×1080`) without paid video APIs or an expensive local GPU.

---

## Core Architecture: Style-First, 3-Engine Routing

1. **Reverse-Engineer Any Style Once (`STYLE_BIBLE.md`):** Feed 1–3 reference videos from any channel → `video-analyzer` (free **Gemini 2.5 Flash** Vision + `PySceneDetect` + `faster-whisper`) generates a reusable `styles/<niche>/STYLE_BIBLE.md` + contact sheet + 8-field stylistic fingerprint.
2. **Route Visuals to the Lightest Studio-Quality Engine:**
   - **Engine A — Local Code / WebGL (`Three.js` + `Remotion`):** Runs on CPU for Vox/Netflix documentaries, 3D stickman (`Rick's Clips`), Pixel 3D explainers, Roblox stories, finance/data, and motion graphics.
   - **Engine B — Cloud GPU Blender 4.2.3 LTS (`cloud-render/blender_cloud_render.ipynb`):** Offloads photorealistic **Cycles OptiX** rendering (`Zack D. Films`, `Fern` 3D documentaries, automotive/engineering cutaways) to free **Google Colab T4 (15 GB VRAM)** or **Kaggle 2×T4 (30 hrs/wk, 12-hr Commit)**.
   - **Engine C — Still-to-Film Depth Parallax (`still-to-film` skill):** Animates illustrated 2D keyframe art with depth parallax, camera motion, and particles (`Zelva Studio` style) without paid video APIs.
3. **100% Free Broadcast Audio & Captions:** Unlimited neural voiceovers (`Edge-TTS`, 6 narrator presets), exact millisecond caption timestamps (`faster-whisper`), 28 starter SFX (`assets/sfx/`) + 5 royalty-free mood music beds (`assets/music/`), automatic sidechain music ducking, and **`-14 LUFS`** YouTube mastering.
4. **Automated 10–15s Demo Visual Critique Loop:** Before rendering a full video, `critique_render.py` builds a keyframe contact sheet and audits geometry clipping, stiff poses, lighting, captions, and style fidelity via Gemini Vision.

---

## Niche-Isolation Rule (Keep Core Files Clean!)

To prevent changes for one niche from breaking another niche:
- **Never edit core system files** (`studio/`, `cloud-render/`, `video-analyzer/`, `.agents/skills/`) for single-video tweaks.
- Keep every niche's style rules inside `styles/<niche-slug>/STYLE_BIBLE.md` and every episode's working files inside `projects/<niche-slug>/<episode>/` (gitignored, or on `D:\VideoStudio\projects\`).
- The clean factory baseline is tagged as **`v1.0-clean-baseline`** — restore anytime with `git checkout v1.0-clean-baseline -- studio/ cloud-render/ video-analyzer/`.

---

## Repository Structure

```text
├── studio/                       # Unified CLI & core production scripts
│   ├── studio.cmd                # One-command Windows entrypoint
│   ├── cli.py                    # Subcommand dispatcher
│   ├── style_cloner.py           # 1-3 ref links -> styles/<niche>/STYLE_BIBLE.md
│   ├── critique_render.py        # 10-15s demo Visual Critique Agent (Gemini Vision)
│   ├── tts_edge.py               # Free Edge-TTS narrator + faster-whisper word sync
│   └── master_audio.py           # FFmpeg VO + sidechain-ducked music + SFX -> -14 LUFS
├── cloud-render/                 # Free Cloud GPU Blender Kit
│   ├── blender_cloud_render.ipynb # Auto-detects Google Colab T4 & Kaggle 2xT4 (Blender 4.2 LTS)
│   └── pack_for_cloud.py         # Packs .blend or .py scene + assets into cloud ZIP bundle
├── video-analyzer/               # Upgraded BrightWayAI video-analyzer (free Gemini/Groq/OpenRouter/Offline)
├── .agents/skills/               # 18 modular agent skills (rea-video, shot-director, still-to-film, hooks, etc.)
├── Few Viral Shorts Formats/     # 12 ready-to-use viral niche format playbooks
├── assets/
│   ├── sfx/                      # 28 starter sound effects
│   ├── music/                    # 5 royalty-free mood beds + CREDITS.md
│   └── FREE_ASSETS_GUIDE.md      # CC0 3D/HDRI/PBR/Mixamo/Audio sources
├── renderer/                     # Lightweight FFmpeg shim
├── styles/_template/             # Reusable style template
├── AGENTS.md                     # Always-on studio quality & storage rules
└── setup-windows.ps1             # 1-command Windows environment restorer (keeps C: clean on D:)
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
.\studio\studio.cmd master-audio --vo vo.mp3 --music assets\music\doc_suspense_krasnoshchok.mp3 --sfx cues.json -o master.wav

# 4. (Photoreal 3D) Pack scene for free Colab T4 / Kaggle 2xT4 Blender Cycles render
.\studio\studio.cmd pack-cloud scene.py --assets-dir assets\ -o D:\VideoStudio\temp\ep01_cloud_bundle.zip

# 5. Audit your 10-15s demo MP4 before full render
.\studio\studio.cmd critique demo.mp4 --style styles\my-niche\STYLE_BIBLE.md
```

### 3. Cloud GPU Blender Setup (Colab or Kaggle)
- Upload `cloud-render/blender_cloud_render.ipynb` to **Google Colab** (`Runtime -> T4 GPU`) or **Kaggle** (`Accelerator -> GPU T4 x2`, `Internet -> On`).
- Upload your `*_cloud_bundle.zip` to Google Drive (`MyDrive/BlenderCloud/`) or as a Kaggle Dataset and run all cells to get a `CRF 15` H.264 MP4 rendered with multi-GPU Cycles OptiX.

---

## License & Credits
- Core studio scripts & workflows: MIT License.
- Embedded `video-analyzer`: MIT License (originally by BrightWayAI, extended here with free Gemini/Groq/OpenRouter/Offline multi-provider support).
- Background music licenses and attributions: see [`assets/music/CREDITS.md`](assets/music/CREDITS.md).
