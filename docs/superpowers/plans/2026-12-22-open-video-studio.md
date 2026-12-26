# Open Video Studio (`open-video-studio`) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and publish a permanent, reusable, Apache-2.0, model-agnostic agentic short-form video studio (`open-video-studio`) with hybrid Eyes perception (`eyes-mcp`), deterministic visual-mode routing, audio-anchored timing, HyperFrames animated rendering, and bounded 2-strike self-QA on Windows.

**Architecture:** Deterministic Python (`src/studio/`, CLI `ovs`) owns the project state machine (`state.json`), canonical Pydantic v2 JSON artifacts, anti-cloning checks, per-scene visual-mode routing, audio-anchored timing, composition compilation, static anti-slideshow linting, and 2-strike QA circuit breaker—with zero embedded text-LLM SDKs. A standalone Python MCP server (`src/eyes_mcp/`) provides 4 hybrid video-perception tools (`FFmpeg` + `PySceneDetect` + `faster-whisper` + pluggable native audio-visual provider) used both to dissect inspiration videos and to QA proxy renders. `heygen-com/hyperframes` (Apache 2.0) is the sole composition renderer, supporting 4 pluggable style packs, 4 parameterized scene templates, and a CSP-sandboxed `hyperframes_custom` escape hatch.

**Tech Stack:** Python 3.12 (Pydantic v2, Click/Typer, FastMCP/`mcp`, `faster-whisper`, `scenedetect`, `yt-dlp`, `edge-tts`, `pytest`), Node.js 26 (`@heygen/hyperframes` / `hyperframes`, `gsap`, `three`), FFmpeg 9.1, Git + `gh` CLI (Apache 2.0).

**Spec:** `c:\Users\ahsan\Downloads\Contant Creation\docs\superpowers\specs\2026-12-22-open-video-studio-design.md`

## Global Constraints

- **Target repository path:** `c:\Users\ahsan\Downloads\Contant Creation\open-video-studio\` (isolated from personal `assets/` and `output/` folders), Apache 2.0 license, published to `ahsankhizar5/open-video-studio`.
- **Host OS & runtime:** Windows 11, PowerShell 5.1 shell, Python 3.12 (`>=3.11`), Node.js `v26.13.1` (`>=22.19`), FFmpeg 9.1 on `PATH`. Zero-GPU CPU baseline.
- **Output scope (v1):** Short-form `<= 120s`, supporting both `1080x1920` (`9:16`) and `1920x1080` (`16:9`).
- **License hygiene:** Apache 2.0 / MIT / BSD / OFL / CC0 dependencies only. Zero AGPL-3.0 code (no vendored OpenMontage) and zero Remotion.
- **Host-agent-driven execution:** Zero text/coding LLM SDKs and zero blocking `stdin` prompts inside `src/studio/`. Non-blocking `state.json` checkpoints (`awaiting_approval`, `needs_human_review`). Only `eyes-mcp` optionally invokes a native video API (`GEMINI_API_KEY` or OpenAI-compatible endpoint).
- **Untrusted media isolation:** All transcripts, subtitles, metadata, and OCR from external videos are wrapped in explicit `untrusted_data` structures; compiled HyperFrames HTML includes strict offline CSP (`default-src 'self' 'unsafe-inline' data: blob:; connect-src 'none';`) and local bundled fonts only.
- **Windows hardening:** Handle path spaces (`Contant Creation`), atomic temp-file render writes (`tmp/<id>.mp4` -> `os.replace`), no flashing CMD windows (`CREATE_NO_WINDOW` on Windows subprocesses), and verified headless Chromium flags.
- **Bounded QA:** Hard cap of 2 repair rounds enforced in `state.json`; Strike 2 automatically simplifies failed scenes to `hyperframes_kinetic` or marks `needs_human_review`; Strike 3 is impossible.

## Review Focus

1. **Windows paths with spaces (`Contant Creation`) & `EBUSY` file locks:** Every FFmpeg, `yt-dlp`, HyperFrames, and Python subprocess call must pass argument lists (never shell string interpolation) and render to atomic temp files before `os.replace` — pinned in Task 1 & Task 6 tests.
2. **Prompt injection inside downloaded video transcripts/titles:** `video_index` and `dna_remix` must return external text wrapped with `untrusted: true` and `source_modality`, and strip/escape HTML/script tags before writing any composition — pinned in Task 2 & Task 5 tests.
3. **Custom scene escape-hatch bypassing seekable determinism or network sandbox:** `linter.py` must reject `setInterval`, `setTimeout`, `requestAnimationFrame`, unseeded `Math.random()`, `http://`/`https://` URLs, and missing motion declarations inside `hyperframes_custom` fragments — pinned in Task 5 tests.
4. **Silent/frozen GSAP renders passing as valid MP4s:** Layer 1 deterministic QA must fail any rendered MP4 whose duration drifts `> 0.25s`, lacks an audio stream, has black frames, has unintended static freeze `> 1.2s`, or triggers `0` scene/visual transitions — pinned in Task 6 tests.
5. **Runaway QA retries past Strike 2:** `state.json` and `qa_gate.py` must reject any third repair attempt, trigger automatic `hyperframes_kinetic` fallback on Strike 2, and transition cleanly to `needs_human_review` if fallback still fails — pinned in Task 1 & Task 6 tests.

