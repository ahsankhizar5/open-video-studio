#!/usr/bin/env python3
"""
Mode 1 Local 3D Code / WebGL Renderer (`Three.js + Remotion + Playwright D3D11 GPU`).

Drives any pre-built Remotion bundle (`npx remotion bundle src/index.ts --out-dir <bundle_dir>`)
deterministically in a single persistent Chromium WebGL2 tab via `window.remotion_setFrame()`:
  - Loads `.glb` models & textures ONCE (zero per-frame browser reload overhead)
  - Unlocks hardware Direct3D 11 ANGLE WebGL2 (`--gl d3d11`, ~0.35-0.50s/frame on AMD Radeon HD 7570M)
    with automatic `--gl swiftshader` fallback
  - `--mode qa`: Captures 6 keyframe stills across the composition + builds 3x2 QA contact sheet
  - `--mode render`: Streams all frames straight into FFmpeg H.264 CRF 15 (+ optional -14 LUFS audio)
"""

from __future__ import annotations

import argparse
import functools
import http.server
import socketserver
import subprocess
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def get_ffmpeg_exe() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return str(ROOT / "renderer" / "ffmpeg.cmd")


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_bundle_server(bundle_dir: Path):
    handler = functools.partial(QuietHandler, directory=str(bundle_dir))
    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, port


def open_remotion_page(
    p,
    port: int,
    composition: str,
    total_frames: int,
    fps: int,
    width: int,
    height: int,
    gl_backend: str = "d3d11",
):
    if gl_backend == "d3d11":
        gl_args = ["--use-gl=angle", "--use-angle=d3d11", "--ignore-gpu-blocklist"]
    else:
        gl_args = [
            "--use-gl=angle",
            "--use-angle=swiftshader",
            "--enable-unsafe-swiftshader",
            "--ignore-gpu-blocklist",
        ]

    browser = p.chromium.launch(
        executable_path=CHROME_EXE,
        headless=True,
        args=gl_args + [
            "--disable-gpu-sandbox",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--autoplay-policy=no-user-gesture-required",
        ],
    )
    context = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=1)
    page = context.new_page()

    console_errors: list[str] = []
    page.on("pageerror", lambda err: console_errors.append(f"PAGEERROR: {err}"))
    page.on(
        "console",
        lambda msg: console_errors.append(f"CONSOLE_{msg.type.upper()}: {msg.text}")
        if msg.type == "error"
        else None,
    )

    page.add_init_script(
        f"""
        window.remotion_puppeteerTimeout = 60000;
        window.remotion_inputProps = "{{}}";
        window.remotion_initialFrame = 0;
        window.remotion_attempt = 1;
        window.remotion_proxyPort = {port};
        window.remotion_audioEnabled = false;
        window.remotion_videoEnabled = true;
        window.remotion_logLevel = "warn";
        window.process = window.process || {{ env: {{ NODE_ENV: "production" }} }};
        """
    )

    page.goto(f"http://127.0.0.1:{port}/index.html", wait_until="networkidle", timeout=60000)
    page.wait_for_function("() => typeof window.remotion_setBundleMode === 'function'", timeout=60000)
    page.evaluate(
        """(cfg) => {
            window.remotion_setBundleMode({
                type: 'composition',
                compositionName: cfg.composition,
                serializedResolvedPropsWithSchema: '{}',
                compositionDurationInFrames: cfg.totalFrames,
                compositionFps: cfg.fps,
                compositionHeight: cfg.height,
                compositionWidth: cfg.width,
                compositionDefaultCodec: null,
                compositionDefaultOutName: null,
            });
        }""",
        {
            "composition": composition,
            "totalFrames": total_frames,
            "fps": fps,
            "width": width,
            "height": height,
        },
    )
    page.wait_for_function("() => window.remotion_renderReady === true", timeout=60000)
    return browser, page, console_errors


def seek_frame(page, composition: str, frame: int):
    page.evaluate(f"window.remotion_setFrame({frame}, {composition!r}, 1)")
    page.wait_for_function("() => window.remotion_renderReady === true", timeout=60000)
    page.evaluate("() => new Promise(r => requestAnimationFrame(r))")


