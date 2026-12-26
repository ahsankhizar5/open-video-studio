---
name: any-niche-content-studio
description: End-to-end $0 AI content production pipeline for ANY niche on low-VRAM hardware: reverse-engineers reference channels into a reusable STYLE_BIBLE.md, routes renders across Local Three.js/Remotion, Cloud GPU Blender (Kaggle 2xT4 / Colab T4), or Still-to-Film Parallax, generates free Edge-TTS voiceovers + faster-whisper captions + sidechain-ducked -14 LUFS audio, and runs an automated Gemini Vision Critique pass on 10-15s demos before full rendering.
---

# Any-Niche Content Creation Studio (Low-Hardware / $0 Pipeline)

Use this master workflow whenever creating high-quality Shorts (1:00–1:30, 1080×1920) or long-form (1920×1080) videos in **any niche** without paid APIs or a local high-end GPU.

## Unified CLI Entrypoint
All pipeline tools run from the `D:\VideoStudio\video-analyzer-venv` environment via:
```powershell
.\studio\studio.cmd <command> [args]
```
Commands: `style-clone`, `critique`, `tts`, `master-audio`, `pack-cloud`, `analyze`.

---

## Stage 1 — Reverse-Engineer Any Channel Into a Reusable `STYLE_BIBLE.md`
Given 1–3 reference video URLs or local files from a target channel:
```powershell
.\studio\studio.cmd style-clone --niche <niche-slug> "<url1>" "<url2>"
```
- Uses `video-analyzer` (`gemini-2.5-flash` free tier + `PySceneDetect` + `faster-whisper`) + `rea-video` classification.
- Outputs `styles/<niche-slug>/STYLE_BIBLE.md` + `styles/<niche-slug>/refs/` (contact sheets, frames, breakdowns).
- Build **once per niche**, then reuse `STYLE_BIBLE.md` for every future episode in that niche.

---

## Stage 2 — Hook, Script & Shot Direction
1. Read `styles/<niche-slug>/STYLE_BIBLE.md` and combine:
   - `hook-design` / `visual-hook` for the first 3 seconds (pattern interrupt + curiosity gap).
   - `shot-director` for concrete camera language (push-in, whip-pan, cutaway, parallax, focal length).
   - `short-form-storyboard` for beat-by-beat visual mapping (every spoken line has an animated visual beat + SFX cue).
2. Keep scripts original & copyright-safe; remove/replace any reference branding.

---

## Stage 3 — Free Voiceover, Captions & Audio Mastering
1. **Generate unlimited free neural voiceover + millisecond Whisper captions:**
   ```powershell
   .\studio\studio.cmd tts --script script.txt -o D:\VideoStudio\projects\<slug>\vo.mp3 --preset shorts_energetic --sync
   ```
   - Presets: `shorts_energetic`, `shorts_punchy_alt`, `doc_narrator`, `story_cinematic`, `female_explainer`, `casual_meme`.
   - Automatically checks the **60.5s–89.5s** Shorts gate and writes `vo.words.json` via `faster-whisper`.
2. **Mix VO + sidechain-ducked music bed + SFX cues → `-14 LUFS` stereo master:**
   ```powershell
   .\studio\studio.cmd master-audio --vo vo.mp3 --music assets/music/bed.mp3 --sfx cues.json -o master.wav
   ```

---

## Stage 4 — Smart 3-Engine Visual Router (Hardware-Safe)
Never waste time running heavy photorealistic raytracing on a 1 GB laptop GPU. Route by `STYLE_BIBLE.md`:

| Engine | Tooling | Use For |
|---|---|---|
| **Engine A — Local Code / WebGL** | `Three.js` + `Remotion` (`D:\VideoStudio\remotion`) + Playwright | Vox/Netflix documentaries, Rick's Clips 3D stickman, Pixelated 3D explainers, Roblox stories, data/finance, motion graphics |
| **Engine B — Cloud GPU Blender** | Local Python builds `.blend`/`.py` → `.\studio\studio.cmd pack-cloud ...` → `cloud-render/blender_cloud_render.ipynb` on **Kaggle (2×T4, 30 hrs/wk, 12-hr Commit)** or **Colab (T4 + Drive)** | Photoreal 3D (**Zack D. Films**, **Fern 3D docs**, automotive/engineering cutaways) |
| **Engine C — Still-to-Film Parallax** | `still-to-film` skill (`depthshot.js` / Remotion / FFmpeg) + consistent keyframe art | **Zelva Studio** cinematic 2D/illustrated story shorts (no paid video API needed) |

See `assets/FREE_ASSETS_GUIDE.md` for CC0 HDRIs, PBR textures, rigged Mixamo humans, GLB props, and SFX packs.

---

## Stage 5 — Mandatory 10–15s Demo + Visual Critique Agent
Before rendering a full video, ALWAYS render a **10–15 second demo** (or keyframe pass) and audit it:
```powershell
.\studio\studio.cmd critique demo.mp4 --style styles\<niche-slug>\STYLE_BIBLE.md --out critique.md
```
- Flags mesh clipping, stiff/T-pose characters, lighting mismatches, static frames, and caption issues.
- Fix reported issues, re-verify until **PASS**, then run the full render.

---

## Stage 6 — Final Assembly & Storage Rules
- Assemble shots + lower-center kinetic captions (`y = 1285` on `1080×1920`) + mastered `-14 LUFS` audio in Remotion/FFmpeg (`H.264`, `yuv420p`, `CRF 15`, `+faststart`).
- **Keep `C:` free:** store all venvs, pip/npm caches, renders, and temp files on `D:\VideoStudio\`.
