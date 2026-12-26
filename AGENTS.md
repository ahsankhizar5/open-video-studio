# Content Creation Studio Rules (Always On)

These rules apply to **every** daily short-form 3D video created in this workspace.

## Core Production Rules
1. **1 Perfect Video Per Day:** User provides the exact YouTube reference video link. Handle the full workflow automatically using **YouTube** (reference study), **Sketchfab** (3D vehicles + scene props), and **ElevenLabs** (voiceover + sound effects).
2. **Stay Very Close to the Reference (Copyright-Safe Tweaks Only):**
   - Match the reference video's setting, lighting mood, camera angles, pacing, and narrative structure closely.
   - Only make light edits to the script wording and remove/replace original creator logos, signs, or watermarks so it stays original and copyright-safe.
3. **Strict Duration (`1:00` – `1:30`):** Every final video MUST be **strictly between `60.5s` and `89.5s`**. Verify voiceover length before rendering; target **~1:12–1:22**.
4. **Captions ONLY — Lower Center & In Rhythm:**
   - Overlay **ONLY captions** on top of the video — **NO** top callout headers, **NO** pointer lines, **NO** banners, **NO** logos, **NO** extra graphics.
   - Position: **horizontally centered (`x = 540`) and LOWER CENTER vertically (`y = 1285` on `1080×1920`, ~67% down from top)** — **NOT** dead center.
   - Style: Heavy bold white sans-serif (`Arial Black`, ~90px) with thick black outline (`stroke_width = 10–11`) and subtle drop shadow.
   - Sync word-by-word in exact millisecond rhythm using `faster-whisper` (`base.en`, `word_timestamps=True`) on the unmodified final voiceover audio.
5. **Mandatory Frame-by-Frame Study + Real Beat-by-Beat 3D Animations (NO Empty Spinning Shots!):**
   - Always inspect the reference video **frame-by-frame with FFmpeg** first (`ffmpeg-video-study` skill) and build a **Shot-by-Shot Storyboard** (`short-form-storyboard` skill) before writing scene code.
   - **Every item and action mentioned in the script MUST actually be shown and animated in 3D** (e.g., if the script mentions a child seat in the back, bucket seat, spray paint, welding, tools, highway driving, or a part breaking off, fetch/build that actual 3D prop, cut to the exact close-up/interior angle, and animate it visibly on screen).
6. **True Native `1080×1920` HD Graphics + Color Grading:**
   - Output `1080×1920` (9:16 vertical, **24–30 fps**, H.264 `yuv420p`, `crf 15`, `+faststart`). **Never upscale 480p/540p.**
   - Prefer **Blender** (`D:\Tools\Blender\blender.exe`) PBR/EEVEE rendering for realistic HDRI lighting, shadows, ambient occlusion, metallic reflections, and detailed prop animation.
   - Apply clean filmic color grading + subtle sharpening and master audio loudness (`-14 LUFS`, 48 kHz stereo AAC `192k`).
7. **Punchy, Rich Sound Effects (SFX) Throughout:**
   - Layer clear, energetic, well-timed ElevenLabs SFX on **every camera cut, prop entry, and mechanical/engine beat** (`-5 to -8 dB` under voiceover) plus a subtle ambient/road bed where appropriate so viewers stay hooked.
8. **Always Close Extra Browser Tabs:**
   - Every browser subagent MUST close all extra tabs it opened during a task (model pages, YouTube watch pages, SFX pages, etc.) before finishing, leaving ONLY the user's original main tabs untouched so the browser stays clean.
9. **Kinetic Feel & Realism Polish (Close the Final 20% Gap):**
   - Every 3D driving/action shot should include spinning wheels, subtle suspension bounce, organic handheld camera micro-shake, punchy impact zoom/shake on bangs & cuts, subtle spring-pop animation on lower-center captions, beveled/textured mechanical cutaways (no flat untextured boxes), and a continuous engine/environment audio bed underneath the SFX hits.

## Storage & Environment Rules (CRITICAL — Keep `C:` Free!)
- **Python (has `imageio-ffmpeg`, `faster-whisper`, `pillow`, `numpy`, `playwright`):**
  `C:\Users\ahsan\AppData\Local\Programs\Python\Python311\python.exe`
- **FFmpeg (zero-bloat shim using `imageio-ffmpeg`):**
  `c:\Users\ahsan\Downloads\Contant Creation\renderer\ffmpeg.cmd`
- **Blender (portable on `D:`):**
  `D:\Tools\Blender\blender.exe`
- **Remotion project & npm cache (on `D:`):**
  `D:\VideoStudio\remotion` (always use `npm_config_cache=D:\VideoStudio\npm-cache` and reuse system Chrome `C:\Program Files\Google\Chrome\Application\chrome.exe`)
- **Temp files / heavy downloads:** Always put in `D:\VideoStudio\temp\` and delete archives after extraction. Never bloat `C:`!
