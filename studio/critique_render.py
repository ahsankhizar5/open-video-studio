#!/usr/bin/env python3
"""
Visual Critique Agent — Inspect a 10-15s demo render (or full video) frame-by-frame
against a target STYLE_BIBLE.md and return concrete PASS/FAIL feedback + fixes
BEFORE burning time on a full render.

Uses local FFmpeg to build a timestamped keyframe contact sheet, then audits it
with your configured free Vision model (Gemini 2.5 Flash / Groq / OpenRouter).

Usage:
    studio.cmd critique demo.mp4 --style styles/zack-d-3d/STYLE_BIBLE.md
    studio.cmd critique demo.mp4 --interval 1.5 --out critique_report.md
"""

from __future__ import annotations

import argparse
import os
import tempfile
from pathlib import Path

from video_analyzer_mcp import analyze_video as av
from video_analyzer_mcp import llm_providers as lp


def critique_video(
    video_path: str,
    style_bible_path: str | None = None,
    interval: float = 1.5,
    out_report: str | None = None,
    save_sheet: str | None = None,
) -> tuple[str, str]:
    lp.load_dotenv_files()

    if not os.path.isfile(video_path):
        raise FileNotFoundError(f"Video not found: {video_path}")

    duration = av.get_video_duration(video_path)
    width, height, orientation = av.get_video_dimensions(video_path)

    style_context = ""
    if style_bible_path and os.path.isfile(style_bible_path):
        style_context = Path(style_bible_path).read_text(encoding="utf-8")[:6000]

    with tempfile.TemporaryDirectory(dir=os.environ.get("TEMP")) as tmp_dir:
        frames_dir = os.path.join(tmp_dir, "frames")
        os.makedirs(frames_dir, exist_ok=True)
        frames = av.extract_frames_at_interval(video_path, frames_dir, interval, verbose=False)
        shots = av.create_shots_from_interval(frames, duration, interval)

        sheet_dest = save_sheet or str(Path(video_path).with_suffix(".critique_sheet.jpg"))
        av.make_contact_sheet(shots, sheet_dest, columns=4, thumb_width=360, max_shots=32)

        style_block = (
            f"Target Style Bible:\n{style_context}"
            if style_context
            else "No Style Bible provided — judge against high-retention YouTube Shorts / cinematic 3D quality standards."
        )

        prompt = f"""You are a strict Visual QA & Film Critique Agent reviewing a rendered demo video.

Video Metadata:
- File: {Path(video_path).name}
- Duration: {duration:.1f}s
- Resolution: {width}x{height} ({orientation})
- Frames shown: {len(shots)} frames sampled every {interval}s (labeled #1, #2, ... with timestamps).

{style_block}

Inspect the attached contact sheet carefully and return Markdown with:

## Verdict: PASS or NEEDS_FIXES (Score: X/10)

## 1. Visual & Geometry Bugs
- Check for clipping/intersecting meshes, floating objects, empty/black frames, broken textures, stiff/T-pose characters, or unreadable text. Cite exact frame numbers (#1, #4, etc.).

## 2. Style & Lighting Match
- Compare colors, contrast, camera framing, and depth against the Style Bible (or pro standard).

## 3. Motion, Pacing & Framing
- Do adjacent frames show meaningful visual progression, or are shots static/repetitive? Are captions cleanly positioned (lower-center, high contrast, no overlap)?

## 4. Exact Actionable Code / Scene Fixes (Prioritized)
- Give 3-6 specific, concrete engineering fixes to apply before running the full render.

Be ruthlessly honest and specific to the visible frames."""

        provider = lp.detect_provider()
        if not provider or provider == "none":
            report = (
                f"# Visual Critique Sheet Generated (Offline)\n\n"
                f"- Contact sheet saved to: `{sheet_dest}`\n"
                f"- Frames sampled: {len(shots)} (every {interval}s)\n"
                f"- Open the contact sheet in Antigravity chat or set `GEMINI_API_KEY` to run automated QA.\n"
            )
        else:
            report = lp.generate_text(
                prompt,
                max_tokens=2048,
                image_path=sheet_dest,
                claude_text_fn=av._claude_text,
            )

    if out_report:
        Path(out_report).write_text(report, encoding="utf-8")

    return report, sheet_dest


def main():
    parser = argparse.ArgumentParser(description="Visual Critique Agent for rendered demo videos.")
    parser.add_argument("video", help="Path to the rendered demo/final MP4 video")
    parser.add_argument("--style", "-s", default=None, help="Path to target STYLE_BIBLE.md")
    parser.add_argument("--interval", "-i", type=float, default=1.5, help="Sample frame interval in seconds (default: 1.5)")
    parser.add_argument("--out", "-o", default=None, help="Optional Markdown path to save the critique report")
    parser.add_argument("--sheet", default=None, help="Optional output path for the generated contact sheet JPG")
    args = parser.parse_args()

    report, sheet = critique_video(
        args.video,
        style_bible_path=args.style,
        interval=args.interval,
        out_report=args.out,
        save_sheet=args.sheet,
    )
    print(f"Contact sheet: {sheet}\n")
    print(report)


if __name__ == "__main__":
    main()
