# Style Bible: `you-engineered-it` (Stylized-PBR 3D Engineering Explainers)

> Reverse-engineered directly from all 5 reference Shorts (`UfHrEK4oVaw`, `BGn4QKAZBFE`, `iz9LCZ2yiNg`, `spP6pTGS-XI`, `n9QD0mrIZ1M`), inspecting every contact sheet frame-by-frame (`styles/you-engineered-it/refs/ref_01..05_contact_sheet.jpg`) and all 5 full `faster-whisper` transcripts.

---

## 1. Visual Identity & Art Direction

- **Rendering Class:** **Stylized-PBR 3D** (Blender 4.2 Cycles OptiX with `AgX - Punchy` color management) — clean, tactile, glossy hero objects inside a simplified low-poly stylized real-world diorama. Never cluttered photoreal noise; never flat 2D cartoons.
- **Signature Color Palette:**
  - **Sky Gradient (Daylight):** Soft pastel lavender zenith `#9C8EB8` blending smoothly to warm peach-pink horizon `#E6C4BE` (or clean soft sky blue `#8AB6E8`).
  - **Sky (Night Finale Beat):** Deep twilight charcoal `#141418` with subtle stars + neon/headlight pools on asphalt.
  - **Road / Ground:** Crisp dark-charcoal asphalt `#3E3A40` (subtle roughness variation `0.65–0.85` + fine procedural bump) with razor-sharp white `#F4F4F4` / yellow `#F2C12E` lane stripes.
  - **Stylized Background Diorama:** Matte green rolling hills `#5D9B3A`, stacked conical dark-green pine trees `#226B24`, distant soft lavender/snow mountain silhouettes `#D8D4E4`.
  - **Hero Vehicles:** Vibrant glossy clearcoat metallic paint (Cherry Red `#CC1820`, Royal Blue `#1C62B8`, Deep Purple `#6E1EC2`, Emerald Green `#1D9A3E` for comparison/normal cars).
  - **Color-Coded Internal Cutaways:**
    - Translucent X-Ray Shell: `Principled BSDF` Alpha `0.22–0.28`, subtle glass IOR `1.1`, crisp fresnel rim.
    - Structural Metal / Engine Block: Brushed silver-gray `#B8BEC6` (Metallic `0.85`, Roughness `0.32`).
    - Electric Motors / Airflow / Cooling: Emissive/bright cyan `#38D4FF`.
    - Heat / Hydraulic Oil / Exhaust / Warning: Emissive bright orange `#F27121` / crimson `#E53935`.
    - Human Stand-Ins (when needed): Stylized **yellow/black articulated crash-test dummies** (`#F2B705` + `#1E1E22` joints) — instantly readable, zero uncanny valley, fast to animate!
- **Lighting Mood:** Clean directional sunlight (`Sun` lamp, elevation `35°–42°`, warm-white `5600K`, soft angle `1.5°`) casting crisp grounded contact shadows onto asphalt, paired with bright pastel sky fill so dark undersides remain readable.
- **Copyright-Safe Rules & Captions (Workspace Rules):**
  - **Never** copy original creator signage (`"ENGINEER"` storefront logo) — replace with generic/original props (`"24H AUTO"`, `"TEST TRACK"`, etc.).
  - **Captions ONLY:** Lower-center (`x = 540`, `y = 1285` on `1080×1920`), heavy bold white sans-serif (`Arial Black`, ~90px) with thick black outline (`stroke_width = 10–11`), synced word-by-word via `faster-whisper`. No top banners, pointers, or channel logos.

---

## 2. Shot Classification & Render Engine Routing

- **Shot Breakdown Across 5 References:** ~95% full 3D Blender scenes (hero vehicle + environment + animated cutaway props + particle FX), ~5% clean 3D-integrated gauges/dials (physical 3D speedometers, tide clocks, scales inside the scene).
- **Selected Production Engine:** **Engine B — Headless Cloud GPU Blender 4.2.3 LTS (Google Colab T4 `15 GB` VRAM, Cycles OptiX + OpenImageDenoise)**
  - Build & validate scene scripts locally via `D:\Tools\Blender\blender.exe` (fast 1-frame previews).
  - Pack with `.\studio\studio.cmd pack-cloud ...` → render full `1080×1920 @ 30fps` sequences at `48–64` adaptive Cycles OptiX samples on your live Colab T4 notebook (`blender_cloud_render.ipynb`).
  - Final assembly, lower-center word-by-word captions, and `-14 LUFS` audio mastering in **Remotion (`D:\VideoStudio\remotion`) + FFmpeg**.

---

## 3. Pacing, Hook & Editing Rhythm (Quantitative Targets)

| Metric | Reference Range (Refs 1–5) | Target for Our Videos |
|---|---|---|
| **Runtime** | `69.7s – 85.0s` | **`74s – 80s`** (strictly inside `60.5s – 89.5s`) |
| **Word Count** | `250 – 285 words` | **`250 – 275 words`** |
| **Speaking Rate** | `190 – 243 WPM` (median `213 WPM`) | **`205 – 220 WPM`** (`Edge-TTS` `shorts_energetic`, `rate=+10%` to `+12%`) |
| **Speech Coverage** | `99% – 100%` (zero dead air) | **`98% – 100%`** |
| **Shot Count** | `16 – 40 shots` (avg `25`) | **`16 – 22 distinct animated 3D shots`** |
| **Avg Shot Length** | `1.9s – 4.9s` | **`3.2s – 4.5s`** (never a static/spinning filler shot!) |
| **Hook (0.0s – 3.0s)** | `18 – 26 words`, immediate visual absurdity | **Frame 0 is the visual poster** — action starts at `0.0s` |

