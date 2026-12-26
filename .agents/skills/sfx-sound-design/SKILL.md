---
name: sfx-sound-design
description: High-retention sound design and SFX spotting for short-form 3D engineering videos using ElevenLabs Sound Effects, reusable assets/sfx library, punchy stereo layering, and -14 LUFS mastering.
---

# SFX & Sound Design (Viewer Retention Focused)

Viewers scroll past quiet videos. Every video needs **clear, punchy, audible SFX** layered cleanly under the narration.

## Reusable SFX Library (`c:\Users\ahsan\Downloads\Contant Creation\assets\sfx\`)
Reuse existing clips before spending new ElevenLabs credits! Current library includes:
- `whoosh_hit.mp3` — camera cuts & fast transitions
- `spray_paint.mp3` — painting / clear coat / sanding
- `welding_sparks.mp3` — grinding / cutting / welding
- `metal_clatter.mp3` — parts breaking / dropping / tools
- `bosozoku_rev.mp3` — Japanese coupe / exhaust rev
- `ratchet_click.wav` — bolting / tightening / seats clicking in
- `ending_chime.wav` — satisfying finale payoff

## Mandatory SFX Spotting Density
- **Minimum 1 SFX every 2.5–3.5 seconds** (20–30 crisp cues for a `1:10–1:22` video!).
- Layer 3 types:
  1. **Transition SFX:** Punchy `whoosh_hit` on **every** major shot/camera cut (`gain: 0.35–0.45`).
  2. **Action/Foley SFX:** Exact sound matching the on-screen 3D action — bolt/ratchet clicks, seat thud, spray hiss, glass crack, metal clatter, welder buzz, door slam, engine rev (`gain: 0.45–0.70`, peak-normalized).
  3. **Subtle Ambient Bed:** Very quiet outdoor/garage/highway wind or subtle rhythmic bass bed (`gain: 0.08–0.12`) so there is never dead air between sentences.
- **Mix Rules:** 48 kHz stereo PCM, gentle alternating stereo pan for energy, voiceover always dominant and crisp, final `-14 LUFS` loudness normalization + `-1.0 dB` true-peak limiter.
