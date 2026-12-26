"""
Multi-provider Vision & Text LLM backend for Video Analyzer.

Supports free-tier and open-standard alternatives alongside Anthropic Claude:
- gemini        : Google AI Studio free tier (GEMINI_API_KEY / GOOGLE_API_KEY)
                  Default model: gemini-2.5-flash (frontier multimodal vision, free tier)
- groq          : Groq free tier (GROQ_API_KEY)
                  Default model: meta-llama/llama-4-scout-17b-16e-instruct
- openrouter    : OpenRouter free tier (OPENROUTER_API_KEY)
                  Default model: qwen/qwen2.5-vl-72b-instruct:free
- openai_compat : Any OpenAI-compatible Vision endpoint (OPENAI_API_KEY + OPENAI_BASE_URL)
                  Works with GitHub Models, Ollama (http://localhost:11434/v1), LM Studio, etc.
- anthropic     : Original Anthropic Claude backend (ANTHROPIC_API_KEY)
- none          : Offline/no-AI mode (frame extraction + Whisper transcript + contact sheet only)

Selection order (override anytime with VIDEO_ANALYZER_PROVIDER):
    ANTHROPIC_API_KEY -> GEMINI_API_KEY / GOOGLE_API_KEY -> GROQ_API_KEY
    -> OPENROUTER_API_KEY -> OPENAI_API_KEY / OPENAI_BASE_URL
"""

from __future__ import annotations

import base64
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Optional

DEFAULT_MODELS = {
    "gemini": "gemini-2.5-flash",
    "groq": "meta-llama/llama-4-scout-17b-16e-instruct",
    "openrouter": "qwen/qwen2.5-vl-72b-instruct:free",
    "openai_compat": "gpt-4o-mini",
}

OPENAI_COMPAT_BASE_URLS = {
    "groq": "https://api.groq.com/openai/v1",
    "openrouter": "https://openrouter.ai/api/v1",
    "openai_compat": "https://api.openai.com/v1",
}

# Conservative default concurrency for free tiers to avoid instant 429 bursts.
DEFAULT_WORKERS = {
    "anthropic": 6,
    "gemini": 2,
    "groq": 2,
    "openrouter": 2,
    "openai_compat": 2,
    "none": 1,
}

_ENV_LOADED = False


def load_dotenv_files() -> None:
    """Load key=value pairs from local .env files without overwriting existing env vars."""
    global _ENV_LOADED
    if _ENV_LOADED:
        return
    _ENV_LOADED = True

    pkg_root = Path(__file__).resolve().parent.parent  # .../video-analyzer-mcp
    repo_root = pkg_root.parent                        # .../video-analyzer
    candidates = [
        Path.cwd() / ".env",
        pkg_root / ".env",
        repo_root / ".env",
    ]
    seen = set()
    for env_path in candidates:
        try:
            resolved = env_path.resolve()
        except OSError:
            continue
        if resolved in seen or not resolved.is_file():
            continue
        seen.add(resolved)
        try:
            for raw_line in resolved.read_text(encoding="utf-8").splitlines():
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                if line.startswith("export "):
                    line = line[7:].strip()
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip()
                if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
                    value = value[1:-1]
                if key and key not in os.environ and value:
                    os.environ[key] = value
        except OSError:
            continue


def detect_provider() -> str:
    """Determine which LLM provider to use based on environment variables."""
    load_dotenv_files()

    explicit = (os.environ.get("VIDEO_ANALYZER_PROVIDER") or "").strip().lower()
    if explicit:
        aliases = {
            "google": "gemini",
            "google-ai": "gemini",
            "claude": "anthropic",
            "openai": "openai_compat",
            "ollama": "openai_compat",
            "local": "openai_compat",
            "off": "none",
            "offline": "none",
        }
        return aliases.get(explicit, explicit)

    if os.environ.get("ANTHROPIC_API_KEY"):
        return "anthropic"
    if os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"):
        return "gemini"
    if os.environ.get("GROQ_API_KEY"):
        return "groq"
    if os.environ.get("OPENROUTER_API_KEY"):
        return "openrouter"
    if os.environ.get("OPENAI_API_KEY") or os.environ.get("OPENAI_BASE_URL"):
        return "openai_compat"
    return ""