---

## File Structure

- `open-video-studio/LICENSE`, `README.md`, `.gitignore`, `pyproject.toml`, `package.json` — Clean Apache-2.0 repo scaffold, pinned Python & Node deps.
- `open-video-studio/src/studio/schemas.py` — Pydantic v2 canonical models (`Brief`, `ReferenceDNA`, `ContentClassification`, `Concept`, `Script`, `BeatSheet`, `SceneSpec`, `AssetManifest`, `Timeline`, `QAReport`, `ProjectState`).
- `open-video-studio/src/studio/state.py` — Atomic `state.json` persistence, valid phase transitions, checkpoint gates (`awaiting_approval`), and 2-strike counter enforcement.
- `open-video-studio/src/eyes_mcp/media_ops.py` — Windows-safe FFmpeg wrappers (`probe_media`, `slice_clip`, `zoom_frame`, `burst_grid`, `check_subprocess_flags`).
- `open-video-studio/src/eyes_mcp/indexer.py` — `yt-dlp` download/captions + `PySceneDetect (AdaptiveDetector)` + `faster-whisper` CPU `int8` transcription + cached index JSON with untrusted-data wrapping.
- `open-video-studio/src/eyes_mcp/native_providers.py` — Pluggable `gemini`, `openai_compat`, and `frames_only` native audio-visual adapters + Hybrid Duration/Density Router (`<4m`, `4-15m`, `>15m`).
- `open-video-studio/src/eyes_mcp/server.py` — FastMCP `stdio` server exposing `video_index`, `video_watch_native`, `video_zoom_frame`, `video_burst_grid`.
- `open-video-studio/src/studio/dna_remix.py` — 8-field `ReferenceDNA` structuring + Anti-Cloning Transformation Gate (4-gram Jaccard `< 0.08`, banned phrases check, structural pivot validation).
- `open-video-studio/src/studio/router.py` — Deterministic per-scene Visual-Mode & Style Router + Windows WebGL probe + checkpoint trigger (`confidence < 0.75` or paid AI assets).
- `open-video-studio/src/studio/history.py` — `history.jsonl` telemetry logger & taste-bias reader (`record_run`, `rate_run`, `get_style_bias`).
- `open-video-studio/src/studio/starter_assets.py` + `assets_starter/` — Deterministic Python generator & bundled CC0-safe WAV SFX (`whoosh`, `pop`, `riser`, `impact`) + ambient beat loops with static BPM sidecars.
- `open-video-studio/src/studio/audio_engine.py` — Pluggable TTS (`edge-tts` default, `elevenlabs`/`openai` adapters), `faster-whisper` word alignment, FFmpeg ducking + EBU R128 `-14 LUFS` mastering, and `beat_sheet.json` builder (`audio` + `visual` timing authorities).
- `open-video-studio/styles/<4 packs>/` — `editorial_kinetic`, `tech_terminal`, `bold_viral_short`, `clean_studio_light` (tokens JSON, CSS, GSAP motion presets, locally bundled OFL fonts).
- `open-video-studio/templates/` — 4 parameterized HyperFrames templates (`kinetic`, `ui_diagram`, `plate_overlay`, `3d_template` with procedural Three.js fallback) + CSP wrapper.
- `open-video-studio/src/studio/compiler.py` — Compiles `timeline.json` + `scenes.json` + style pack + optional `hyperframes_custom` fragments into offline-sandboxed `composition/index.html`.
- `open-video-studio/src/studio/linter.py` — Pre-render anti-slideshow static linter + `hyperframes lint --json` wrapper.
- `open-video-studio/src/studio/renderer.py` — Windows-hardened HyperFrames renderer (`540p/15fps` proxy & `1080p/30fps` HD) with atomic temp-file replacement and WebGL probe.
- `open-video-studio/src/studio/qa_gate.py` — Layer 1 deterministic checks (`ffprobe`, `freezedetect`, `blackdetect`, `PySceneDetect`, loudness), Layer 2 Eyes QA contact-sheet/native defect runner, and Layer 3 2-Strike Circuit Breaker with `hyperframes_kinetic` fallback.
- `open-video-studio/src/studio/cli.py` — Unified `ovs` CLI (`doctor`, `init`, `analyze`, `route`, `approve`, `check-remix`, `audio`, `compile`, `lint`, `render`, `qa`, `rate`).
- `open-video-studio/skills/open-video-studio/` — Model-agnostic `SKILL.md`, `references/hooks.md`, `references/remix_rules.md`, and MCP config snippets for Antigravity, Claude Code, and Codex.

