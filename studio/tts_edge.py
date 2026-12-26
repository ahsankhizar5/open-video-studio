#!/usr/bin/env python3
"""
Free Unlimited Neural Voiceover Generator (Edge-TTS) + Optional Whisper Word Sync.

Zero API key, zero credit cost, natural Microsoft Neural voices, strict duration
reporting (including the 60.5s-89.5s Shorts gate), and optional millisecond word
timestamps via local `faster-whisper` ready for Remotion captions.

Usage:
    studio.cmd tts --text "Here is why..." -o voice.mp3 --preset shorts_energetic --sync
    studio.cmd tts --script script.txt -o voice.mp3 --preset doc_narrator --rate "+6%"
    studio.cmd tts --list-presets
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import subprocess
from pathlib import Path

import edge_tts

VOICE_PRESETS = {
    "shorts_energetic": {
        "voice": "en-US-AndrewNeural",
        "rate": "+8%",
        "pitch": "+0Hz",
        "description": "Punchy, clear male narrator for YouTube Shorts / explainers (Zack D. / Rick's Clips style)",
    },
    "shorts_punchy_alt": {
        "voice": "en-US-BrianNeural",
        "rate": "+6%",
        "pitch": "+0Hz",
        "description": "Crisp conversational US male voice for fast-paced Shorts",
    },
    "doc_narrator": {
        "voice": "en-GB-RyanNeural",
        "rate": "+0%",
        "pitch": "-2Hz",
        "description": "Calm, authoritative British documentary voice (Fern / Vox / Netflix style)",
    },
    "story_cinematic": {
        "voice": "en-US-ChristopherNeural",
        "rate": "-2%",
        "pitch": "-3Hz",
        "description": "Deep, warm storytelling voice (Zelva / suspense / history)",
    },
    "female_explainer": {
        "voice": "en-US-AvaNeural",
        "rate": "+4%",
        "pitch": "+0Hz",
        "description": "Clear, modern US female narrator for tech, science & lifestyle",
    },
    "casual_meme": {
        "voice": "en-US-GuyNeural",
        "rate": "+10%",
        "pitch": "+2Hz",
        "description": "Upbeat, fast casual voice (Roblox / meme / internet story style)",
    },
}


def get_audio_duration(audio_path: str) -> float:
    result = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            audio_path,
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(result.stdout.strip())


async def _synthesize(text: str, out_path: str, voice: str, rate: str, pitch: str) -> None:
    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
    await communicate.save(out_path)


def extract_word_timestamps(audio_path: str, out_json: str, model_size: str = "base.en") -> list[dict]:
    from faster_whisper import WhisperModel

    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(audio_path, word_timestamps=True, vad_filter=True)
    words = []
    for seg in segments:
        for w in seg.words or []:
            token = (w.word or "").strip()
            if not token:
                continue
            words.append({
                "word": token,
                "start_ms": int(round(w.start * 1000)),
                "end_ms": int(round(w.end * 1000)),
            })
    Path(out_json).write_text(json.dumps(words, indent=2, ensure_ascii=False), encoding="utf-8")
    return words


def main():
    parser = argparse.ArgumentParser(description="Free neural voiceover generator (Edge-TTS) + Whisper caption sync.")
    parser.add_argument("--list-presets", action="store_true", help="Show available voice presets and exit")
    parser.add_argument("--text", "-t", default=None, help="Inline script text to speak")
    parser.add_argument("--script", "-s", default=None, help="Path to a UTF-8 .txt script file")
    parser.add_argument("--out", "-o", default=None, help="Output audio path (.mp3 or .wav)")
    parser.add_argument("--preset", "-p", default="shorts_energetic", choices=list(VOICE_PRESETS.keys()))
    parser.add_argument("--voice", default=None, help="Override Edge-TTS voice ID (e.g. en-US-AndrewNeural)")
    parser.add_argument("--rate", default=None, help="Override speaking rate (e.g. +8%%, -5%%)")
    parser.add_argument("--pitch", default=None, help="Override pitch (e.g. -2Hz, +0Hz)")
    parser.add_argument("--sync", action="store_true", help="Also generate exact millisecond word timestamps JSON via faster-whisper")
    parser.add_argument("--whisper-model", default="base.en", help="faster-whisper model for --sync (default: base.en)")
    args = parser.parse_args()

    if args.list_presets:
        for name, cfg in VOICE_PRESETS.items():
            print(f"{name:18s} | {cfg['voice']:24s} | rate={cfg['rate']:4s} | {cfg['description']}")
        return

    if not args.out:
        parser.error("--out is required unless --list-presets is set")

    if args.script:
        text = Path(args.script).read_text(encoding="utf-8-sig").strip()
    elif args.text:
        text = args.text.strip()
    else:
        parser.error("Provide either --text or --script")

    preset = VOICE_PRESETS[args.preset]
    voice = args.voice or preset["voice"]
    rate = args.rate or preset["rate"]
    pitch = args.pitch or preset["pitch"]

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Edge-TTS outputs MP3 natively; convert to WAV if requested
    raw_mp3 = out_path if out_path.suffix.lower() == ".mp3" else out_path.with_suffix(".tmp.mp3")
    asyncio.run(_synthesize(text, str(raw_mp3), voice, rate, pitch))

    if raw_mp3 != out_path:
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(raw_mp3), "-ar", "48000", "-ac", "2", str(out_path)],
            capture_output=True,
            check=True,
        )
        raw_mp3.unlink(missing_ok=True)

    dur = get_audio_duration(str(out_path))
    words_count = len(text.split())
    wpm = round((words_count / dur) * 60) if dur > 0 else 0
    shorts_ok = 60.5 <= dur <= 89.5
    print(f"Saved voiceover: {out_path}")
    print(f"  Voice: {voice} (rate={rate}, pitch={pitch})")
    print(f"  Duration: {dur:.2f}s | Words: {words_count} (~{wpm} WPM)")
    print(f"  Shorts 60.5-89.5s gate: {'PASS' if shorts_ok else 'OUTSIDE SHORTS RANGE'}")

    if args.sync:
        sync_path = str(out_path.with_suffix(".words.json"))
        words = extract_word_timestamps(str(out_path), sync_path, model_size=args.whisper_model)
        print(f"  Word timestamps ({len(words)} words): {sync_path}")


if __name__ == "__main__":
    main()
