#!/usr/bin/env python3
"""
Style Cloner — Reverse-engineer 1-3 reference videos from ANY channel/niche
into a reusable `styles/<niche>/STYLE_BIBLE.md` + `refs/` folder.

Uses the workspace's configured Video Analyzer backend (free Gemini 2.5 Flash
by default, or Groq / OpenRouter / Anthropic) + PySceneDetect + faster-whisper.

Usage:
    studio.cmd style-clone --niche zack-d-3d "https://youtube.com/shorts/..."
    studio.cmd style-clone --niche vox-docs ref1.mp4 ref2.mp4
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

from video_analyzer_mcp import analyze_video as av
from video_analyzer_mcp import llm_providers as lp

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent


def _recommend_engine(fingerprints: list[dict]) -> str:
    """Route a niche to the lightest rendering engine that delivers studio quality."""
    rendering = " ".join(fp.get("rendering_class", "") for fp in fingerprints).lower()
    if "photoreal 3d" in rendering:
        return "Engine B — Cloud GPU Blender (Kaggle 2xT4 / Colab T4 Cycles OptiX)"
    if "stylized 3d" in rendering:
        return "Engine A (Three.js + Remotion local) or Engine B (Cloud GPU Blender for complex cutaways/humans)"
    if any(k in rendering for k in ("flat 2d", "line art", "mixed media", "textured 2d")):
        return "Engine A (Remotion + Canvas/Three.js local) + Engine C (Still-to-Film depth parallax)"
    return "Engine A (Remotion + Three.js local) or Engine C (Still-to-Film)"


def _synthesize_style_bible(niche: str, summaries: list[dict], contact_sheets: list[str]) -> str:
    """Ask the active Vision/LLM backend to synthesize a 1:1 reusable STYLE_BIBLE.md."""
    provider = lp.detect_provider()
    engine_rec = _recommend_engine([s["fingerprint"] for s in summaries])

    compact = json.dumps(summaries, indent=2, ensure_ascii=False)[:18000]
    prompt = f"""You are a senior Creative Director & Technical Pipeline Architect.
Reverse-engineer these analyzed reference video(s) for the niche/style "{niche}" into a
complete, reusable `STYLE_BIBLE.md` that an AI coding agent can follow to recreate this
exact style 1:1 on brand-new original topics (copyright-safe — no original creator logos
or copied scripts).

Recommended Render Engine (given low-VRAM local laptop + free Kaggle/Colab T4 GPU):
{engine_rec}

Analyzed Reference Data (JSON):
{compact}

Write clean Markdown with EXACTLY these sections:
# Style Bible: {niche}

## 1. Visual Identity & Art Direction
- Medium, color palette (exact hex approximations), lighting mood, textures/shaders, typography & caption placement.

## 2. Shot Classification & Render Engine Routing
- Classify what percentage of shots are Code/3D, Photoreal CG, Motion Graphics/2D, or Still-to-Film.
- Specify which engine to use (Engine A: Local Three.js + Remotion | Engine B: Cloud GPU Blender Cycles on Kaggle/Colab | Engine C: Still-to-Film Parallax) and why.

## 3. Pacing, Hook & Editing Rhythm
- Exact numbers from references: average shot length, cuts/min, first-3-second hook structure, words-per-minute target, transition rules.

## 4. Camera & Cinematography Language
- Dominant shot sizes, camera moves (push-in, whip-pan, cutaway, handheld micro-shake), framing rules.

## 5. Script & Narrative Formula
- Beat-by-beat narrative template, tone/voice style, hook -> tension -> payoff pattern.

## 6. Audio, Voiceover & Sound Design Blueprint
- Voice tone/pacing (for Edge-TTS / ElevenLabs), SFX frequency & types, background music bed & ducking style.

## 7. Free Asset & Procedural Build Checklist
- Exact CC0 / free asset sources needed (Poly Haven HDRIs, ambientCG PBRs, Mixamo rigged humans, Sketchfab GLBs, Freesound SFX) so nothing is modeled from scratch unnecessarily.

## 8. 10-Second Demo & Visual Critique Checklist
- 6 concrete pass/fail checks the Visual Critique Agent must verify on a 10-15s demo render before approving full production.