---

### Task 1: Repo Scaffold, Canonical Schemas & State Machine

**Files:**
- Create: `open-video-studio/LICENSE` (Apache 2.0)
- Create: `open-video-studio/.gitignore`
- Create: `open-video-studio/pyproject.toml`
- Create: `open-video-studio/package.json`
- Create: `open-video-studio/src/studio/__init__.py`
- Create: `open-video-studio/src/studio/schemas.py`
- Create: `open-video-studio/src/studio/state.py`
- Create: `open-video-studio/tests/test_schemas_and_state.py`

**Interfaces:**
- Consumes: None (foundation task).
- Produces:
  - Pydantic models in `studio.schemas`: `UntrustedText`, `Brief`, `ReferenceDNA`, `ContentClassification`, `SceneRecipe`, `Concept`, `Script`, `Beat`, `BeatSheet`, `SceneSpec`, `AssetItem`, `AssetManifest`, `Timeline`, `Defect`, `QAReport`, `ProjectState`.
  - Functions in `studio.state`: `init_project(root: Path, project_id: str, entry_mode: Literal["remix", "idea"]) -> ProjectState`, `load_state(project_dir: Path) -> ProjectState`, `save_state(project_dir: Path, state: ProjectState) -> None`, `transition_state(project_dir: Path, target_phase: str) -> ProjectState`, `record_qa_strike(project_dir: Path, failed_scene_ids: list[str]) -> ProjectState`, `approve_checkpoint(project_dir: Path) -> ProjectState`.