def run_qa(
    bundle_dir: Path,
    composition: str,
    total_frames: int,
    fps: int,
    width: int,
    height: int,
    out_dir: Path,
    gl_backend: str = "d3d11",
    frames_csv: str | None = None,
) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    if frames_csv:
        qa_frames = [int(x.strip()) for x in frames_csv.split(",") if x.strip()]
    else:
        qa_frames = [int(round(total_frames * q)) for q in (0.06, 0.22, 0.38, 0.56, 0.74, 0.90)]

    httpd, port = start_bundle_server(bundle_dir)
    try:
        with sync_playwright() as p:
            t_boot = time.time()
            browser, page, errors = open_remotion_page(
                p, port, composition, total_frames, fps, width, height, gl_backend=gl_backend
            )
            renderer = page.evaluate("""() => {
                const c = document.createElement('canvas');
                const gl = c.getContext('webgl2') || c.getContext('webgl');
                if (!gl) return 'NO_GL';
                const dbg = gl.getExtension('WEBGL_debug_renderer_info');
                return dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
            }""")
            print(f"Booted ({gl_backend} -> {renderer}) in {time.time() - t_boot:.2f}s", flush=True)

            seek_frame(page, composition, 0)
            still_paths: list[Path] = []
            for idx, f in enumerate(qa_frames, 1):
                t0 = time.time()
                seek_frame(page, composition, f)
                jpg = out_dir / f"qa_shot_{idx:02d}.jpg"
                page.screenshot(path=str(jpg), type="jpeg", quality=94)
                still_paths.append(jpg)
                print(f"  Shot {idx:02d} (f={f:4d}) in {time.time() - t0:.2f}s -> {jpg.name}", flush=True)

            print(f"BROWSER_ERRORS: {len(errors)}", flush=True)
            if errors:
                print("\n".join(errors[:10]), flush=True)
            browser.close()

        qa_sheet = out_dir / "qa_contact_sheet.jpg"
        if len(still_paths) == 6:
            ff = get_ffmpeg_exe()
            cmd = [ff, "-y"]
            for sp in still_paths:
                cmd.extend(["-i", str(sp)])
            cmd.extend([
                "-filter_complex",
                "[0:v]scale=360:-1[a];[1:v]scale=360:-1[b];[2:v]scale=360:-1[c];"
                "[3:v]scale=360:-1[d];[4:v]scale=360:-1[e];[5:v]scale=360:-1[f];"
                "[a][b][c]hstack=inputs=3[top];[d][e][f]hstack=inputs=3[bot];[top][bot]vstack=inputs=2",
                "-q:v", "3", str(qa_sheet),
            ])
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"QA contact sheet ready -> {qa_sheet}", flush=True)
        return qa_sheet
    finally:
        httpd.shutdown()


def run_render(
    bundle_dir: Path,
    composition: str,
    total_frames: int,
    fps: int,
    width: int,
    height: int,
    out_mp4: Path,
    audio_path: Path | None = None,
    gl_backend: str = "d3d11",
) -> Path:
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    ff_exe = get_ffmpeg_exe()
    err_log = out_mp4.with_suffix(".ffmpeg.log")

    cmd = [
        ff_exe, "-y",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(fps), "-i", "pipe:0",
    ]
    if audio_path and audio_path.is_file():
        cmd.extend(["-i", str(audio_path), "-shortest"])
    cmd.extend([
        "-vf", "eq=contrast=1.04:saturation=1.07:brightness=0.01,unsharp=5:5:0.35:5:5:0.0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "15",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
    ])
    if audio_path and audio_path.is_file():
        cmd.extend(["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"])
    cmd.append(str(out_mp4))

    httpd, port = start_bundle_server(bundle_dir)
    try:
        with sync_playwright() as p:
            browser, page, _ = open_remotion_page(
                p, port, composition, total_frames, fps, width, height, gl_backend=gl_backend
            )
            seek_frame(page, composition, 0)
            t0 = time.time()
            with open(err_log, "wb") as ef:
                ff = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=ef)
                for f in range(total_frames):
                    seek_frame(page, composition, f)
                    ff.stdin.write(page.screenshot(type="jpeg", quality=94))
                    i = f + 1
                    if i in (1, 10, 30) or i % 60 == 0 or i == total_frames:
                        avg = (time.time() - t0) / i
                        eta = ((total_frames - i) * avg) / 60.0
                        print(f"RENDER {i:4d}/{total_frames} | avg={avg:.2f}s/f | ETA={eta:.1f}m", flush=True)
                ff.stdin.close()
                rc = ff.wait()
            browser.close()

        if rc != 0:
            raise RuntimeError(f"FFmpeg failed rc={rc}:\n{err_log.read_text(errors='replace')[-1500:]}")
        err_log.unlink(missing_ok=True)
        mb = out_mp4.stat().st_size / (1024 * 1024)
        print(f"DONE -> {out_mp4} ({mb:.2f} MB) in {(time.time() - t0) / 60:.1f}m", flush=True)
        return out_mp4
    finally:
        httpd.shutdown()


def main() -> int:
    ap = argparse.ArgumentParser(description="Mode 1 Local WebGL Renderer (Three.js + Remotion + Playwright D3D11).")
    ap.add_argument("bundle_dir", help="Path to pre-built Remotion bundle directory")
    ap.add_argument("--composition", "-c", required=True, help="Remotion composition ID")
    ap.add_argument("--frames", "-n", type=int, required=True, help="Total frame count")
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--height", type=int, default=1920)
    ap.add_argument("--mode", choices=["qa", "render"], default="qa")
    ap.add_argument("--gl", choices=["d3d11", "swiftshader"], default="d3d11")
    ap.add_argument("--audio", default=None, help="Optional mastered -14 LUFS audio WAV/MP3 to mux")
    ap.add_argument("--qa-frames", default=None, help="Optional comma-separated 6 frame indices for --mode qa")
    ap.add_argument("-o", "--out", required=True, help="Output directory (for qa) or output .mp4 path (for render)")
    args = ap.parse_args()

    bundle = Path(args.bundle_dir).resolve()
    if args.mode == "qa":
        run_qa(bundle, args.composition, args.frames, args.fps, args.width, args.height, Path(args.out).resolve(), args.gl, args.qa_frames)
    else:
        run_render(
            bundle, args.composition, args.frames, args.fps, args.width, args.height,
            Path(args.out).resolve(), Path(args.audio).resolve() if args.audio else None, args.gl
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