Be hyper-specific, quantitative, and directly grounded in the reference data above."""

    if not provider or provider == "none":
        return (
            f"# Style Bible: {niche} (Offline Draft)\n\n"
            f"**Recommended Engine:** {engine_rec}\n\n"
            f"## Raw Reference Analysis\n\n```json\n{compact}\n```\n"
        )

    first_sheet = contact_sheets[0] if contact_sheets and os.path.exists(contact_sheets[0]) else None
    return lp.generate_text(
        prompt,
        max_tokens=4096,
        image_path=first_sheet,
        claude_text_fn=av._claude_text,
    )


def clone_style(
    niche: str,
    inputs: list[str],
    styles_root: Path,
    interval: float | None = None,
    max_frames: int = 24,
    cookies_file: str | None = None,
    verbose: bool = True,
) -> Path:
    lp.load_dotenv_files()
    slug = av.sanitize_filename(niche).lower().replace(" ", "-")
    style_dir = styles_root / slug
    refs_dir = style_dir / "refs"
    refs_dir.mkdir(parents=True, exist_ok=True)

    summaries = []
    contact_sheets = []

    for idx, src in enumerate(inputs, start=1):
        ref_tag = f"ref_{idx:02d}"
        ref_frames_dir = refs_dir / f"{ref_tag}_frames"
        ref_frames_dir.mkdir(parents=True, exist_ok=True)

        if verbose:
            print(f"\n[{idx}/{len(inputs)}] Analyzing reference: {src}")

        with tempfile.TemporaryDirectory(dir=os.environ.get("TEMP")) as tmp_dir:
            if av.is_url(src):
                video_path, title = av.download_video(src, tmp_dir, cookies_file=cookies_file, verbose=verbose)
            else:
                video_path = src
                title = av.get_video_title(src)

            result = av.analyze_video_file(
                video_path,
                title,
                str(ref_frames_dir),
                interval=interval,
                max_frames=max_frames,
                verbose=verbose,
            )

        sheet_path = refs_dir / f"{ref_tag}_contact_sheet.jpg"
        av.make_contact_sheet(result.shots, str(sheet_path))
        if sheet_path.exists():
            contact_sheets.append(str(sheet_path))

        summary = {
            "ref": ref_tag,
            "source": src,
            "title": result.metadata.title,
            "duration_seconds": round(result.metadata.duration, 1),
            "aspect_ratio": result.metadata.aspect_ratio,
            "orientation": result.metadata.orientation,
            "reading_level": result.metadata.reading_level,
            "story_structure": result.metadata.story_structure,
            "key_details": result.metadata.key_details,
            "pacing": result.pacing,
            "fingerprint": {k: v for k, v in result.visual_style.items() if not k.startswith("legacy_")},
            "sample_shots": [
                {
                    "shot": s.number,
                    "time": s.timestamp_str,
                    "visual": s.visual_description,
                    "on_screen_text": s.on_screen_text,
                    "dialogue": s.dialogue,
                }
                for s in result.shots[:20]
            ],
        }
        summaries.append(summary)

        # Save per-reference markdown breakdown too
        md = av.generate_markdown_output(
            result.shots, result.metadata, str(ref_frames_dir), result.visual_style, result.pacing
        )
        (refs_dir / f"{ref_tag}_breakdown.md").write_text(md, encoding="utf-8")

    (refs_dir / "analysis_bundle.json").write_text(
        json.dumps(summaries, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    if verbose:
        print("\nSynthesizing unified STYLE_BIBLE.md...")

    bible_md = _synthesize_style_bible(slug, summaries, contact_sheets)
    bible_path = style_dir / "STYLE_BIBLE.md"
    bible_path.write_text(bible_md, encoding="utf-8")

    if verbose:
        print(f"\nDone! Style Bible created at: {bible_path}")
        print(f"Reference contact sheets & frames saved in: {refs_dir}")

    return bible_path


def main():
    parser = argparse.ArgumentParser(
        description="Reverse-engineer 1-3 reference videos into a reusable STYLE_BIBLE.md for any niche."
    )
    parser.add_argument("--niche", "-n", required=True, help="Short slug for this style/niche (e.g. zack-d-3d, vox-docs)")
    parser.add_argument("inputs", nargs="+", help="1 to 3 reference video URLs or local file paths")
    parser.add_argument("--styles-dir", default=str(WORKSPACE_ROOT / "styles"), help="Root folder for styles/")
    parser.add_argument("--interval", type=float, default=None, help="Fixed interval (seconds) instead of scene detection")
    parser.add_argument("--max-frames", type=int, default=24, help="Max frames sent to Vision API per reference (default: 24)")
    parser.add_argument("--cookies", "-c", default=None, help="Optional cookies.txt for authenticated video sites")
    parser.add_argument("--no-ai", action="store_true", help="Extract frames/transcripts/contact sheets offline without Vision API")
    args = parser.parse_args()

    if args.no_ai:
        os.environ["VIDEO_ANALYZER_PROVIDER"] = "none"

    clone_style(
        niche=args.niche,
        inputs=args.inputs,
        styles_root=Path(args.styles_dir),
        interval=args.interval,
        max_frames=args.max_frames,
        cookies_file=args.cookies,
        verbose=True,
    )


if __name__ == "__main__":
    main()
