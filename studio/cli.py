#!/usr/bin/env python3
"""Unified CLI dispatcher for the Any-Niche Content Creation Studio (3-Mode $0 Pipeline)."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SYS_PY = r"C:\Users\ahsan\AppData\Local\Programs\Python\Python311\python.exe"
PLAYWRIGHT_PY = SYS_PY if Path(SYS_PY).is_file() else sys.executable

COMMANDS = {
    "style-clone": ([sys.executable, str(ROOT / "studio" / "style_cloner.py")],
                    "Reverse-engineer 1-3 reference videos into styles/<niche>/STYLE_BIBLE.md"),
    "critique": ([sys.executable, str(ROOT / "studio" / "critique_render.py")],
                 "Visual Critique Agent: audit a 10-15s demo MP4 against its STYLE_BIBLE.md"),
    "tts": ([sys.executable, str(ROOT / "studio" / "tts_edge.py")],
            "Free Edge-TTS neural voiceover (+ optional --sync faster-whisper timestamps)"),
    "master-audio": ([sys.executable, str(ROOT / "studio" / "master_audio.py")],
                     "FFmpeg audio mix: VO + sidechain-ducked music + SFX cues -> -14 LUFS"),
    "camera-plan": ([sys.executable, str(ROOT / "studio" / "camera_choreographer.py")],
                    "Anti-static camera choreographer (12 cinema moves for 3D WebGL & Blender)"),
    "webgl-render": ([PLAYWRIGHT_PY, str(ROOT / "studio" / "webgl_render.py")],
                     "Mode 1: Render Three.js + Remotion bundles locally via Playwright D3D11 GPU"),
    "pack-cloud": ([sys.executable, str(ROOT / "cloud-render" / "pack_for_cloud.py")],
                   "Mode 2: Package Blender (.blend or .py + Mode 2 kit) for Kaggle 2xT4 / Colab"),
    "analyze": ([sys.executable, "-m", "video_analyzer_mcp.analyze_video"],
                "Run video-analyzer directly on any YouTube/TikTok/local video"),
}


def print_help() -> None:
    print("Unified Content Creation Studio CLI (3-Mode $0 Pipeline)\n")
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
