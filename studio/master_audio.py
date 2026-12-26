#!/usr/bin/env python3
"""
FFmpeg Broadcast Audio Mastering Pipeline (100% Free, Zero DAW Required).

Combines:
  1. Primary voiceover track
  2. Optional background music bed (auto-looped to VO length + automatic
     sidechain ducking so music drops cleanly whenever the narrator speaks)
  3. Optional JSON SFX cue sheet: [{"file": "assets/sfx/whoosh.wav", "at_ms": 1200, "gain_db": -6}]
  4. Final EBU R128 loudness normalization to -14 LUFS, 48 kHz stereo.

Usage:
    studio.cmd master-audio --vo voice.mp3 -o master.wav
    studio.cmd master-audio --vo voice.mp3 --music assets/music/bed.mp3 --sfx cues.json -o master.m4a
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path


def probe_duration(path: str) -> float:
    res = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            path,
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(res.stdout.strip())


def master_audio(
    vo_path: str,
    out_path: str,
    music_path: str | None = None,
    music_db: float = -16.0,
    sfx_json: str | None = None,
    target_lufs: float = -14.0,
    tail_pad: float = 0.35,
) -> Path:
    vo_dur = probe_duration(vo_path)
    total_dur = vo_dur + max(0.0, tail_pad)

    cmd = ["ffmpeg", "-y", "-i", vo_path]
    filter_parts = [
        # Clean voiceover: gentle highpass + consistent stereo 48kHz + split for sidechain trigger
        f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=75,"
        f"apad=pad_dur={tail_pad:.3f},atrim=0:{total_dur:.3f},asplit=2[vo_mix][vo_sc]"
    ]
    mix_inputs = ["[vo_mix]"]
    next_idx = 1

    if music_path:
        cmd += ["-stream_loop", "-1", "-i", music_path]
        fade_start = max(0.0, total_dur - 1.2)
        filter_parts.append(
            f"[{next_idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            f"atrim=0:{total_dur:.3f},volume={music_db}dB,"
            f"afade=t=in:st=0:d=0.4,afade=t=out:st={fade_start:.3f}:d=1.2[mus_raw]"
        )
        # Sidechain duck music ~7-9dB whenever narrator speaks
        filter_parts.append(
            "[mus_raw][vo_sc]sidechaincompress=threshold=0.02:ratio=6:attack=20:release=280[mus_duck]"
        )
        mix_inputs.append("[mus_duck]")
        next_idx += 1
    else:
        filter_parts.append("[vo_sc]anullsink")

    if sfx_json:
        cues = json.loads(Path(sfx_json).read_text(encoding="utf-8-sig"))
        for i, cue in enumerate(cues):
            sfx_file = cue["file"]
            if not Path(sfx_file).is_file():
                raise FileNotFoundError(f"SFX cue #{i + 1} not found: {sfx_file}")
            at_ms = max(0, int(cue.get("at_ms", 0)))
            gain_db = float(cue.get("gain_db", -6.0))
            cmd += ["-i", sfx_file]
            tag = f"sfx_{i}"
            filter_parts.append(
                f"[{next_idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
                f"volume={gain_db}dB,adelay={at_ms}|{at_ms}[{tag}]"
            )
            mix_inputs.append(f"[{tag}]")
            next_idx += 1

    if len(mix_inputs) > 1:
        filter_parts.append(
            "".join(mix_inputs)
            + f"amix=inputs={len(mix_inputs)}:duration=first:normalize=0,alimiter=limit=0.95[pre_master]"
        )
    else:
        filter_parts.append("[vo_mix]alimiter=limit=0.95[pre_master]")

    # Loudness normalization (-14 LUFS broadcast/YouTube target)
    filter_parts.append(
        f"[pre_master]loudnorm=I={target_lufs}:TP=-1.0:LRA=9,atrim=0:{total_dur:.3f}[master]"
    )

    out = Path(out_path).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd += ["-filter_complex", ";".join(filter_parts), "-map", "[master]", "-ar", "48000", "-ac", "2"]

    ext = out.suffix.lower()
    if ext in (".m4a", ".aac"):
        cmd += ["-c:a", "aac", "-b:a", "192k"]
    elif ext == ".mp3":
        cmd += ["-c:a", "libmp3lame", "-b:a", "192k"]
    else:
        cmd += ["-c:a", "pcm_s16le"]

    cmd.append(str(out))
    subprocess.run(cmd, capture_output=True, text=True, check=True)
    print(f"Mastered audio saved: {out} ({total_dur:.2f}s, target {target_lufs} LUFS)")
    return out


def main():
    parser = argparse.ArgumentParser(description="FFmpeg audio mastering with sidechain music ducking and -14 LUFS.")
    parser.add_argument("--vo", required=True, help="Voiceover audio path (.mp3/.wav)")
    parser.add_argument("--out", "-o", required=True, help="Output audio path (.wav/.m4a/.mp3)")
    parser.add_argument("--music", default=None, help="Optional background music track")
    parser.add_argument("--music-db", type=float, default=-16.0, help="Base music level in dB before ducking (default: -16)")
    parser.add_argument("--sfx", default=None, help="Optional JSON SFX cue list [{file, at_ms, gain_db}]")
    parser.add_argument("--lufs", type=float, default=-14.0, help="Target loudness in LUFS (default: -14)")
    parser.add_argument("--tail-pad", type=float, default=0.35, help="Trailing silence pad in seconds (default: 0.35)")
    args = parser.parse_args()

    master_audio(
        vo_path=args.vo,
        out_path=args.out,
        music_path=args.music,
        music_db=args.music_db,
        sfx_json=args.sfx,
        target_lufs=args.lufs,
        tail_pad=args.tail_pad,
    )


if __name__ == "__main__":
    main()