def active_model(provider: Optional[str] = None) -> str:
    """Return the configured model name for the active provider."""
    provider = provider or detect_provider()
    override = (os.environ.get("VIDEO_ANALYZER_MODEL") or "").strip()
    if override:
        return override
    return DEFAULT_MODELS.get(provider, "")


def recommended_workers(provider: Optional[str] = None) -> int:
    """Return worker count (respecting VIDEO_ANALYZER_FRAME_WORKERS if set)."""
    explicit = os.environ.get("VIDEO_ANALYZER_FRAME_WORKERS")
    if explicit:
        return max(1, int(explicit))
    provider = provider or detect_provider()
    return DEFAULT_WORKERS.get(provider, 2)


def _missing_key_error() -> ValueError:
    return ValueError(
        "No Vision API key configured. Set one of these in video-analyzer/.env or your environment:\n"
        "  - GEMINI_API_KEY      (FREE tier at https://aistudio.google.com/apikey — recommended)\n"
        "  - GROQ_API_KEY        (FREE tier at https://console.groq.com/keys)\n"
        "  - OPENROUTER_API_KEY  (FREE tier at https://openrouter.ai/keys)\n"
        "  - ANTHROPIC_API_KEY   (Paid Claude API)\n"
        "Or run with --no-ai (or VIDEO_ANALYZER_PROVIDER=none) for local frame extraction + Whisper transcript."
    )


def _post_json(url: str, payload: dict, headers: dict, timeout: float = 90.0, max_retries: int = 4) -> dict:
    """POST JSON with automatic retry/backoff on 429 and transient 5xx responses."""
    body = json.dumps(payload).encode("utf-8")
    req_headers = {"Content-Type": "application/json", **headers}

    last_err: Optional[Exception] = None
    for attempt in range(max_retries + 1):
        req = urllib.request.Request(url, data=body, headers=req_headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                return json.loads(raw)
        except urllib.error.HTTPError as e:
            err_body = ""
            try:
                err_body = e.read().decode("utf-8", errors="replace")[:500]
            except Exception:
                pass
            last_err = RuntimeError(f"HTTP {e.code} from {url.split('?')[0]}: {err_body}")
            if e.code in (429, 500, 502, 503, 504) and attempt < max_retries:
                retry_after = e.headers.get("Retry-After") if e.headers else None
                try:
                    delay = float(retry_after) if retry_after else min(30.0, 2.5 * (2 ** attempt))
                except ValueError:
                    delay = min(30.0, 2.5 * (2 ** attempt))
                time.sleep(delay)
                continue
            raise last_err from e
        except (urllib.error.URLError, TimeoutError) as e:
            last_err = RuntimeError(f"Network error calling {url.split('?')[0]}: {e}")
            if attempt < max_retries:
                time.sleep(min(20.0, 2.0 * (2 ** attempt)))
                continue
            raise last_err from e

    raise last_err or RuntimeError("LLM request failed")


def _call_gemini(prompt: str, max_tokens: int, image_b64: Optional[str] = None,
                 media_type: str = "image/jpeg") -> str:
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is required for Gemini provider")

    model = active_model("gemini")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"

    parts = []
    if image_b64:
        parts.append({"inline_data": {"mime_type": media_type, "data": image_b64}})
    parts.append({"text": prompt})

    payload = {
        "contents": [{"parts": parts}],
        "generationConfig": {
            "maxOutputTokens": max_tokens,
            "temperature": 0.2,
        },
    }
    data = _post_json(url, payload, headers={})
    candidates = data.get("candidates") or []
    if not candidates:
        return ""
    out_parts = ((candidates[0].get("content") or {}).get("parts")) or []
    return "".join(p.get("text", "") for p in out_parts if isinstance(p, dict)).strip()


def _call_openai_compat(provider: str, prompt: str, max_tokens: int,
                        image_b64: Optional[str] = None, media_type: str = "image/jpeg") -> str:
    if provider == "groq":
        api_key = os.environ.get("GROQ_API_KEY", "")
        base_url = os.environ.get("GROQ_BASE_URL", OPENAI_COMPAT_BASE_URLS["groq"])
    elif provider == "openrouter":
        api_key = os.environ.get("OPENROUTER_API_KEY", "")
        base_url = os.environ.get("OPENROUTER_BASE_URL", OPENAI_COMPAT_BASE_URLS["openrouter"])
    else:
        api_key = os.environ.get("OPENAI_API_KEY", "")
        base_url = os.environ.get("OPENAI_BASE_URL", OPENAI_COMPAT_BASE_URLS["openai_compat"])

    base_url = base_url.rstrip("/")
    is_local = "localhost" in base_url or "127.0.0.1" in base_url
    if not api_key and not is_local:
        raise ValueError(f"API key is required for provider '{provider}'")

    model = active_model(provider)
    if image_b64:
        content = [
            {"type": "image_url", "image_url": {"url": f"data:{media_type};base64,{image_b64}"}},
            {"type": "text", "text": prompt},
        ]
    else:
        content = prompt

    headers = {}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    if provider == "openrouter":
        headers["HTTP-Referer"] = "https://github.com/BrightWayAI/video-analyzer"
        headers["X-Title"] = "Video Analyzer"

    payload = {
        "model": model,
        "max_tokens": max_tokens,
        "temperature": 0.2,
        "messages": [{"role": "user", "content": content}],
    }
    data = _post_json(f"{base_url}/chat/completions", payload, headers=headers)
    choices = data.get("choices") or []
    if not choices:
        return ""
    msg = choices[0].get("message") or {}
    msg_content = msg.get("content")
    if isinstance(msg_content, str):
        return msg_content.strip()
    if isinstance(msg_content, list):
        return "".join(
            part.get("text", "") for part in msg_content if isinstance(part, dict)
        ).strip()
    return ""


def encode_image(frame_path: str) -> tuple[str, str]:
    """Read an image file and return (base64_str, media_type)."""
    with open(frame_path, "rb") as f:
        image_data = base64.standard_b64encode(f.read()).decode("utf-8")
    ext = Path(frame_path).suffix.lower()
    media_type = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".gif": "image/gif",
        ".webp": "image/webp",
    }.get(ext, "image/jpeg")
    return image_data, media_type


