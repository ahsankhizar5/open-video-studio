---
name: any-niche-content-studio
description: End-to-end $0 AI content production pipeline for ANY niche on low-VRAM hardware: reverse-engineers reference channels into a reusable STYLE_BIBLE.md, routes renders across 3 proven engines (Mode 1 Local Three.js+Remotion+Playwright D3D11 GPU, Mode 2 Upgraded Cloud GPU Blender Cycles OPTIX with parallel 2xT4 + DoF/MotionBlur + Mixamo, or Mode 3 2D/Motion-Graphics Code), generates free Edge-TTS voiceovers + faster-whisper captions + sidechain-ducked -14 LUFS audio, and runs automated Visual QA before full rendering.
---

# Any-Niche Content Creation Studio (3-Mode Low-Hardware / $0 Pipeline)

Use this master workflow whenever creating high-quality Shorts (1:00–1:30, 1080×1920) or long-form (1920×1080) videos in **any niche** without paid APIs or an expensive local GPU.

## Unified CLI Entrypoint
All pipeline tools run from the `D:\VideoStudio\video-analyzer-venv` environment via:
```powershell
.\studio\studio.cmd <command> [args]
```
Commands: `style-clone`, `critique`, `tts`, `master-audio`, `camera-plan`, `webgl-render`, `pack-cloud`, `analyze`.

---

## Stage 1 — Reverse-Engineer Any Channel Into a Reusable `STYLE_BIBLE.md`
Given 1–3 reference video URLs or local files from a target channel:
```powershell
.\studio\studio.cmd style-clone --niche <niche-slug> "<url1>" "<url2>"
```
- Uses `video-analyzer` (`gemini-2.5-flash` free tier + `PySceneDetect` + `faster-whisper`) + `rea-video` classification.
- Outputs `styles/<niche-slug>/STYLE_BIBLE.md` + `styles/<niche-slug>/refs/`.
- Build **once per niche**, then reuse `STYLE_BIBLE.md` for every future episode in that niche.

---

## Stage 2 — Hook, Script & Anti-Static Camera Choreography
1. Read `styles/<niche-slug>/STYLE_BIBLE.md` and combine `hook-design`, `shot-director`, and `short-form-storyboard`.
2. **Enforce Anti-Static Camera Variety:** Use `.\studio\studio.cmd camera-plan` so **no two consecutive shots share the same angle or motion family** (`impact_punch`, `orbit_left/right`, `crane_up/down`, `handheld_push`, `parallax_pan`, `dutch_whip`, `dolly_in/out`, `rack_focus_drift`).

---

## Stage 3 — Free Voiceover, Captions & Audio Mastering
1. **Generate unlimited free neural voiceover + millisecond Whisper captions:**
   ```powershell
   .\studio\studio.cmd tts --script script.txt -o D:\VideoStudio\projects\<slug>\vo.mp3 --preset shorts_energetic --sync
   ```
2. **Mix VO + sidechain-ducked music bed + SFX cues → `-14 LUFS` stereo master:**
   ```powershell
   .\studio\studio.cmd master-audio --vo vo.mp3 --music assets/music/bed.mp3 --sfx cues.json -o master.wav
   ```

---

## Stage 4 — 3-Mode Smart Visual Router (Hardware-Safe, 100% Real Animated Motion)
Route by `STYLE_BIBLE.md`, realism target, and turnaround time:

| Mode | Engine & Tooling | Speed / Cost | Best For |
|---|---|---|---|
| **Mode 1 — Local 3D Code / WebGL** | `Three.js` + `Remotion` + `Playwright` via `studio.cmd webgl-render` (`--gl d3d11` hardware AMD WebGL2 @ `~0.46s/f`, WebGL-decimated `.glb` LODs) | **~10 min local (`$0`)** | Fast daily 3D explainers (*You Engineered It*, Rick's Clips, Pixel 3D, Roblox stories, mechanical cutaways) with zero cloud queues |
| **Mode 2 — Upgraded Cloud GPU Blender CG** | `studio/blender_mode2_kit.py` (Bokeh Depth-of-Field, Cycles Motion Blur, dynamic handheld cinema rig, CC0 `.glb` models, steel W-beam guardrails/lamps/organic trees, Mixamo/Plask animated `.glb`/`.fbx` humans) → `pack-cloud` → `cloud-render/blender_cloud_render.ipynb` (**parallel Kaggle `2×T4` / Colab `T4` Cycles OPTIX + GPU OIDN @ 36 samples**) | ~10–15 min cloud (`$0`) | Peak raytraced CG: vehicles, exact mechanical teardowns, X-ray glass cutaways, HDRI reflections |
| **Mode 3 — 2D / Motion-Graphics Code** | `Remotion` + `Lemo-Opuscar` (React/Canvas/SVG editorial & painterly motion) | **~3 min local (`$0`)** | Vox/Netflix documentaries, maps, data/finance explainers, oil/watercolor/ukiyo-e art films |

See `assets/FREE_ASSETS_GUIDE.md` for CC0 HDRIs, PBR textures, Mixamo/Plask characters, GLB props, and SFX packs.

---

## Stage 5 — Mandatory Visual QA Gate & Final Assembly
- Always inspect a 6-to-8-frame contact sheet (`read_file` or `.\studio\studio.cmd critique`) before and after full renders to catch clipping, static framing, or caption overlap.
- Overlay **ONLY lower-center word-by-word captions** (`y = 1285–1335` on `1080×1920`, `Arial Black` + thick black outline + spring-pop).
- **Keep `C:` free:** store all venvs, caches, renders, and projects on `D:\VideoStudio\`.