- [ ] **Step 1: Initialize git repo & install pinned Python/Node tooling**
  Initialize `c:\Users\ahsan\Downloads\Contant Creation\open-video-studio\` with `git init -b main`, copy `docs/superpowers/specs/2026-12-22-open-video-studio-design.md` and this plan into `open-video-studio/docs/superpowers/`, create Apache 2.0 `LICENSE`, `.gitignore` (ignoring `projects/`, `tmp/`, `.env`, `.venv/`, `node_modules/`, `__pycache__/`, `.superpowers/`), `pyproject.toml` (Python `>=3.11`, deps: `pydantic>=2.7`, `click>=8.1`, `mcp>=1.0`, `scenedetect>=0.6`, `faster-whisper>=1.0`, `yt-dlp>=2025.1`, `edge-tts>=6.1`, `pillow>=10.0`, `pytest>=8.0`), and `package.json` (installing HyperFrames + GSAP locally). Create `.venv` with Python 3.12, install editable package `pip install -e ".[dev]"`, run `npm install`, and run `npx hyperframes doctor` to record Windows environment readiness.

- [ ] **Step 2: Write failing tests in `tests/test_schemas_and_state.py`**
  ```python
  def test_short_form_duration_cap_rejects_over_120s(): ...
  def test_state_checkpoint_blocks_compile_until_approved(tmp_path): ...
  def test_qa_two_strike_circuit_breaker_forbids_third_strike(tmp_path): ...
  def test_atomic_state_save_works_in_path_with_spaces(tmp_path): ...
  def test_untrusted_text_defaults_flagged(): ...
  ```
  Assert: `Timeline(duration_sec=125.0, ...)` raises `ValidationError`; `transition_state` from `awaiting_approval` to `scripted` raises `StateTransitionError` until `approve_checkpoint` is called; `record_qa_strike` sets `qa_strikes=1` then `qa_strikes=2` with `fallback_required=True`, and a 3rd call raises `StrikeLimitExceeded` / transitions to `needs_human_review`; saving inside `tmp_path / "Contant Creation" / "proj 1"` writes atomically without leaving `.tmp` files.

- [ ] **Step 3: Run tests to verify they fail**
  Run: `.venv\Scripts\pytest tests/test_schemas_and_state.py -v`
  Expected: FAIL (`ModuleNotFoundError: No module named 'studio.schemas'`).

- [ ] **Step 4: Implement `src/studio/schemas.py` and `src/studio/state.py`**
  Implement all canonical Pydantic v2 schemas with strict bounds (`duration_sec <= 120.0`, `aspect_ratio in {"9:16", "16:9"}`, `static_hold_max_ms <= 1200`, `timing_authority in {"audio", "visual"}`) and `state.py` using atomic temp-file + `os.replace`.

- [ ] **Step 5: Run tests to verify they pass and commit**
  Run: `.venv\Scripts\pytest tests/test_schemas_and_state.py -v`
  Expected: 5/5 PASS.
  Commit: `git add -A && git commit -m "feat: scaffold open-video-studio repo, canonical schemas, and state machine"`

---

### Task 2: `eyes-mcp` — 4-Tool Hybrid Active Perception MCP Server

**Files:**
- Create: `open-video-studio/src/eyes_mcp/__init__.py`
- Create: `open-video-studio/src/eyes_mcp/media_ops.py`
- Create: `open-video-studio/src/eyes_mcp/indexer.py`
- Create: `open-video-studio/src/eyes_mcp/native_providers.py`
- Create: `open-video-studio/src/eyes_mcp/server.py`
- Create: `open-video-studio/tests/test_eyes_mcp.py`

**Interfaces:**
- Consumes: `studio.schemas.UntrustedText`
- Produces:
  - `eyes_mcp.media_ops`: `run_cmd(args: list[str], timeout: int = 120) -> subprocess.CompletedProcess`, `probe_media(video_path: Path) -> dict`, `slice_clip(video_path: Path, start_sec: float, end_sec: float, out_path: Path, max_height: int | None = None) -> Path`, `zoom_frame(video_path: Path, timestamp_sec: float, out_path: Path, crop_box: tuple[float, float, float, float] | None = None) -> Path`, `burst_grid(video_path: Path, start_sec: float, end_sec: float, out_path: Path, fps: float = 8.0, cols: int = 4, rows: int = 4) -> Path`.
  - `eyes_mcp.indexer`: `index_video(source: str, work_dir: Path, transcribe: bool = True, whisper_model: str = "base") -> dict`.
  - `eyes_mcp.native_providers`: `choose_watch_strategy(duration_sec: float) -> Literal["native_first", "parallel_hybrid", "index_first"]`, `watch_native(video_path: Path, prompt: str, work_dir: Path, start_sec: float | None = None, end_sec: float | None = None, provider: str = "auto") -> dict`.
  - `eyes_mcp.server`: FastMCP `mcp` server registering `video_index`, `video_watch_native`, `video_zoom_frame`, `video_burst_grid`.

- [ ] **Step 1: Write failing tests in `tests/test_eyes_mcp.py`**
  Use a fast synthetic 4-second FFmpeg test video fixture (two distinct colored animated scenes + sine-wave audio track) generated in `tmp_path / "space dir" / "sample.mp4"`:
  ```python
  def test_probe_slice_zoom_and_burst_grid_on_windows_space_path(sample_video, tmp_path): ...
  def test_index_video_detects_cuts_and_wraps_untrusted_text(sample_video, tmp_path): ...
  def test_hybrid_watch_strategy_thresholds(): ...
  def test_watch_native_frames_only_fallback_sets_audio_unverified(sample_video, tmp_path, monkeypatch): ...
  def test_mcp_server_registers_exactly_four_tools(): ...
  ```
  Assert: `probe_media` returns duration `~4.0s`, resolution `640x360`, `has_audio=True`; `zoom_frame` with `crop_box=(0.1, 0.1, 0.5, 0.5)` produces a valid cropped PNG; `burst_grid` produces a valid 4×4 PNG; `index_video` finds >= 1 scene cut via `PySceneDetect` and wraps transcript/metadata with `untrusted=True`; `choose_watch_strategy(120)=="native_first"`, `choose_watch_strategy(480)=="parallel_hybrid"`, `choose_watch_strategy(1200)=="index_first"`; with no `GEMINI_API_KEY`/`OPENAI_API_KEY`, `watch_native` falls back cleanly to `frames_only` with `audio_tone_verified=False` and valid contact-sheet paths; MCP tool list equals `{"video_index", "video_watch_native", "video_zoom_frame", "video_burst_grid"}`.

- [ ] **Step 2: Run tests to verify they fail**
  Run: `.venv\Scripts\pytest tests/test_eyes_mcp.py -v`
  Expected: FAIL (`ModuleNotFoundError: No module named 'eyes_mcp'`).

- [ ] **Step 3: Implement `media_ops.py`, `indexer.py`, `native_providers.py`, `server.py`**
  Use Windows `subprocess.CREATE_NO_WINDOW` when `os.name == "nt"`, list-only `subprocess.run` args, atomic temp files for outputs, `PySceneDetect AdaptiveDetector`, `faster-whisper` (`compute_type="int8"`, `device="cpu"`), `yt-dlp` URL support, optional `google-genai` / OpenAI-compatible HTTP client via `urllib`/`httpx` when env vars are set, and FastMCP `stdio` server.

- [ ] **Step 4: Run tests to verify they pass and commit**
  Run: `.venv\Scripts\pytest tests/test_eyes_mcp.py -v`
  Expected: 5/5 PASS.
  Commit: `git add src/eyes_mcp tests/test_eyes_mcp.py && git commit -m "feat: add 4-tool hybrid eyes-mcp server"`

---

### Task 3: Reference DNA Remix Engine, Deterministic Router & Taste History

**Files:**
- Create: `open-video-studio/src/studio/dna_remix.py`
- Create: `open-video-studio/src/studio/router.py`
- Create: `open-video-studio/src/studio/history.py`
- Create: `open-video-studio/tests/test_remix_router_history.py`

**Interfaces:**
- Consumes: `studio.schemas` (`ReferenceDNA`, `ContentClassification`, `Concept`, `Script`, `SceneRecipe`).
- Produces:
  - `studio.dna_remix`: `build_reference_dna_skeleton(video_index: dict) -> ReferenceDNA`, `check_remix_originality(source_transcript: str, banned_elements: list[str], draft_script: Script, style_changed: bool, angle_changed: bool) -> dict`.
  - `studio.router`: `route_concept(classification: ContentClassification, scene_hints: list[dict], webgl_available: bool, style_bias: dict[str, float] | None = None) -> Concept`.
  - `studio.history`: `record_run(history_path: Path, entry: dict) -> None`, `rate_run(history_path: Path, project_id: str, rating: int, notes: str = "") -> None`, `get_style_bias(history_path: Path) -> dict[str, float]`.

- [ ] **Step 1: Write failing tests in `tests/test_remix_router_history.py`**
  ```python
  def test_anti_cloning_rejects_high_ngram_overlap_and_banned_phrases(): ...
  def test_anti_cloning_passes_original_remix_with_two_pivots(): ...
  def test_router_selects_kinetic_for_ui_data_and_plate_for_photorealism(): ...
  def test_router_triggers_checkpoint_when_low_confidence_or_paid_ai(): ...
  def test_router_downgrades_3d_template_when_webgl_unavailable(): ...
  def test_history_logs_ratings_and_computes_style_bias(tmp_path): ...
  ```
  Assert: 4-gram Jaccard `>= 0.08` or any banned phrase fails `check_remix_originality` (`passed=False`, exact violation reasons); original script with `< 0.08` overlap and `>= 2` pivots passes; router deterministically assigns `hyperframes_ui_diagram`/`hyperframes_kinetic` vs `hyperframes_plate_overlay` per scene, sets `requires_checkpoint=True` whenever `confidence < 0.75` or `budget_tier == "premium_ai_video"`, falls back to `hyperframes_kinetic` when `webgl_available=False`, and `get_style_bias` favors styles rated `4-5` over styles rated `1-2`.

- [ ] **Step 2: Run tests to verify they fail**
  Run: `.venv\Scripts\pytest tests/test_remix_router_history.py -v`
  Expected: FAIL (`ModuleNotFoundError`).

- [ ] **Step 3: Implement `dna_remix.py`, `router.py`, `history.py`**
  Implement deterministic 4-gram Jaccard similarity + case-insensitive banned-phrase detection + pivot count check; deterministic hard-gate per-scene router scoring across the 4 starter styles (`editorial_kinetic`, `tech_terminal`, `bold_viral_short`, `clean_studio_light`); and JSONL history append/rating/bias aggregation.

- [ ] **Step 4: Run tests to verify they pass and commit**
  Run: `.venv\Scripts\pytest tests/test_remix_router_history.py -v`
  Expected: 6/6 PASS.
  Commit: `git add src/studio/dna_remix.py src/studio/router.py src/studio/history.py tests/test_remix_router_history.py && git commit -m "feat: add anti-cloning remix gate, deterministic visual router, and taste history"`

---

### Task 4: Starter Audio Assets & Audio-Anchored Timing Engine

**Files:**
- Create: `open-video-studio/src/studio/starter_assets.py`
- Create: `open-video-studio/src/studio/audio_engine.py`
- Create: `open-video-studio/assets_starter/` (generated clean CC0-safe WAV SFX + BPM-tagged loops + `manifest.json`)
- Create: `open-video-studio/tests/test_audio_engine.py`

**Interfaces:**
- Consumes: `studio.schemas` (`Script`, `Beat`, `BeatSheet`), `eyes_mcp.media_ops.probe_media`.
- Produces:
  - `studio.starter_assets`: `ensure_starter_assets(assets_dir: Path) -> dict` (generates deterministic synthesized WAV SFX: `whoosh.wav`, `pop.wav`, `riser.wav`, `impact.wav`, and 2 ambient beat loops `pulse_120bpm.wav`, `chill_96bpm.wav` with static BPM sidecar metadata).
  - `studio.audio_engine`: `synthesize_voiceover(text: str, out_wav: Path, provider: str = "edge", voice: str = "en-US-AndrewNeural") -> Path`, `build_audio_anchored_beat_sheet(script: Script, word_timings: list[dict], bpm: float | None = None) -> BeatSheet`, `master_audio_mix(voiceover_wav: Path, out_wav: Path, bgm_wav: Path | None = None, sfx_cues: list[dict] | None = None, target_lufs: float = -14.0) -> dict`.

- [ ] **Step 1: Write failing tests in `tests/test_audio_engine.py`**
  ```python
  def test_starter_assets_generates_valid_wavs_and_bpm_manifest(tmp_path): ...
  def test_beat_sheet_respects_audio_and_visual_timing_authorities(): ...
  def test_beat_sheet_snaps_transitions_within_100ms_of_bpm_grid(): ...
  def test_master_audio_mix_ducks_bgm_and_normalizes_lufs(tmp_path): ...
  ```
  Assert: all 4 SFX + 2 BGM WAVs exist with valid durations and `manifest.json` BPM metadata; audio-authority beats derive exact `[start_ms, end_ms]` from `word_timings` while visual-authority beats preserve explicit visual durations; BPM snapping aligns cuts within `<= 100ms` of beat grid; `master_audio_mix` creates a stereo 48kHz WAV whose measured integrated loudness via FFmpeg `loudnorm` / `ebur128` falls within `-16.5` to `-12.0 LUFS` and `true_peak <= -0.5 dBTP`.

- [ ] **Step 2: Run tests to verify they fail**
  Run: `.venv\Scripts\pytest tests/test_audio_engine.py -v`
  Expected: FAIL (`ModuleNotFoundError`).

- [ ] **Step 3: Implement `starter_assets.py`, generate `assets_starter/`, and implement `audio_engine.py`**
  Use pure Python stdlib (`wave`, `math`, `struct`) for deterministic zero-dependency WAV synthesis of starter SFX & clean ambient loops; implement `edge-tts` default + `elevenlabs`/`openai` + `silent_test` providers; implement FFmpeg mixing with `sidechaincompress` ducking and two-pass `loudnorm=I=-14:TP=-1.0:LRA=11`.

- [ ] **Step 4: Run tests to verify they pass and commit**
  Run: `.venv\Scripts\pytest tests/test_audio_engine.py -v`
  Expected: 4/4 PASS.
  Commit: `git add src/studio/starter_assets.py src/studio/audio_engine.py assets_starter tests/test_audio_engine.py && git commit -m "feat: add starter CC0 audio pack and audio-anchored timing engine"`

---

### Task 5: 4 Style Packs, Scene Templates, HyperFrames Compiler & Pre-Render Motion Linter

**Files:**
- Create: `open-video-studio/styles/editorial_kinetic/style.json` & `style.css`
- Create: `open-video-studio/styles/tech_terminal/style.json` & `style.css`
- Create: `open-video-studio/styles/bold_viral_short/style.json` & `style.css`
- Create: `open-video-studio/styles/clean_studio_light/style.json` & `style.css`
- Create: `open-video-studio/styles/fonts/` (locally bundled OFL/Apache fonts copied/installed from `@fontsource` or clean OFL `.woff2`)
- Create: `open-video-studio/templates/kinetic.html`, `ui_diagram.html`, `plate_overlay.html`, `3d_template.html`
- Create: `open-video-studio/src/studio/compiler.py`
- Create: `open-video-studio/src/studio/linter.py`
- Create: `open-video-studio/tests/test_compiler_and_linter.py`

**Interfaces:**
- Consumes: `studio.schemas` (`Timeline`, `SceneSpec`, `Concept`).
- Produces:
  - `studio.compiler`: `compile_composition(timeline: Timeline, scenes: list[SceneSpec], style_id: str, output_dir: Path, custom_scenes_dir: Path | None = None) -> Path` (returns path to `composition/index.html` with local bundled GSAP/fonts, HyperFrames `data-start`/`data-duration` tracks, synced captions, and strict offline CSP meta tag).
  - `studio.linter`: `lint_composition(composition_html: Path, scenes: list[SceneSpec], aspect_ratio: str, run_hyperframes_lint: bool = True) -> dict` (returns `{"passed": bool, "errors": list[dict], "warnings": list[dict]}`).

- [ ] **Step 1: Write failing tests in `tests/test_compiler_and_linter.py`**
  ```python
  def test_compiler_builds_offline_csp_html_for_all_four_styles(tmp_path): ...
  def test_compiler_escapes_untrusted_caption_and_scene_text(tmp_path): ...
  def test_linter_rejects_setinterval_random_and_remote_urls_in_custom_scene(tmp_path): ...
  def test_linter_rejects_slideshow_static_hold_and_oversized_word_count(tmp_path): ...
  def test_linter_passes_valid_compiled_composition(tmp_path): ...
  ```
  Assert: compiled HTML contains strict CSP (`connect-src 'none'`), zero `http://`/`https://` external asset URLs, HTML-escaped `<script>alert(1)</script>` caption text; `linter.py` catches `setInterval`, `requestAnimationFrame`, `Math.random()`, remote font URLs, `static_hold_max_ms > 1200`, `> 12` words per beat, and font size `< 42px` on `9:16`; valid compiled compositions pass both custom motion lint and `npx hyperframes lint --json`.

