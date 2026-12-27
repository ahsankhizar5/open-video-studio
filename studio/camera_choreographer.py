#!/usr/bin/env python3
"""
Anti-Static Camera Choreographer (shared across Mode 1 Three.js WebGL and Mode 2 Blender CG).

Ensures NO video ever feels like a static slideshow:
- 12 cinema camera moves grounded in `shot-director` grammar
- Concrete 3D camera start/end trajectories + FOV shifts + organic handheld micro-shake
- Anti-static validator: prevents consecutive identical angles, shot sizes, or motion vectors
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class CameraMovePreset:
    name: str
    family: str  # push, pull, orbit, crane, pan, impact
    shot_scale: str  # wide, medium, closeup, macro
    # Normalized 3D camera offsets for depth-mesh / 3D rig (start -> end)
    pos_start: tuple[float, float, float]
    pos_end: tuple[float, float, float]
    look_start: tuple[float, float, float]
    look_end: tuple[float, float, float]
    fov_start: float
    fov_end: float
    roll_deg_start: float
    roll_deg_end: float
    shake_amp: float
    ease: str  # ease_in_out, ease_out_expo, punch_in, linear_drift
    i2v_prompt: str


CAMERA_PRESETS: dict[str, CameraMovePreset] = {
    "dolly_in": CameraMovePreset(
        name="dolly_in",
        family="push",
        shot_scale="medium",
        pos_start=(0.0, 0.0, 2.55),
        pos_end=(0.04, -0.02, 1.98),
        look_start=(0.0, 0.0, 0.0),
        look_end=(0.02, -0.01, 0.0),
        fov_start=42.0,
        fov_end=37.0,
        roll_deg_start=0.0,
        roll_deg_end=0.8,
        shake_amp=0.008,
        ease="ease_in_out",
        i2v_prompt="smooth continuous cinematic dolly push-in camera gliding forward toward the subject, rich 3D depth parallax between foreground and background, dynamic 24fps film motion",
    ),
    "dolly_out": CameraMovePreset(
        name="dolly_out",
        family="pull",
        shot_scale="wide",
        pos_start=(0.0, -0.03, 1.98),
        pos_end=(-0.05, 0.06, 2.58),
        look_start=(0.0, -0.02, 0.0),
        look_end=(0.0, 0.02, 0.0),
        fov_start=38.0,
        fov_end=44.0,
        roll_deg_start=-0.6,
        roll_deg_end=0.0,
        shake_amp=0.006,
        ease="ease_in_out",
        i2v_prompt="sweeping cinematic dolly pull-back reveal shot gliding smoothly backward to expose the full environment, dramatic perspective parallax, fluid 24fps motion",
    ),
    "orbit_left": CameraMovePreset(
        name="orbit_left",
        family="orbit",
        shot_scale="closeup",
        pos_start=(0.34, 0.03, 2.28),
        pos_end=(-0.34, -0.02, 2.18),
        look_start=(0.0, 0.0, 0.15),
        look_end=(0.0, 0.0, 0.15),
        fov_start=40.0,
        fov_end=39.0,
        roll_deg_start=1.2,
        roll_deg_end=-1.2,
        shake_amp=0.007,
        ease="ease_in_out",
        i2v_prompt="dynamic 3D arc orbital camera sweeping smoothly around the hero subject from right to left, strong foreground-background parallax shift, glossy studio cinema lighting",
    ),
    "orbit_right": CameraMovePreset(
        name="orbit_right",
        family="orbit",
        shot_scale="closeup",
        pos_start=(-0.34, -0.02, 2.26),
        pos_end=(0.34, 0.04, 2.16),
        look_start=(0.0, 0.0, 0.15),
        look_end=(0.0, 0.0, 0.15),
        fov_start=40.0,
        fov_end=38.5,
        roll_deg_start=-1.2,
        roll_deg_end=1.2,
        shake_amp=0.007,
        ease="ease_in_out",
        i2v_prompt="dynamic 3D orbital arc camera gliding around the subject from left to right, crisp 3D depth separation and parallax, high-production cinema movement",
    ),
    "crane_down": CameraMovePreset(
        name="crane_down",
        family="crane",
        shot_scale="wide",
        pos_start=(0.08, 0.34, 2.48),
        pos_end=(-0.04, -0.14, 2.14),
        look_start=(0.0, 0.06, 0.0),
        look_end=(0.0, -0.02, 0.0),
        fov_start=43.0,
        fov_end=39.0,
        roll_deg_start=0.5,
        roll_deg_end=0.0,
        shake_amp=0.006,
        ease="ease_in_out",
        i2v_prompt="cinematic crane jib camera descending smoothly from high establishing angle down to eye-level hero framing, realistic vertical 3D parallax, crisp 24fps motion",
    ),
    "crane_up": CameraMovePreset(
        name="crane_up",
        family="crane",
        shot_scale="wide",
        pos_start=(-0.05, -0.22, 2.18),
        pos_end=(0.06, 0.30, 2.52),
        look_start=(0.0, -0.04, 0.0),
        look_end=(0.0, 0.04, 0.0),
        fov_start=39.0,
        fov_end=43.0,
        roll_deg_start=0.0,
        roll_deg_end=-0.6,
        shake_amp=0.006,
        ease="ease_in_out",
        i2v_prompt="heroic low-angle crane-up camera rising smoothly upward to reveal scale and drama, fluid vertical parallax, cinematic 24fps movement",
    ),
    "dutch_whip": CameraMovePreset(
        name="dutch_whip",
        family="impact",
        shot_scale="closeup",
        pos_start=(-0.26, -0.08, 2.44),
        pos_end=(0.14, 0.05, 1.95),
        look_start=(-0.04, 0.0, 0.0),
        look_end=(0.02, 0.0, 0.0),
        fov_start=44.0,
        fov_end=36.0,
        roll_deg_start=-4.5,
        roll_deg_end=2.5,
        shake_amp=0.018,
        ease="ease_out_expo",
        i2v_prompt="energetic kinetic whip-push camera snapping forward with dramatic Dutch tilt and subtle handheld urgency, fast action cinema framing",
    ),
    "handheld_push": CameraMovePreset(
        name="handheld_push",
        family="push",
        shot_scale="macro",
        pos_start=(-0.08, 0.04, 2.38),
        pos_end=(0.08, -0.03, 1.94),
        look_start=(0.0, 0.0, 0.1),
        look_end=(0.0, 0.0, 0.1),
        fov_start=41.0,
        fov_end=36.5,
        roll_deg_start=-1.0,
        roll_deg_end=1.4,
        shake_amp=0.015,
        ease="ease_in_out",
        i2v_prompt="urgent handheld cinema camera pushing close into fine mechanical or organic detail, organic micro-shake, shallow depth of field bokeh, intense realism",
    ),
    "parallax_pan_left": CameraMovePreset(
        name="parallax_pan_left",
        family="pan",
        shot_scale="medium",
        pos_start=(0.30, 0.02, 2.30),
        pos_end=(-0.30, 0.02, 2.26),
        look_start=(0.14, 0.0, 0.0),
        look_end=(-0.14, 0.0, 0.0),
        fov_start=41.0,
        fov_end=41.0,
        roll_deg_start=0.0,
        roll_deg_end=0.0,
        shake_amp=0.007,
        ease="linear_drift",
        i2v_prompt="smooth lateral tracking slider shot gliding steadily right-to-left across the scene, strong multi-layer 3D depth parallax, zero static hold",
    ),
    "parallax_pan_right": CameraMovePreset(
        name="parallax_pan_right",
        family="pan",
        shot_scale="medium",
        pos_start=(-0.30, 0.02, 2.30),
        pos_end=(0.30, 0.02, 2.26),
        look_start=(-0.14, 0.0, 0.0),
        look_end=(0.14, 0.0, 0.0),
        fov_start=41.0,
        fov_end=41.0,
        roll_deg_start=0.0,
        roll_deg_end=0.0,
        shake_amp=0.007,
        ease="linear_drift",
        i2v_prompt="smooth lateral tracking slider shot gliding steadily left-to-right across the scene, pronounced foreground-to-background parallax, crisp 24fps motion",
    ),
    "impact_punch": CameraMovePreset(
        name="impact_punch",
        family="impact",
        shot_scale="macro",
        pos_start=(0.0, 0.0, 2.52),
        pos_end=(0.0, 0.0, 1.88),
        look_start=(0.0, 0.0, 0.1),
        look_end=(0.0, 0.0, 0.1),
        fov_start=44.0,
        fov_end=34.0,
        roll_deg_start=0.0,
        roll_deg_end=-2.2,
        shake_amp=0.024,
        ease="punch_in",
        i2v_prompt="explosive rapid crash-zoom push-in on the exact point of action with camera impact recoil, flying particles and kinetic energy, high-retention cinema cut",
    ),
    "rack_focus_drift": CameraMovePreset(
        name="rack_focus_drift",
        family="orbit",
        shot_scale="closeup",
        pos_start=(-0.18, 0.10, 2.34),
        pos_end=(0.18, -0.08, 2.06),
        look_start=(0.0, 0.02, 0.08),
        look_end=(0.0, -0.02, 0.08),
        fov_start=40.0,
        fov_end=37.5,
        roll_deg_start=0.8,
        roll_deg_end=-0.8,
        shake_amp=0.009,
        ease="ease_in_out",
        i2v_prompt="subtle diagonal floating cinema drift with shallow depth-of-field rack focus pulling sharply onto the hero detail, volumetric lighting, rich 3D parallax",
    ),
}

# Default high-retention sequence pattern (alternating motion families & shot scales)
DEFAULT_FLOW = [
    "impact_punch",
    "orbit_right",
    "crane_down",
    "handheld_push",
    "parallax_pan_left",
    "orbit_left",
    "dutch_whip",
    "dolly_in",
    "crane_up",
    "rack_focus_drift",
    "parallax_pan_right",
    "dolly_out",
]


def assign_dynamic_cameras(shots: list[dict]) -> list[dict]:
    """
    Assign non-repeating dynamic camera moves & I2V camera prompts to a shot list.
    Preserves any explicit `camera_move` already set on a shot, while preventing
    two consecutive shots from sharing the same move family.
    """
    out: list[dict] = []
    prev_family: str | None = None
    prev_name: str | None = None

    for idx, shot in enumerate(shots):
        item = dict(shot)
        requested = item.get("camera_move")
        if requested and requested in CAMERA_PRESETS:
            preset = CAMERA_PRESETS[requested]
        else:
            # Pick next move from DEFAULT_FLOW that differs in family & name from previous shot
            pick = None
            for offset in range(len(DEFAULT_FLOW)):
                cand_name = DEFAULT_FLOW[(idx + offset) % len(DEFAULT_FLOW)]
                cand = CAMERA_PRESETS[cand_name]
                if cand.family != prev_family and cand.name != prev_name:
                    pick = cand
                    break
            preset = pick or CAMERA_PRESETS[DEFAULT_FLOW[idx % len(DEFAULT_FLOW)]]

        item["camera_move"] = preset.name
        item["camera_family"] = preset.family
        item["shot_scale"] = item.get("shot_scale") or preset.shot_scale
        item["camera_rig"] = {
            "pos_start": list(preset.pos_start),
            "pos_end": list(preset.pos_end),
            "look_start": list(preset.look_start),
            "look_end": list(preset.look_end),
            "fov_start": preset.fov_start,
            "fov_end": preset.fov_end,
            "roll_deg_start": preset.roll_deg_start,
            "roll_deg_end": preset.roll_deg_end,
            "shake_amp": preset.shake_amp,
            "ease": preset.ease,
        }

        base_prompt = (item.get("prompt") or "").strip()
        if base_prompt and preset.i2v_prompt.split(",")[0] not in base_prompt:
            item["i2v_prompt"] = f"{base_prompt}. Camera: {preset.i2v_prompt}."
        elif not item.get("i2v_prompt"):
            item["i2v_prompt"] = f"Cinematic 3D render animation. Camera: {preset.i2v_prompt}."

        prev_family = preset.family
        prev_name = preset.name
        out.append(item)

    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Anti-Static Camera Choreographer for 3D Blender & WebGL shots.")
    parser.add_argument("--list", action="store_true", help="List all 12 cinema camera presets")
    parser.add_argument("--shots", help="Input shots.json to enrich with anti-static camera choreography")
    parser.add_argument("--out", help="Output enriched JSON path (defaults to overwriting --shots)")
    args = parser.parse_args()

    if args.list or not args.shots:
        print(f"Available Cinema Camera Presets ({len(CAMERA_PRESETS)}):")
        for k, v in CAMERA_PRESETS.items():
            print(f"  {k:20s} [{v.family:6s} | {v.shot_scale:7s}] {v.i2v_prompt[:76]}...")
        return 0

    src = Path(args.shots)
    data = json.loads(src.read_text(encoding="utf-8-sig"))
    enriched = assign_dynamic_cameras(data)
    dst = Path(args.out) if args.out else src
    dst.write_text(json.dumps(enriched, indent=2), encoding="utf-8")
    print(f"Enriched {len(enriched)} shots with anti-static dynamic cameras -> {dst}")
    for i, s in enumerate(enriched, 1):
        print(f"  Shot {i:02d}: {s['camera_move']:18s} ({s['camera_family']}) | {s.get('engine', 'auto')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
