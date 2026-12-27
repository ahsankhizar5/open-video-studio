#!/usr/bin/env python3
"""
Pack a local Blender project (.blend OR procedural .py scene script + assets)
into a self-contained ZIP bundle ready for 1-click upload to Kaggle or Google Colab.

Usage:
    # Pack an existing .blend file (auto-packs textures using local Blender):
    studio.cmd pack-cloud scene.blend --engine CYCLES --samples 64 --fps 30

    # Pack a Blender Python scene builder script + its asset directory:
    studio.cmd pack-cloud build_scene.py --assets-dir assets/ --width 1080 --height 1920 --fps 30
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import tempfile
import zipfile
from pathlib import Path

LOCAL_BLENDER = Path(r"D:\Tools\Blender\blender.exe")
DEFAULT_OUT_DIR = Path(r"D:\VideoStudio\temp")


def pack_blend_resources(blend_path: Path, packed_dest: Path) -> Path:
    """Use local Blender headlessly to pack external textures/HDRIs into a copy of the .blend."""
    if not LOCAL_BLENDER.is_file():
        return blend_path
    py_expr = (
        "import bpy; "
        "bpy.ops.file.pack_all(); "
        f"bpy.ops.wm.save_as_mainfile(filepath={str(packed_dest)!r})"
    )
    res = subprocess.run(
        [str(LOCAL_BLENDER), "-b", str(blend_path), "--python-expr", py_expr],
        capture_output=True,
        text=True,
    )
    if res.returncode == 0 and packed_dest.is_file():
        return packed_dest
    return blend_path


def build_bundle(
    entry_path: Path,
    assets_dir: Path | None,
    out_zip: Path,
    engine: str,
    samples: int,
    width: int,
    height: int,
    fps: int,
    frame_start: int | None,
    frame_end: int | None,
    no_pack_blend: bool,
) -> Path:
    if not entry_path.is_file():
        raise FileNotFoundError(f"Entry file not found: {entry_path}")

    mode = "blend" if entry_path.suffix.lower() == ".blend" else "python"
    config = {
        "mode": mode,
        "entry": entry_path.name,
        "engine": engine.upper(),
        "samples": samples,
        "width": width,
        "height": height,
        "fps": fps,
        "frame_start": frame_start,
        "frame_end": frame_end,
    }

    out_zip.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(dir=str(DEFAULT_OUT_DIR) if DEFAULT_OUT_DIR.exists() else None) as tmp:
        src_entry = entry_path
        if mode == "blend" and not no_pack_blend:
            packed = Path(tmp) / entry_path.name
            src_entry = pack_blend_resources(entry_path, packed)

        with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            zf.writestr("render_config.json", json.dumps(config, indent=2))
            zf.write(src_entry, arcname=entry_path.name)

            # Auto-bundle reusable Blender Mode 2 Cinema Kit if referenced by a Python scene script
            mode2_kit = Path(__file__).resolve().parent.parent / "studio" / "blender_mode2_kit.py"
            if mode == "python" and mode2_kit.is_file():
                try:
                    if "blender_mode2_kit" in src_entry.read_text(encoding="utf-8", errors="ignore"):
                        zf.write(mode2_kit, arcname="blender_mode2_kit.py")
                except Exception:
                    pass

            if assets_dir:
                if not assets_dir.is_dir():
                    raise FileNotFoundError(f"Assets directory not found: {assets_dir}")
                for file_path in assets_dir.rglob("*"):
                    if file_path.is_file():
                        rel = Path("assets") / file_path.relative_to(assets_dir)
                        zf.write(file_path, arcname=rel.as_posix())

    size_mb = out_zip.stat().st_size / (1024 * 1024)
    print(f"Cloud render bundle created: {out_zip} ({size_mb:.2f} MB)")
    print(f"  Mode: {mode} | Entry: {entry_path.name} | Engine: {config['engine']} | {width}x{height} @ {fps}fps")
    print("  Next step: Upload this ZIP to Kaggle Dataset or Google Drive and run cloud-render/blender_cloud_render.ipynb")
    return out_zip


def main():
    parser = argparse.ArgumentParser(description="Package a Blender .blend or .py scene for Kaggle/Colab GPU rendering.")
    parser.add_argument("entry", help="Path to scene.blend or scene_builder.py")
    parser.add_argument("--assets-dir", "-a", default=None, help="Optional folder of GLBs, HDRIs, textures to include")
    parser.add_argument("--out", "-o", default=None, help="Output .zip path (default: D:\\VideoStudio\\temp\\<name>_cloud_bundle.zip)")
    parser.add_argument("--engine", default="CYCLES", choices=["CYCLES", "BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"])
    parser.add_argument("--samples", type=int, default=64, help="Cycles samples (default: 64 with OptiX denoiser)")
    parser.add_argument("--width", type=int, default=1080, help="Render width (default: 1080 for 9:16 Shorts)")
    parser.add_argument("--height", type=int, default=1920, help="Render height (default: 1920 for 9:16 Shorts)")
    parser.add_argument("--fps", type=int, default=30, help="Output video FPS (default: 30)")
    parser.add_argument("--frame-start", type=int, default=None, help="Override start frame")
    parser.add_argument("--frame-end", type=int, default=None, help="Override end frame")
    parser.add_argument("--no-pack-blend", action="store_true", help="Skip running local Blender pack_all on .blend")
    args = parser.parse_args()

    entry = Path(args.entry).resolve()
    out_zip = (
        Path(args.out).resolve()
        if args.out
        else DEFAULT_OUT_DIR / f"{entry.stem}_cloud_bundle.zip"
    )
    assets_dir = Path(args.assets_dir).resolve() if args.assets_dir else None

    build_bundle(
        entry_path=entry,
        assets_dir=assets_dir,
        out_zip=out_zip,
        engine=args.engine,
        samples=args.samples,
        width=args.width,
        height=args.height,
        fps=args.fps,
        frame_start=args.frame_start,
        frame_end=args.frame_end,
        no_pack_blend=args.no_pack_blend,
    )


if __name__ == "__main__":
    main()