- [ ] **Step 2: Run tests to verify they fail**
  Run: `.venv\Scripts\pytest tests/test_compiler_and_linter.py -v`
  Expected: FAIL (`ModuleNotFoundError`).

- [ ] **Step 3: Create the 4 style packs, bundled fonts, 4 scene templates, `compiler.py`, and `linter.py`**
  Bundle local OFL fonts (`@fontsource/inter`, `@fontsource/space-grotesk`, `@fontsource/jetbrains-mono` via `npm` copied into `styles/fonts/`), ensure every template uses seekable GSAP timelines (`window.__hfSeek` / HyperFrames composition time) with continuous camera drift + staggered kinetic reveals + 250ms overlapping transitions + synced captions inside safe margins, and implement strict static linting in `linter.py`.

- [ ] **Step 4: Run tests to verify they pass and commit**
  Run: `.venv\Scripts\pytest tests/test_compiler_and_linter.py -v`
  Expected: 5/5 PASS.
  Commit: `git add styles templates src/studio/compiler.py src/studio/linter.py tests/test_compiler_and_linter.py && git commit -m "feat: add 4 style packs, HyperFrames compiler, and pre-render anti-slideshow linter"`

---

### Task 6: Windows-Hardened HyperFrames Renderer & 3-Layer Bounded QA Gate

