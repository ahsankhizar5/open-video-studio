# Open Video Studio (`open-video-studio`) — Design Specification

**Date:** 2026-12-22  
**Status:** Ready for User Approval (Builder-Reviewed)  
**Target Repository:** Public GitHub repository under `ahsankhizar5/open-video-studio` (Apache 2.0), developed in `c:\Users\ahsan\Downloads\Contant Creation\open-video-studio\` to stay cleanly isolated from personal renders in `assets/` and `output/`.  
*(Repo name `open-video-studio` and directory location are builder proposals; user may rename freely.)*

---

## 1. Intent & The Why

Today, producing animated short-form or explainer videos with coding agents requires writing custom one-off Python/HTML/audio scripts for every single video (as seen in the existing `renderer/render_bosozoku.py`, `render_ratrod.py`, and `align_*.py` workflow). Switching models or agents (Antigravity/Neon, Codex/Astra, Claude Code/Fable) also changes behavior unpredictably because workflow logic lives in ad-hoc prompts.

The goal is to build **one permanent, reusable, open-source, model-agnostic agentic video production system** once—and then reuse it repeatedly for any topic or niche. A creator should be able to either:
1. **Paste an inspiration video link or local video file** so the system *watches and understands* it (hooks, pacing, cut rhythm, tone, visual mechanics) and produces a **fresh, original video** with the same spark—never a clone; or
2. **Drop a rough idea** from their mind and have the system develop the script, pick the best visual mode and style automatically, render a **smooth, continuously animated video** (never a stiff slideshow), and **QA-check its own rendered output** before delivery.

---

## 2. Goals, Non-Goals, and Anti-Goals

### Goals
- **Two first-class entry points:** Inspiration Video (`URL` or local `.mp4`) → Original Remix, and Rough Idea (`text brief`) → Full Video.
- **Short-form first (v1 output target <= 120s, both `9:16` vertical and `16:9` landscape):** Optimized for fast single-composition CPU rendering on Windows and dense 32-frame QA coverage (multi-minute chunked scene stitching is deferred to v2).
- **True hybrid video perception ("Eyes"):** Give any coding agent (even image/text-only models like Claude Code/Fable) reliable human-like video understanding via a lean 4-tool MCP server (`FFmpeg` + `PySceneDetect` + `faster-whisper` + pluggable Native Audio-Visual model) used for *both* inspiration dissection and final output QA.
- **Automatic per-scene visual-mode & style routing:** The system analyzes the video/idea and predicts the right visual recipe per scene (kinetic motion graphics, UI/diagrams, stock/AI B-roll plates with kinetic overlays, reusable 3D/WebGL templates, or custom HTML/CSS/GSAP escape-hatch scenes) without forcing the user to guess upfront.
- **Smooth, continuously animated output (Anti-Slideshow by construction):** Built on **HyperFrames** (`heygen-com/hyperframes`, Apache 2.0) with strict pre-render motion rules, offline rendering sandbox, and bundled fonts.
- **Audio-anchored timing:** Voiceover + word-level timestamps + music beats lock scene durations before animation code is written (while allowing explicit visual-first beats for silent gags/reveals).
- **Bounded self-QA loop:** Fast deterministic checks + Eyes visual inspection on a low-res proxy before full-HD render, hard-capped at **2 repair rounds** so costs and runtime never spiral.
- **Clean public open-source repo:** Apache-2.0 licensed, Windows-hardened, well-tested via TDD, and usable across Antigravity, Claude Code, and Codex.

### Non-Goals (Explicitly Out of Scope for v1)
- Multi-minute explainers (`3–15+ min` output) requiring per-scene chunked rendering, render caching, and FFmpeg segment stitching (deferred to v2; `eyes-mcp` *can* still analyze long inspiration inputs via pass-by-reference).
- Building a web GUI editor or SaaS dashboard (CLI + MCP + HyperFrames' built-in live `preview` server is sufficient).
- Supporting Remotion alongside HyperFrames in v1 (one deterministic composition renderer avoids duplicated skills, React build overhead, and Remotion's commercial license threshold).
- Auto-generating arbitrary raw Three.js 3D scenes from scratch via LLM (3D is supported *only* through tested, parameterized HyperFrames 3D template components with procedural geometry or user `.glb` models).
- Multi-video corpus search engines like TwelveLabs (unnecessary for single-video production; can be added later as an optional provider).
- Automatic social-media publishing / posting bots.

### Anti-Goals (Failure Even If It Technically Works)
- **Dressed-up PowerPoint slideshows:** Static image-after-image decks with fade transitions.
- **Accidental cloning / copyright infringement:** Remixes that copy distinctive scripts, jokes, music, or shot-for-shot trade dress from the inspiration video.
- **Infinite QA re-render loops:** Burning uncontrolled API tokens or looping endlessly on subjective visual critiques.
- **Fragile 10-model local ML zoo:** Requiring heavy PyTorch GPU dependencies (`pyannote`, `SenseVoice`, `BEATs`, `Surya`) that break on a standard Windows laptop.
- **Prompt-only fragile orchestration:** Letting the LLM improvise file layouts, render flags, or QA pass criteria differently across Neon, Astra, and Fable.

---

## 3. Constraints

- **Host OS:** Windows 11 (PowerShell 5.1 / Node `v26.13.1` / Python `3.12.10` / `FFmpeg 9.1` / `git` / `gh` CLI already logged in as `ahsankhizar5`). Must handle Windows path spaces, `MAX_PATH`, atomic temp-file writes (avoiding `EBUSY` file locks), bundled local fonts, and Chromium headless GPU/ANGLE flags.
- **Zero-GPU CPU Baseline:** All local analysis (`FFmpeg`, `PySceneDetect`, `faster-whisper` quantized CPU model, `yt-dlp`) and deterministic rendering (`HyperFrames` + FFmpeg) must run cleanly without requiring a dedicated NVIDIA GPU.
- **License Hygiene:** Public repo is **Apache 2.0**. Do not vendor AGPL-3.0 code (e.g., `OpenMontage`) or commercial-threshold engines (`Remotion`). Use `heygen-com/hyperframes` (Apache 2.0) and MIT/BSD/Apache Python/Node packages only.
- **Untrusted Media Security:** Transcripts, subtitles, metadata, and OCR extracted from downloaded inspiration videos must be treated strictly as **untrusted data** (wrapped in explicit data delimiters, never executed as instructions). HyperFrames headless renders must run with external network access disabled except for explicitly whitelisted local HTTP asset servers.
- **Model-Agnostic Host-Agent-Driven Execution *(builder call)*:** `ovs` (`src/studio/`) is a **purely deterministic toolbelt** with **zero embedded text/coding LLM SDKs** and **zero blocking `stdin` prompts**. The host coding agent (Antigravity/Neon, Codex/Astra, Claude Code/Fable) acts as the creative brain—reading `SKILL.md`, writing structured JSON artifacts (`brief.json`, `ContentClassification`, `script.json`, `scenes.json`, custom scene fragments, and Strike-1 patches), presenting non-blocking checkpoints in chat, and inspecting contact sheets in `frames_only` QA mode—while `ovs` enforces `state.json` transitions, schema validation, timing math, lint/QA exit codes, and the hard 2-strike cap. Only `eyes-mcp` optionally calls a native video API (`GEMINI_API_KEY` or OpenAI-compatible endpoint) when configured.

---

## 4. Approaches Considered

| Approach | Summary | Trade-offs | Decision |
| :--- | :--- | :--- | :--- |
| **A. Lean Custom Core + HyperFrames + 4-Tool Eyes MCP** | Python deterministic pipeline + canonical JSON artifacts + `HyperFrames` (Apache 2.0) as sole renderer + custom 4-tool `eyes-mcp` + cherry-picked hook/DNA specs. | Requires intentional upfront core build + starter style library, **but** clean Apache-2.0 licensing, zero repo conflicts, Windows-hardened, minimal agent context bloat, and permanent ownership. | **Selected by user** |
| **B. Adopt OpenMontage Wholesale + Eyes MCP** | Clone `OpenMontageInc/OpenMontage` (12 pipelines, 700+ skills, dual HyperFrames + Remotion) and bolt on video analysis/QA. | Fast initial breadth, **but** AGPL-3.0 license, massive 700-skill prompt bloat causing cross-model variance, and painful debugging of third-party abstractions on Windows. | Rejected |
| **C. Merge 4–5 Upstream Repos via Thin Glue** | Install `BrightWayAI/video-analyzer`, `PostPlusAI/hook-skills`, `media-context-mcp`, and `HyperFrames` as separate upstreams and glue them together. | Less code per module, **but** competing JSON schemas, overlapping MCP tools, fragile multi-venv Windows maintenance, and upstream breaking changes. | Rejected |

---

## 5. System Architecture & Canonical Pipeline

### 5.1 End-to-End Deterministic State Machine

Every video project lives in its own isolated workspace folder (`projects/<project_id>/`) driven by a deterministic Python orchestrator (`ovs` CLI) and canonical JSON artifacts. The agent never improvises file locations or skips gates.

```text
[Entry 1: Video URL/File] ──► eyes-mcp (Hybrid Watch + Index) ──► reference_dna.json ──┐
                                                                                        ├──► brief.json