---

## 4. Camera & Cinematography Language (`shot-director`)

- **Vertical 9:16 Framing:** Keep hero action centered in the middle band (`y = 28%–62%`) so the lower-center caption zone (`y = 67%`) stays 100% unobstructed and the top 20% stays clean.
- **Signature Shot Mix (Alternate Every 3–4s):**
  1. **Low 3/4 Establishing Hero Shot** (`35mm–40mm`, slight push-in or tracking beside moving car on asphalt).
  2. **Side-Profile Driving Tracking Shot** (spinning wheels, scrolling dashed road stripes, rolling pine-tree hills parallax, subtle suspension bounce).
  3. **X-Ray Translucent Cutaway Close-Up** (`50mm–65mm`, camera pushes right into the transparent shell as pistons/gears/motors/fluid spin and glow).
  4. **Literal Metaphor Prop Beat** (tight medium shot on a physical 3D gag: bathroom scale weighing a part, bottle getting smashed, crash-test dummy bolting a wheel, dumpster catching shed weight).
  5. **High-Angle Reveal / Payoff Orbit** (`28mm–35mm`, slight crane-up at climax/finale).
- **Kinetic Feel:** Every driving shot MUST have rotating wheels, moving road markings, subtle chassis suspension bounce, and smooth eased camera motion (no linear robotic slides; no empty turntable spins).

---

## 5. Script & Narrative Formula (The "Chain-Reaction Explainer")

Every top-performing video follows this exact 4-part loop:
1. **0:00–0:03 Impossible Premise Hook:**
   - *"If you [do absurd engineering thing], you get [surprising result]..."* OR *"This [machine] has NO [essential part], and it still [extreme feat]."*
2. **0:03–0:58 Escalating Problem → Fix → Named Concept Chain (6–7 beats):**
   - Beat template: **`"But now [specific physical failure]..."` → `"So you [visual mechanical fix]..."` → `"This is the [short memorable name]."`**
   - Every single line introduces a **new visible 3D prop, cutaway, or particle effect** (sparks, steam, glowing airflow, fluid vortex, flying bolts, rising water, etc.).
3. **0:58–1:10 Climax / Surprising Real-World Stat or Test Run:**
   - Show the completed machine in action (track launch, extreme test, or surprising real-world number).
4. **1:10–1:18 Punchy Closing Mic-Drop:**
   - *"Look at you! You just built [X]. It [wild summary stat], and [funny twist/roast]."*

---

## 6. Audio, Voiceover & Sound Design Blueprint

- **Voiceover:** Free `Edge-TTS` preset `shorts_energetic` (`en-US-AndrewNeural`, `rate=+10%` to `+12%`) — crisp, confident, fast-paced, zero dead air.
- **Background Music Bed:** Subtle, driving electronic/lo-fi bed (`assets/music/tech_upbeat_digital_infinity.mp3` or `lofi_calm_study_chill.mp3`) at `-18 dB` base, **sidechain-ducked** under speech via `studio/master_audio.py`.
- **SFX Density (High Retention):** Every camera cut, prop drop, X-ray transition, engine rev, spark burst, ratchet bolt, and payoff hit gets a punchy SFX cue (`-6 to -9 dB`) from `assets/sfx/` (`whoosh_hit.mp3`, `ratchet_click.wav`, `exhaust_pop_crackle.mp3`, `electric_spark.mp3`, `welding_sparks.mp3`, `hot_metal_sizzle.mp3`, `metal_clatter.mp3`, `magnet_snap.wav`, `switch_click.wav`, `ending_chime.wav`).
- **Master Target:** `-14.0 LUFS`, `48 kHz` stereo AAC `192k` (`+faststart`).

---

## 7. Procedural & Free Asset Strategy (Zero Modeling Bottleneck)

- **Hero Cars & Mechanical Internals:** Build clean, stylized, beveled procedural Blender Python meshes (so every body shell has a built-in **X-ray transparency shader toggle**, separable wheels/suspension/hood/engine/exhaust, and rigged keyframes — 100% self-contained for 1-click Colab cloud zip upload!) OR import CC0/Sketchfab GLBs when a specific iconic silhouette is needed.
- **Environment Modules (Reusable Across All Episodes in This Niche):** Modular asphalt road/track generator, scrolling lane stripes, stylized pine-tree & rolling-hill backdrop, pastel sky shader, and yellow/black crash-test dummy rig.

---

## 8. 15-Second Demo & Visual Critique Checklist (Mandatory Gate)

Before submitting the full 75–80s render to Colab T4 GPU, render a **15-second demo (Opening Hook + Beats 1–3, including at least one X-Ray Cutaway & one Literal Prop Gag)** and verify via `.\studio\studio.cmd critique`:
1. **Frame 0 Poster Check:** Opening frame is bright, sharp, immediately tells the story (never black or blank).
2. **Silhouette & Color Contrast:** Hero object pops cleanly off the dark asphalt and matte-green/pastel background.
3. **X-Ray Readability:** Cutaway shell is cleanly translucent (`~25%` alpha) with bright color-coded internals clearly visible — zero z-fighting or black intersecting meshes.
4. **Physical Motion Check:** Adjacent frames show real wheel spin, part movement, particles, and camera progression (zero static or aimless spinning shots).
5. **Caption Safe Zone:** Lower-center zone (`y = 1285` on `1080×1920`) is uncluttered so bold white captions stay 100% legible.
6. **Lighting & Grounding:** Crisp directional sun shadows ground tires and props onto the asphalt (no floating objects).