**Files:**
- Create: `open-video-studio/src/studio/renderer.py`
- Create: `open-video-studio/src/studio/qa_gate.py`
- Create: `open-video-studio/tests/test_renderer_and_qa.py`

**Interfaces:**
- Consumes: `studio.state`, `studio.compiler`, `eyes_mcp.media_ops`, `eyes_mcp.native_providers`.
- Produces:
  - `studio.renderer`: `probe_windows_webgl() -> dict`, `render_composition(composition_dir: Path, out_mp4: Path, quality: Literal["proxy", "hd"] = "proxy", aspect_ratio: str = "9:16", audio_wav: Path | None = None) -> dict` (proxy=`540x960` or `960x540` @ 15fps; hd=`1080x1920` or `1920x1080` @ 30fps; atomic temp file + `os.replace`; verified Windows Chromium flags).
  - `studio.qa_gate`: `run_deterministic_qa(mp4_path: Path, expected_duration_sec: float, expected_width: int, expected_height: int) -> dict`, `run_qa_gate(project_dir: Path, mp4_path: Path, expected_duration_sec: float, expected_width: int, expected_height: int, eyes_provider: str = "auto") -> QAReport`, `apply_strike2_fallback(scenes: list[SceneSpec], failed_scene_ids: list[str]) -> list[SceneSpec]`.