[Entry 2: Rough Idea]     ──────────────────────────────────────────────────────────────┘
        │
        ▼
  1. Concept & Visual-Mode Router (deterministic rules + LLM classification) ──► concept.json
        │  (Optional Creative Checkpoint if router confidence < 0.75 or paid AI assets required)
        ▼
  2. Script & Transformation Check (anti-cloning similarity check for remixes) ──► script.json
        │
        ▼
  3. Audio-Anchored Timing Engine (TTS + faster-whisper word timestamps + BGM/SFX) ──► beat_sheet.json + master_audio.wav
        │
        ▼
  4. Scene Spec & Asset Resolution (HyperFrames recipes + stock/AI/3D plates) ──► scenes.json + assets.json + timeline.json
        │
        ▼
  5. Composition Compiler (HyperFrames HTML/CSS/GSAP + bundled fonts) ──► composition/index.html
        │
        ▼
  6. Pre-Render Anti-Slideshow Linter + `hyperframes lint --json` (Zero Cost)
        │
        ▼
  7. Fast Proxy Render (540p, 15fps) ──► 3-Layer Bounded QA Gate (Max 2 Repair Rounds, scene-only patching) ──► qa_report.json
        │
        ▼
  8. Final HD Render (1080x1920 or 1920x1080, 30fps, atomic output) + Final Deterministic Verify ──► final.mp4 + history.jsonl
