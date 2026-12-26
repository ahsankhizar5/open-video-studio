---
name: ffmpeg-video-study
description: Frame-by-frame reference video analysis (scene-cut & interval keyframe extraction into contact sheets) plus final HD color grading, sharpening, and -14 LUFS audio mastering via the zero-bloat local FFmpeg shim.
---

# FFmpeg Frame-by-Frame Study & Mastering

Use the workspace zero-bloat FFmpeg shim (wraps `imageio-ffmpeg`'s built-in FFmpeg 7.1 binary with 0 MB extra storage):
```powershell
$ff = 'c:\Users\ahsan\Downloads\Contant Creation\renderer\ffmpeg.cmd'
```

## 1. Frame-by-Frame Reference Analysis (Mandatory Before Modeling)
Whenever analyzing a reference video file (saved to `D:\VideoStudio\temp\ref.mp4` or local clip):
1. Extract 1 keyframe every **1.5 seconds** AND detect major scene changes:
   ```powershell
   New-Item -ItemType Directory -Force 'D:\VideoStudio\temp\ref_frames' | Out-Null
   & $ff -y -i 'D:\VideoStudio\temp\ref.mp4' -vf "fps=1/1.5,scale=360:-1" 'D:\VideoStudio\temp\ref_frames\t_%03d.jpg'
   ```
   Scene-change keyframes:
   ```powershell
   & $ff -y -i 'D:\VideoStudio\temp\ref.mp4' -vf "select='gt(scene,0.28)',scale=360:-1" -vsync vfr 'D:\VideoStudio\temp\ref_frames\cut_%03d.jpg'
   ```
2. Build contact sheets with Python Pillow (e.g., 6×4 grid) and inspect **every sheet** with `read_file` to document:
   - Exact camera cuts, focal lengths (wide vs interior vs macro close-up), and movement per shot
   - Every 3D prop, tool, seat, road/garage environment element, and lighting mood
   - Exact timing and visual style of every modification/animation
3. Delete `D:\VideoStudio\temp\ref_frames\` and `ref.mp4` after finishing the video to keep storage clean.

## 2. Final HD Color Grading, Sharpening & Mastering
Always apply to the final native `1080×1920` output (never upscale 480p/540p!):
```powershell
& $ff -y -i 'input_raw.mp4' -i 'master_mix.wav' `
  -vf "eq=contrast=1.08:brightness=0.01:saturation=1.18,unsharp=5:5:0.55:3:3:0.25" `
  -af "loudnorm=I=-14:TP=-1.0:LRA=11" `
  -c:v libx264 -preset fast -crf 15 -pix_fmt yuv420p `
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest 'output_final.mp4'
```

## 3. Mandatory Verification
1. Verify `Duration` is strictly **`00:01:00.50` – `00:01:29.50`**.
2. Verify `1080x1920`, `yuv420p`, stereo `48000 Hz` AAC.
3. Extract 6+ verification frames right at key prop/action timestamps and inspect with `read_file` to confirm every spoken detail is visibly shown on screen with lower-center captions only.