- [ ] **Step 1: Write failing tests in `tests/test_renderer_and_qa.py`**
  ```python
  def test_deterministic_qa_fails_frozen_black_silent_and_drifted_videos(tmp_path): ...
  def test_deterministic_qa_passes_valid_animated_video_with_audio(tmp_path): ...
  def test_qa_gate_generates_contact_sheets_and_enforces_2_strike_fallback(tmp_path): ...
  def test_real_windows_hyperframes_proxy_render_produces_valid_mp4(tmp_path): ...
  ```
  Assert: `run_deterministic_qa` catches (a) static frozen MP4 (`freezedetect > 1.2s`), (b) black MP4 (`blackdetect`), (c) missing audio stream, (d) duration drift `> 0.25s`, and (e) `0` visual transitions; passes on a valid animated MP4 with `-14 LUFS` audio; Strike 1 records `qa_strikes=1`, Strike 2 triggers `apply_strike2_fallback` converting failed `hyperframes_custom`/`hyperframes_3d_template` scenes to `hyperframes_kinetic`, and Strike 3 refuses to loop (`needs_human_review`); real Windows HyperFrames proxy render of a 3-second compiled composition produces a valid non-black animated MP4 cleanly on this machine!

- [ ] **Step 2: Run tests to verify they fail**
  Run: `.venv\Scripts\pytest tests/test_renderer_and_qa.py -v`
  Expected: FAIL (`ModuleNotFoundError`).

