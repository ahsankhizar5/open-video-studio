---
name: whisper-caption-sync
description: Exact millisecond word-level speech alignment using Python 3.11 faster-whisper (base.en, int8) with canonical script matching and strict 1:00-1:30 duration gating.
---

# Whisper Word-Level Caption & Beat Sync

Always invoke **Python 3.11** (where `faster-whisper`, `imageio-ffmpeg`, `numpy`, and `pillow` are already installed):
```powershell
$py = 'C:\Users\ahsan\AppData\Local\Programs\Python\Python311\python.exe'
```

## Mandatory Workflow
1. **Strict Duration Gate (`60.5s` – `89.5s`):**
   - Measure raw ElevenLabs voiceover MP3 duration with `renderer\ffmpeg.cmd -i voiceover_raw.mp3`.
   - If inside `60.5s–89.5s`, keep it **100% unmodified**!
   - Only if slightly outside range, apply minimal pitch-preserving `atempo` (`0.92–1.08`) OR add/trim a few words and regenerate.
2. **Exact Word Alignment (`faster-whisper base.en`, CPU `int8`):**
   - Run `model.transcribe(audio_path, language="en", word_timestamps=True, vad_filter=False)`.
   - Align Whisper words onto the **canonical script tokens** using `difflib.SequenceMatcher` (normalized alphanumeric) so proper nouns (`Bosozoku`, `Tsurikawa`, `Kyūshakai`, car model names) keep **100% exact spelling** while inheriting Whisper's exact `(start, end)` timestamps.
3. **Rhythmic Lower-Center Caption Chunking:**
   - Pop **1 punchy word at a time** (merge only tiny connectors/model badges like `"in 2001"`, `"Type R"`, `"child seat"`, `"pearl paint"` when spoken `< 0.22s`).
   - Enforce **zero overlap** and **zero drift** — never spread words proportionally across whole paragraphs!
   - Output:
     - `captions.json` (`[{start, end, text}]`)
     - `timeline.json` (exact shot boundaries snapped `-0.08s` to trigger words)
     - `sfx_cues.json` (exact SFX trigger times snapped to action words)
4. **Target Match Rate:** Confirm `>= 90%` exact word matches before proceeding to rendering.
