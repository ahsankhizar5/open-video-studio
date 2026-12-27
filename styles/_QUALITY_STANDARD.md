# Universal Studio Quality Standard (`_QUALITY_STANDARD.md`)

> **Niche-Agnostic Production Quality Blueprint.**
> Pair this file with any channel-specific `styles/<niche>/STYLE_BIBLE.md`.
> `STYLE_BIBLE.md` controls **what** the niche looks like (palette, subjects, narrative tone); `_QUALITY_STANDARD.md` controls **how expensive and crisp** every frame feels across **all 4 modes** (Mode 1 Local Three.js WebGL, Mode 2 Cloud Blender Cycles, Mode 3 Remotion 2D, Mode 4 AI Keyframe → I2V).

---

## Pillar 1 — Stylized Tactile Realism (Materials & Lighting)
Avoid both flat cartoon shading and noisy hyper-gritty clutter. Aim for **painted high-end miniature / Cinema 4D tactile clarity** that pops instantly on a 6-inch phone screen:
- **Roughness Sweet Spot (`0.25–0.55`):** Never chalk-matte (`1.0`) and rarely mirror-perfect (`0.0`). Give painted/plastic hero parts subtle specular roll-off (`roughness 0.25–0.40`, `clearcoat 0.30–0.80`) contrasted against rougher matte backgrounds (`0.70–0.88`).
- **Subsurface Scattering (`SSS 0.15–0.30`):** Apply to human skin, organic tissue, silicone, translucent plastics, wax, and liquids in Blender Cycles (`blender_mode2_kit.apply_tactile_pbr_preset`).
- **3-Point Studio Rim Lighting:** Always pair a warm directional **Key Light** (`5400K–5800K`) + soft **Fill/Sky** with a crisp **Back Rim Light** (cool cyan `#88D4FF` or warm amber `#FFC488`) so the hero silhouette cleanly separates from the background (`blender_mode2_kit.setup_three_point_rim_lighting`).
- **WebGL Studio Reflections (Mode 1 Three.js):** Always mount `<StudioEnvironment />` (`RoomEnvironment` PMREM map + 3-point rim lights) so metallic and clearcoat WebGL meshes catch smooth studio highlights instead of looking like flat game assets.

## Pillar 2 — Hero Shell + Fresnel Rim X-Ray Cutaway
Every technical, scientific, or storytelling beat gains instant retention when you peel back the surface to reveal the hidden mechanism inside:
- **Never use plain uniform flat transparency** (it looks muddy and washed out).
- **Use a Fresnel Rim Frosted X-Ray Shader:** Transparent interior (`alpha 0.14–0.24`) + bright luminous edge-only Fresnel rim (`#68D8FF` or `#A8E4FF`) so the outer silhouette stays razor-sharp while internal glowing mechanisms pop clearly inside.
  - **Mode 2 Blender:** `blender_mode2_kit.make_fresnel_xray_material()` / `apply_fresnel_xray_toggle()`.
  - **Mode 1 Three.js:** `src/kit/FresnelXrayMaterial.ts` (`applyFresnelXray()`).
  - **Mode 4 AI Keyframes:** Specify `"crystal-clear frosted glass X-ray cutaway with crisp glowing fresnel rim edges revealing gleaming brushed-metal internals"`.

## Pillar 3 — Anti-Static 3–4 Second Visual Pacing
Viewers scroll away if a shot sits static for more than ~3.5 seconds:
- **Shot Cadence:** Target **18–22 distinct visual beats per 75s Short** (average `3.2s–4.5s` per cut), synced directly to `faster-whisper` word timestamps.
- **Continuous Camera Life:** Every shot has purposeful camera movement (`dolly_in`, `orbit_left/right`, `crane_up/down`, `handheld_push`, `dutch_whip`, `impact_punch`) + subtle organic handheld micro-shake. Never repeat the same camera motion family twice in a row (`studio.cmd camera-plan`).
- **Camera Optics (Mode 2 Blender):** Use `35mm–55mm` lenses with real **Depth-of-Field (`f/2.8`, tracked Focus Empty)** and **Cycles Motion Blur (`shutter = 0.35`)**.

## Pillar 4 — Snappy, Weighted Motion Curves
Linear keyframes feel slow and robotic on vertical Shorts:
- **Never use linear easing for reveals, drops, or camera snaps.**
- **Blender (`bpy`):** Call `blender_mode2_kit.set_snappy_ease_out()` (steep Bezier ease-out snap + crisp settle).
- **Three.js / Remotion:** Use `snappyEaseOut()` (`cubic-bezier(0.22, 1, 0.36, 1)`) or `popSpring()` (`damping: 14, stiffness: 180`) from `src/kit/motionCurves.ts`.
- **Human Characters:** Never hand-animate blocky limbs — drop free rigged **Mixamo** (2,500+ free animations) or **Plask** `.glb`/`.fbx` characters via `blender_mode2_kit.import_mixamo_character()` (Mode 2) or `<DeterministicGlbActor />` (Mode 1 Three.js).

## Pillar 5 — Tactile Micro-SFX & Clean Captions
Perceived visual quality is 50% audio & readability:
- **Audio Density:** Layer subtle physical foley on every cut, X-ray transition, mechanical click, whoosh, and impact (`-5 to -9 dB` under VO) + sidechain-ducked bed mastered to **`-14.0 LUFS`**, `48 kHz` stereo AAC `192k`.
- **Captions ONLY (Zero Clutter):** Keep hero action in the middle band (`y = 28%–62%`) and overlay ONLY bold white lower-center word-by-word captions (`y = 1285–1335`, `Arial Black`, thick black stroke, subtle spring-pop). Never add top banners, logos, or watermarks.