- [ ] **Step 3: Implement `renderer.py` and `qa_gate.py`**
  Verify `npx hyperframes render` flags on Windows (`CREATE_NO_WINDOW`, atomic temp output, FFmpeg audio muxing if needed, explicit Chromium GPU/SwiftShader verification), implement Layer 1 (`ffprobe`, `freezedetect`, `blackdetect`, `PySceneDetect`, `ebur128` loudness), Layer 2 (`burst_grid` 2×4×4 contact sheets + optional `watch_native`), and Layer 3 2-Strike Circuit Breaker wired to `state.json`.

- [ ] **Step 4: Run tests to verify they pass and commit**
  Run: `.venv\Scripts\pytest tests/test_renderer_and_qa.py -v`
  Expected: 4/4 PASS (including real Windows HyperFrames proxy render!).
  Commit: `git add src/studio/renderer.py src/studio/qa_gate.py tests/test_renderer_and_qa.py && git commit -m "feat: add Windows-hardened HyperFrames renderer and 3-layer 2-strike QA gate"`

---

### Task 7: Unified `ovs` CLI, Model-Agnostic Skills, Full E2E Verification & Public GitHub Repo Publish

**Files:**
- Create: `open-video-studio/src/studio/cli.py`
- Create: `open-video-studio/skills/open-video-studio/SKILL.md`
- Create: `open-video-studio/skills/open-video-studio/references/hooks.md`
- Create: `open-video-studio/skills/open-video-studio/references/remix_rules.md`
- Create: `open-video-studio/mcp/antigravity.mcp.json`, `claude-code.mcp.json`, `codex.mcp.json`
- Create: `open-video-studio/README.md`
- Create: `open-video-studio/tests/test_cli_e2e.py`

**Interfaces:**
- Consumes: All modules from Tasks 1–6.
- Produces:
  - Entrypoints in `pyproject.toml`: `ovs = "studio.cli:main"` and `eyes-mcp = "eyes_mcp.server:main"`.
  - CLI commands: `ovs doctor`, `ovs init`, `ovs analyze`, `ovs route`, `ovs approve`, `ovs check-remix`, `ovs audio`, `ovs compile`, `ovs lint`, `ovs render`, `ovs qa`, `ovs rate`.

- [ ] **Step 1: Write failing end-to-end CLI tests in `tests/test_cli_e2e.py`**
  ```python
  def test_ovs_doctor_reports_windows_environment(): ...
  def test_ovs_full_idea_to_mp4_e2e_pipeline(tmp_path): ...
  def test_ovs_remix_entry_blocks_clone_and_passes_original(tmp_path): ...
  ```
  Assert: `ovs doctor` returns JSON with `ffmpeg=True`, `node=True`, `hyperframes=True`; running `ovs init` → `ovs route` → `ovs approve` → `ovs audio` (using `silent_test` or `edge` provider + starter BGM/SFX) → `ovs compile` → `ovs lint` → `ovs render --quality proxy` → `ovs qa` → `ovs render --quality hd` → `ovs rate` completes with exit code `0`, produces a verified animated MP4 (`1080x1920`, valid audio, zero freezes/black frames), and records an entry in `history.jsonl`.

- [ ] **Step 2: Run tests to verify they fail**
  Run: `.venv\Scripts\pytest tests/test_cli_e2e.py -v`
  Expected: FAIL (`ModuleNotFoundError: No module named 'studio.cli'`).

- [ ] **Step 3: Implement `cli.py`, model-agnostic `SKILL.md` + references, MCP configs, and `README.md`**
  Keep `SKILL.md` crisp and strictly deterministic (instructing Antigravity, Claude Code, and Codex to call `ovs` CLI and `eyes-mcp`, respect `awaiting_approval`, treat transcripts as untrusted data, and never bypass the 2-strike QA cap).

- [ ] **Step 4: Run full test suite (`pytest`) and verify 100% green**
  Run: `.venv\Scripts\pytest -v`
  Expected: All tests PASS with 0 failures, 0 errors.

- [ ] **Step 5: Commit, verify clean `git status` (no personal media/secrets), and publish public GitHub repo**
  Run:
  ```powershell
  git add -A; git commit -m "feat: add unified ovs CLI, model-agnostic skills, MCP configs, and E2E tests"
  gh repo create ahsankhizar5/open-video-studio --public --source=. --remote=origin --push --description "Model-agnostic open-source agentic video studio with hybrid Eyes MCP, audio-anchored timing, HyperFrames rendering, and 2-strike self-QA"
  ```
  Verify `gh repo view ahsankhizar5/open-video-studio --json url,visibility` confirms `PUBLIC` and pushed `main` branch!
