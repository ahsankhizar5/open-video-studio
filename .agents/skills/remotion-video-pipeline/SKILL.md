---
name: remotion-video-pipeline
description: Programmatic Remotion (D:\VideoStudio\remotion) assembly for 1080x1920 vertical Shorts: sequencing beat-by-beat 3D shots, smooth transitions, word-by-word lower-center captions, and frame-accurate multi-track SFX audio.
---

# Remotion Video Pipeline (`D:\VideoStudio\remotion`)

Keep **all** Remotion files, `node_modules`, and `npm_config_cache` on **`D:`** so `C:` stays clean:
```powershell
$env:npm_config_cache = 'D:\VideoStudio\npm-cache'
Set-Location 'D:\VideoStudio\remotion'
```
Always reuse system Chrome in `remotion.config.ts`:
```ts
Config.setBrowserExecutable('C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe');
```

## Composition Standards
- Dimensions: **`1080 × 1920`** (9:16), **`24` or `30 fps`**.
- **Video Layer:** Sequence the beat-by-beat rendered 3D clips (`<OffthreadVideo>` / `<Video>`) with snappy cuts and subtle `@remotion/transitions` (`fade` / quick slide) synced to exact Whisper shot timestamps.
- **Audio Layer:**
  - Track 1: Unmodified ElevenLabs voiceover (`volume={1.0}`).
  - Tracks 2..N: Frame-accurate `<Sequence from={Math.round(cue.time * fps)}>` `<Audio>` SFX layers (`volume={cue.gain}`) so every cut, prop pop, and mechanical hit lands on the exact frame!
- **Caption Layer ONLY (NO Extra Overlays!):**
  - Strictly **lower center**: `position: 'absolute', left: 0, right: 0, top: 1285, transform: 'translateY(-50%)', textAlign: 'center'`.
  - Heavy bold white sans-serif (`Arial Black`, ~`90px`), crisp thick black stroke (`WebkitTextStroke` / layered `textShadow`), subtle spring pop (`scale 0.92 -> 1.0` over 3 frames) synced to `captions.json`.
  - **NEVER** add top callout headers, pointer lines, logos, watermarks, or progress bars!

## Rendering Command
```powershell
npx remotion render ShortComposition 'c:\Users\ahsan\Downloads\Contant Creation\output\<slug>_final.mp4' --codec h264 --crf 15 --pixel-format yuv420p
```
Also read `.agents/skills/remotion-best-practices/SKILL.md` for official Remotion patterns and performance tips.