def generate_text(
    prompt: str,
    max_tokens: int = 2048,
    image_path: Optional[str] = None,
    anthropic_client=None,
    claude_text_fn=None,
) -> str:
    """Call whichever Vision/Text provider is configured."""
    provider = detect_provider()
    if not provider:
        raise _missing_key_error()
    if provider == "none":
        return ""

    image_b64 = None
    media_type = "image/jpeg"
    if image_path:
        image_b64, media_type = encode_image(image_path)

    if provider == "anthropic":
        if anthropic_client is None or claude_text_fn is None:
            import anthropic as _anthropic
            api_key = os.environ.get("ANTHROPIC_API_KEY")
            if not api_key:
                raise ValueError("ANTHROPIC_API_KEY environment variable is required")
            anthropic_client = _anthropic.Anthropic(api_key=api_key)
        if image_b64:
            content = [
                {
                    "type": "image",
                    "source": {"type": "base64", "media_type": media_type, "data": image_b64},
                },
                {"type": "text", "text": prompt},
            ]
        else:
            content = prompt
        if claude_text_fn is not None:
            return claude_text_fn(anthropic_client, content, max_tokens)
        resp = anthropic_client.messages.create(
            model=os.environ.get("VIDEO_ANALYZER_MODEL", "claude-sonnet-5-5"),
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": content}],
        )
        return "".join(b.text for b in resp.content if b.type == "text").strip()

    if provider == "gemini":
        return _call_gemini(prompt, max_tokens=max_tokens, image_b64=image_b64, media_type=media_type)

    if provider in ("groq", "openrouter", "openai_compat"):
        return _call_openai_compat(
            provider, prompt, max_tokens=max_tokens, image_b64=image_b64, media_type=media_type
        )

    raise ValueError(
        f"Unknown VIDEO_ANALYZER_PROVIDER='{provider}'. "
        "Use one of: gemini, groq, openrouter, openai_compat, anthropic, none."
    )


def provider_summary() -> dict:
    """Human-readable status of the active Vision/Text backend."""
    provider = detect_provider()
    return {
        "provider": provider or "none_configured",
        "model": active_model(provider) if provider and provider != "anthropic" else (
            os.environ.get("VIDEO_ANALYZER_MODEL", "claude-sonnet-5-5") if provider == "anthropic" else ""
        ),
        "workers": recommended_workers(provider) if provider else 0,
    }
