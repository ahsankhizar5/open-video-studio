#!/usr/bin/env python3
"""Unified CLI dispatcher for the Any-Niche Content Creation Studio."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

COMMANDS = {
    "style-clone": ([sys.executable, str(ROOT / "studio" / "style_cloner.py")],
                    "Reverse-engineer 1-3 reference videos into styles/<niche>/STYLE_BIBLE.md"),
    "critique": ([sys.executable, str(ROOT / "studio" / "critique_render.py")],
                 "Visual Critique Agent: audit a 10-15s demo MP4 against its STYLE_BIBLE.md"),
    "tts": ([sys.executable, str(ROOT / "studio" / "tts_edge.py")],
            "Free Edge-TTS neural voiceover (+ optional --sync faster-whisper timestamps)"),
    "master-audio": ([sys.executable, str(ROOT / "studio" / "master_audio.py")],
                     "FFmpeg audio mix: VO + sidechain-ducked music + SFX cues -> -14 LUFS"),
    "pack-cloud": ([sys.executable, str(ROOT / "cloud-render" / "pack_for_cloud.py")],
                   "Package .blend or .py Blender scene into a Kaggle/Colab GPU render zip"),
    "analyze": ([sys.executable, "-m", "video_analyzer_mcp.analyze_video"],
                "Run video-analyzer directly on any YouTube/TikTok/local video"),
}


def print_help() -> None:
    print("Unified Content Creation Studio CLI\n")
    print("Usage: studio\\studio.cmd <command> [options]\n")
    print("Commands:")
    for name, (_, desc) in COMMANDS.items():
        print(f"  {name:14s} {desc}")


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help", "help"):
        print_help()
        return 0

    cmd_name = sys.argv[1].lower()
    if cmd_name not in COMMANDS:
        print(f"Unknown command: {cmd_name}\n")
        print_help()
        return 2

    base_cmd, _ = COMMANDS[cmd_name]
    env = os.environ.copy()
    env.setdefault("PYTHONUTF8", "1")
    return subprocess.run(base_cmd + sys.argv[2:], env=env).returncode


if __name__ == "__main__":
    raise SystemExit(main())