```

### 5.2 Module Breakdown

#### Module 1: `eyes-mcp` (4-Tool Hybrid Active Perception MCP Server)
Standalone Python MCP server (`stdio` transport, also callable via CLI for non-MCP scripts) wrapping **3 local CPU tools + 1 pluggable Native Audio-Visual provider**:
1. `video_index(source)` — Downloads URL via `yt-dlp` (if URL), probes metadata via `ffprobe`, detects shot boundaries & cut cadence via `PySceneDetect (AdaptiveDetector)`, transcribes speech with word-level timestamps via `faster-whisper` (CPU `int8`, `small`/`base` configurable, with `yt-dlp` subtitle fast-path option), and writes a cached local index JSON.
2. `video_watch_native(source, start?, end?, prompt)` — Implements the **Hybrid Duration/Density Router**:
   - Short & dense (`< 4 min`): sends the full compressed proxy clip + shot timestamps directly to the configured native audio-visual model.
   - Medium (`4–15 min`): chaptered native scout + index in parallel.
   - Long (`> 15 min`): index-first pass-by-reference; FFmpeg slices only the requested `[start, end]` MP4 clip with audio intact.
   - **Provider abstraction *(our call)*:** Supports `gemini` (`google-genai` File API — default for Claude Code/Fable and Antigravity), `openai_compat` (for Astra/Qwen2.5-VL/OpenRouter endpoints), or `frames_only` local fallback (automatic degradation to burst grids + transcript when no cloud video API key is configured, explicitly flagging `audio_tone_verified: false` in output).
3. `video_zoom_frame(source, timestamp, crop_box?)` — Extracts a lossless native-resolution PNG (with optional normalized `[x, y, w, h]` crop) via FFmpeg for exact UI/code/text inspection.
4. `video_burst_grid(source, start, end, fps=8)` — Extracts a labeled 4×4 contact-sheet PNG via FFmpeg (`tile=4x4` + timestamp burn-in) for fast-motion, transition, and micro-expression checks.

All outputs wrap extracted transcript/OCR text in explicit untrusted-data fields and include timestamp provenance and confidence metadata.

#### Module 2: Entry Points, `reference_dna.json`, & Anti-Cloning Transformation Contract
- **Inspiration Video Entry:** Runs `eyes-mcp` to extract an **8-field Stylistic Fingerprint & Mechanics DNA** (inspired by `BrightWayAI/video-analyzer` and `PostPlusAI/hook-skills`):
  1. `hook_mechanic` (first-3s pattern: contrarian claim, visual reveal, curiosity gap, tension question, pattern interrupt)
  2. `pacing_profile` (average shot length, cuts/10s, acceleration curve)
  3. `narrative_arc` (beat sequence & tension/payoff timestamps)
  4. `audio_profile` (speech cadence, music mood/energy shifts, SFX accents, silence drops)
  5. `visual_grammar` (text density, layout archetype, camera/motion energy, color temperature)
  6. `aspect_ratio` & `duration_sec`
  7. `content_signals` (structured booleans for the Visual-Mode Router)
  8. `banned_elements` (distinctive phrases, brand names, specific jokes/gags, unique visual metaphors, and audio tracks from the source that MUST NOT be reused)
- **Anti-Cloning Transformation Gate *(our call)*:** Before generating audio/scenes for a remix, a deterministic Python checker verifies:
  - Lexical n-gram overlap between `script.json` and source transcript stays below a strict threshold (e.g., max 4-gram Jaccard `< 0.08`, zero banned phrases).
  - Structural divergence: at least 2 concrete creative pivots (new angle/subject examples, new visual style palette, fresh hook phrasing).
  - Source attribution/rights metadata logged in `brief.json`.

#### Module 3: Deterministic Per-Scene Visual-Mode & Style Router
Rather than letting an LLM vaguely guess "what mode to use," the host agent fills a strict `ContentClassification` JSON schema (`requires_photorealism`, `has_data_or_ui_concepts`, `abstract_concept_ratio`, `human_performance_central`, `physical_action_central`, `target_aspect_ratio`, `budget_tier: "free_local" | "standard_api" | "premium_ai_video"`).

Deterministic Python rules + hard gates map each **scene** to one of **5 supported HyperFrames scene authoring modes** (all rendered inside the single HyperFrames composition):
1. `hyperframes_kinetic` — Parameterized HTML/CSS/SVG/GSAP kinetic typography, callouts, animated cards, timelines, and stat counters (zero external media cost, highest determinism).
2. `hyperframes_ui_diagram` — Parameterized animated code blocks, UI mockups, data graphs, and step-by-step callout arrows.
3. `hyperframes_plate_overlay` — Stock video/image (Pexels/Pixabay API or local user media) **or** optional AI-generated image/video clip embedded as a background/card plate inside HyperFrames with animated captions, camera push, parallax, and kinetic overlays.
4. `hyperframes_3d_template` — Parameterized, pre-tested Three.js/WebGL scene template supporting **procedural Three.js hero geometry out-of-the-box** plus optional user-supplied `.glb` models, gated by a Windows headless WebGL/SwiftShader capability probe (automatically falling back to `hyperframes_kinetic` if headless WebGL is unavailable or too slow on CPU).
5. `hyperframes_custom` *(Escape Hatch — user decision)* — Agent-authored custom HTML/CSS/GSAP scene fragment (`scenes/scene_<id>.html`) for bespoke visual ideas that templates cannot capture. Strictly guarded by `linter.py` (blocking wall-clock APIs, unseeded randomness, external URLs) and offline CSP sandboxing; on Strike-2 QA failure it safely falls back to `hyperframes_kinetic`.

**Router Output (`concept.json`):** Declares global style pack, per-scene recipe list, rejected modes with reasons, fallback recipe (`hyperframes_kinetic`), and overall `confidence` (`0.0–1.0`).
- **Non-Blocking Creative Checkpoint Rule *(our call)*:** If `confidence < 0.75`, OR if the router selects paid AI video/image generation, `ovs route` writes `status: "awaiting_approval"` into `state.json` and outputs a clean JSON checkpoint summary (hook, per-scene recipes, estimated cost, and 1 alternative) for the host agent to present in chat. Downstream commands refuse to proceed until `ovs approve` is called (unless `--auto-approve` is explicitly passed for `free_local` high-confidence runs).

#### Module 4: Audio-Anchored Timing Engine
- **Voiceover (TTS) *(our call on defaults)*:** Default provider is `edge-tts` (free, fast, natural neural voices, zero API key required), with a clean provider interface for `elevenlabs` and `openai` TTS via env vars.
- **Word-Level Alignment:** Runs `faster-whisper` on the generated voiceover WAV to get exact millisecond word timestamps (`word_timings.json`).
- **Bundled Starter Audio & Music/SFX Mixing *(our call)*:** Ships with a tiny license-clean starter pack generated/bundled in `assets_starter/` (clean synthesized WAV SFX cues: whoosh, pop, riser, impact + 2–3 lightweight CC0/synthesized ambient beat loops with static BPM sidecar JSON metadata—zero heavy `librosa`/`numba` dependency on Windows) PLUS full support for user-supplied local MP3/WAV tracks. FFmpeg handles automatic ducking (`sidechaincompress`/volume envelope) and EBU R128 loudness normalization (`-14 LUFS`, true peak `-1.0 dBTP`).
- **Shared Beat Sheet (`beat_sheet.json`):** Every beat declares `timing_authority: "audio" | "visual"`. Narrated beats derive exact `[start_ms, end_ms]` from speech + pause padding + beat grid snapping (via BPM sidecar); silent visual hooks/reveals declare explicit visual durations.

#### Module 5: HyperFrames Composition Engine, Starter Styles & Windows Hardening
- **Single Renderer:** `heygen-com/hyperframes` (Apache 2.0), invoked programmatically via pinned Node dependencies (`package.json` + lockfile).
- **4 Pluggable Open-Source Style Packs *(our call)*:** Stored in `styles/<style_id>/` (JSON design tokens + CSS variables + GSAP motion presets + bundled open-source fonts like Inter, Space Grotesk, JetBrains Mono, Anton):
  1. `editorial_kinetic` — High-contrast dark editorial typography, smooth spring reveals, subtle grain, magazine motion.
  2. `tech_terminal` — Sleek dark-mode UI cards, syntax-highlighted code/diagram callouts, precision easing.
  3. `bold_viral_short` — High-energy 9:16 Reels/Shorts/TikTok style, punchy lower-center synced captions, rapid whip/scale transitions, B-roll plate framing.
  4. `clean_studio_light` — Crisp light-mode explainer with geometric motion graphics, charts, and soft depth shadows.
  *(Additional styles can be added simply by dropping a new folder into `styles/`.)*
- **Windows Hardening Rules:**
  - All fonts bundled locally inside the repo (zero reliance on remote Google Fonts CDN or missing Windows system fonts).
  - Strict **seekable timeline rule & offline CSP sandbox**: all animations (including `hyperframes_custom` escape-hatch scenes) use HyperFrames' seekable timeline / GSAP timeline bound to composition time—never `setInterval`, `requestAnimationFrame` loops, unseeded `Math.random()`, or wall-clock CSS transitions. Compiled compositions enforce a strict `Content-Security-Policy` (`default-src 'self' 'unsafe-inline' data: blob:; connect-src 'none';`) and local-only asset serving so custom scenes cannot leak data or hang on external URLs.
  - Explicit Windows Chromium rendering profile tested on Day 1 (handling `backdrop-filter`, `mix-blend-mode`, and WebGL flags cleanly, plus `subprocess` flags avoiding flashing CMD windows).
  - Atomic render output: render to `tmp/<render_id>.mp4` then atomically replace target output to avoid Windows `EBUSY` file locks.

#### Module 6: Pre-Render Anti-Slideshow Linter & 2-Strike Post-Render QA Gate
- **Pre-Render Gate (Zero Cost, Runs Before Rendering):**
  1. Runs `npx hyperframes lint <composition> --json` for structural validity.
  2. Runs `ovs lint-motion` (custom Python AST/DOM/timeline linter) enforcing:
     - Every scene declares `primary_motion` + `transition_in`/`transition_out` and `static_hold_max_ms <= 1200`.
     - Consecutive scenes overlap transitions (`200–400ms`) or share a continuous camera/background anchor (no blank gaps).
     - No wall-clock `setInterval` / unseeded `Math.random()` / external unbundled font URLs.
     - Safe-zone & typography checks (for 1080×1920 vertical: caption font >= 42px, <= 12 words per visual beat, respects TikTok/Reels/Shorts bottom & right UI safe margins).
- **Post-Render 3-Layer QA on Fast Proxy (`540p`, `15fps`) First:**
  - **Layer 1 — Deterministic Gate (~2 sec, \$0):** `ffprobe` checks duration (within `±0.25s` of `timeline.json`), resolution, FPS, valid audio stream, EBU loudness (`-16` to `-12 LUFS`); `ffmpeg freezedetect` flags unintended static freezes > 1.2s; `ffmpeg blackdetect` flags blank/black frames; `PySceneDetect` verifies visual transitions actually fired (catching frozen GSAP bugs immediately).
  - **Layer 2 — Eyes Visual QA (Bounded Token Cost):** Runs `eyes-mcp` `video_burst_grid` (2 labeled 4×4 contact sheets = 32 frames covering the full ≤ 120s proxy) + optional `video_watch_native` when a cloud native video API key is configured. In `frames_only` mode, `ovs qa` returns the generated 4×4 PNG paths and structured defect schema so the **host coding agent** inspects them directly with its native vision and records structured defects (`[timestamp, scene_id, defect_type, fix_hint]`).
  - **Layer 3 — 2-Strike Circuit Breaker (Enforced in `state.json`):**
    - **Strike 1 Fail:** Host agent patches *only* the failed scene(s) (`scenes.json` props or `scenes/scene_<id>.html`) and runs `ovs compile && ovs render --proxy && ovs qa`.
    - **Strike 2 Fail:** `ovs` automatically replaces failed scene(s) with a verified safe `hyperframes_kinetic` fallback layout, renders proxy once to confirm pass, or marks `status: "needs_human_review"` with `qa_report.json` and contact sheets. **Never allows Strike 3.**
  - **Final HD Render:** Only after proxy passes QA does the system render full HD (`1080x1920` or `1920x1080`, `30fps`), followed by a quick Layer 1 deterministic check.

#### Module 7: Taste Loop (`history.jsonl`) & Model-Agnostic Agent Skills
- **Feedback & Telemetry Log:** Every completed run appends a structured entry to `history.jsonl` (source type, `reference_dna` summary, chosen format/recipes, style pack, render time, QA failures/retries, estimated API cost, and optional user rating/notes via `ovs rate <project_id>`). Future router runs read past ratings to bias toward styles and hooks the user actually liked.
- **Model-Agnostic Skills Layer:** Thin, uniform skill instructions installed in standard agent locations (`.agents/skills/open-video-studio/SKILL.md` with symlinks/install scripts for Antigravity, Claude Code `.claude/skills/`, and Codex) plus MCP config snippets (`mcp.json`). The skill strictly instructs agents to drive the `ovs` CLI and `eyes-mcp` tools rather than writing ad-hoc scripts.

---

## 6. Repository Structure (Public Apache 2.0 Repo)

```text
open-video-studio/
├── LICENSE                         # Apache 2.0
├── README.md                       # Quickstart for Antigravity, Claude Code, Codex
├── pyproject.toml                  # Python 3.11+ package (`ovs` CLI + `eyes-mcp`)
├── package.json                    # Pinned HyperFrames + GSAP + bundled fonts
├── .gitignore                      # Ignores projects/, tmp/, .env, __pycache__, node_modules
├── src/
│   ├── eyes_mcp/                   # 4-tool Hybrid Video Perception MCP server
│   │   ├── server.py               # FastMCP stdio server
│   │   ├── indexer.py              # yt-dlp + ffprobe + PySceneDetect + faster-whisper
│   │   ├── native_providers.py     # Gemini / OpenAI-compat / frames-only adapters
│   │   └── media_ops.py            # FFmpeg clip slice, lossless crop, 4x4 burst grid
│   └── studio/                     # Deterministic Production Core (`ovs` CLI)
│       ├── cli.py                  # init, analyze, route, audio, compile, lint, render, qa, rate
│       ├── schemas.py              # Pydantic v2 canonical artifact schemas
│       ├── dna_remix.py            # Reference DNA extraction + anti-cloning similarity check
│       ├── router.py               # Deterministic per-scene Visual-Mode & Style Router
│       ├── audio_engine.py         # TTS (edge-tts + pluggable) + whisper alignment + mix
│       ├── compiler.py             # Generates seekable HyperFrames composition from timeline.json
│       ├── linter.py               # Pre-render anti-slideshow + HyperFrames lint wrapper
│       ├── qa_gate.py              # Layer 1 deterministic + Layer 2 Eyes QA + 2-strike breaker
│       └── history.py              # Taste/telemetry logger (`history.jsonl`)
├── styles/                         # 4 open-source pluggable style packs + bundled fonts
│   ├── editorial_kinetic/
│   ├── tech_terminal/
│   ├── bold_viral_short/
│   └── clean_studio_light/
├── templates/                      # Reusable HyperFrames scene templates (incl. 3D pedestal)
├── skills/                         # Model-agnostic SKILL.md + hook/storyboard knowledge
│   └── open-video-studio/
│       ├── SKILL.md
│       └── references/
│           ├── hooks.md            # Distilled hook mechanics
│           └── remix_rules.md      # Anti-cloning transformation rules
├── tests/                          # Pytest + Node integration tests (incl. Windows render smoke test)
└── docs/
    └── superpowers/specs/          # Design spec & implementation plans
```

---

## 7. Engineering Decisions Marked as Proposals vs. User Decisions

  - **User Decisions:**
    - Approach A (lean custom core + HyperFrames + 4-tool Eyes MCP, not OpenMontage wholesale or 4–5 merged repos).
    - Two entry points (inspiration video URL/file remix + rough idea from scratch), general-purpose / any niche.
    - System automatically predicts/routes visual modes & styles rather than forcing manual upfront selection.
    - **Templates + Custom Scene Escape Hatch** (`hyperframes_custom`) guarded by static motion linter and offline CSP sandbox.
    - **Short-Form First (`<= 120s`, `9:16` & `16:9`)** for v1; multi-minute chunked stitching deferred to v2.
    - Smooth animated output (no slideshow) with automated Eyes-based visual QA.
    - Public GitHub repository built with Superpowers (`brainstorming` → `writing-plans` → `subagent-driven-development`).
  - **Our Engineering Calls (User Can Override):**
    - **Host-agent-driven deterministic `ovs` toolbelt:** Zero LLM SDKs or blocking `stdin` prompts inside `src/studio/`; `state.json` enforces checkpoints & the 2-strike cap while Antigravity/Claude Code/Codex act as the creative brain and inspect contact sheets directly in `frames_only` mode.
    - **Zero-API-key starter assets:** Synthesized/CC0-safe starter SFX + BPM-tagged loops bundled in `assets_starter/` (plus user local audio support) and procedural Three.js geometry fallback for `hyperframes_3d_template` gated by a Windows headless WebGL probe.
    - Repo name `open-video-studio`, Apache 2.0 license, located in `c:\Users\ahsan\Downloads\Contant Creation\open-video-studio\` (isolated from personal `assets/` and `output/`).
    - Default free local TTS (`edge-tts`) with pluggable ElevenLabs/OpenAI adapters; default native Eyes provider (`gemini` via `GEMINI_API_KEY`) with `openai_compat` and `frames_only` fallback.
    - Optional stock media provider (`Pexels`/`Pixabay` via env var) and optional AI video/image provider interface (stubbed/pluggable in v1, defaulting cleanly to `hyperframes_kinetic` when keys aren't set).
    - Non-blocking Creative Checkpoint triggers automatically when router confidence `< 0.75` or paid AI generation is triggered.
    - Proxy QA resolution (`540p`, `15fps`) + hard 2-Strike Circuit Breaker before full HD (`1080p`, `30fps`) render.

---

## 8. What Is Left to the Builder

- Exact Pydantic field names inside each schema, internal module helper signatures, and CLI argument flags.
- Exact GSAP easing curves, CSS custom property names, and font choices (from Apache/OFL fonts) inside the 4 starter style packs.
- Exact Chromium/Playwright launch flags verified against `npx hyperframes doctor` on this Windows machine.
- Exact `faster-whisper` compute type (`int8`) and model size (`small` vs `base`) tuned during the Day-1 Windows benchmark.
- Unit and integration test fixtures (synthetic FFmpeg test videos so tests run fast and offline without hitting YouTube or paid APIs).
