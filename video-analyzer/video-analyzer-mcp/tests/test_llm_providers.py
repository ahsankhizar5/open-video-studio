"""Tests for the free & multi-provider Vision/Text backend."""

import json
import os
from pathlib import Path
from unittest import mock

import pytest

from video_analyzer_mcp import analyze_video as av
from video_analyzer_mcp import llm_providers as lp


def _clear_provider_env(monkeypatch):
    for var in (
        "VIDEO_ANALYZER_PROVIDER",
        "VIDEO_ANALYZER_MODEL",
        "ANTHROPIC_API_KEY",
        "GEMINI_API_KEY",
        "GOOGLE_API_KEY",
        "GROQ_API_KEY",
        "OPENROUTER_API_KEY",
        "OPENAI_API_KEY",
        "OPENAI_BASE_URL",
    ):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setattr(lp, "_ENV_LOADED", True)


def test_provider_auto_detection_priority(monkeypatch):
    _clear_provider_env(monkeypatch)
    assert lp.detect_provider() == ""

    monkeypatch.setenv("OPENROUTER_API_KEY", "or-key")
    assert lp.detect_provider() == "openrouter"

    monkeypatch.setenv("GROQ_API_KEY", "groq-key")
    assert lp.detect_provider() == "groq"

    monkeypatch.setenv("GEMINI_API_KEY", "gem-key")
    assert lp.detect_provider() == "gemini"
    assert lp.active_model("gemini") == "gemini-2.5-flash"

    monkeypatch.setenv("ANTHROPIC_API_KEY", "ant-key")
    assert lp.detect_provider() == "anthropic"

    monkeypatch.setenv("VIDEO_ANALYZER_PROVIDER", "gemini")
    assert lp.detect_provider() == "gemini"


def test_gemini_vision_request_and_parsing(monkeypatch, tmp_path):
    _clear_provider_env(monkeypatch)
    monkeypatch.setenv("GEMINI_API_KEY", "fake-gemini-key")

    img = tmp_path / "shot.jpg"
    img.write_bytes(b"\xff\xd8\xff\xe0fakejpeg")

    captured = {}

    def fake_post(url, payload, headers, timeout=90.0, max_retries=4):
        captured["url"] = url
        captured["payload"] = payload
        return {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {
                                "text": "3D render. Red sports car on sunlit highway.\nON-SCREEN TEXT: TURBO BOOST"
                            }
                        ]
                    }
                }
            ]
        }

    monkeypatch.setattr(lp, "_post_json", fake_post)
    shot = av.Shot(number=1, start_time=0.0, end_time=2.5, frame_path=str(img))
    av.analyze_all_frames([shot], orientation="vertical")

    assert "generativelanguage.googleapis.com" in captured["url"]
    assert "gemini-2.5-flash:generateContent" in captured["url"]
    parts = captured["payload"]["contents"][0]["parts"]
    assert parts[0]["inline_data"]["mime_type"] == "image/jpeg"
    assert "vertical 9:16" in parts[1]["text"]
    assert shot.visual_description == "3D render. Red sports car on sunlit highway."
    assert shot.on_screen_text == "TURBO BOOST"


def test_groq_openai_compat_vision_and_content(monkeypatch, tmp_path):
    _clear_provider_env(monkeypatch)
    monkeypatch.setenv("GROQ_API_KEY", "fake-groq-key")

    img = tmp_path / "shot.png"
    img.write_bytes(b"\x89PNG\r\n\x1a\nfakepng")

    calls = []

    def fake_post(url, payload, headers, timeout=90.0, max_retries=4):
        calls.append((url, payload, headers))
        if isinstance(payload["messages"][0]["content"], list):
            return {
                "choices": [
                    {
                        "message": {
                            "content": "2D animation. Bright workshop.\nON-SCREEN TEXT: none"
                        }
                    }
                ]
            }
        return {
            "choices": [
                {
                    "message": {
                        "content": (
                            "KEY DETAILS: Quick engineering explainer.\n"
                            "READING LEVEL: Grade 6-8\n"
                            "STORY STRUCTURE: Problem-Solution"
                        )
                    }
                }
            ]
        }

    monkeypatch.setattr(lp, "_post_json", fake_post)
    shot = av.Shot(number=1, start_time=0.0, end_time=3.0, frame_path=str(img))
    av.analyze_all_frames([shot], orientation="horizontal")
    assert shot.visual_description == "2D animation. Bright workshop."
    assert shot.on_screen_text == ""
    assert calls[0][0] == "https://api.groq.com/openai/v1/chat/completions"
    assert calls[0][2]["Authorization"] == "Bearer fake-groq-key"

    kd, rl, ss = av.analyze_video_content(
        [av.TranscriptSegment(0.0, 3.0, "Here is how it works.")], [shot], "Demo"
    )
    assert kd == "Quick engineering explainer."
    assert rl == "Grade 6-8"
    assert ss == "Problem-Solution"


def test_offline_none_mode_requires_no_key(monkeypatch, tmp_path):
    _clear_provider_env(monkeypatch)
    monkeypatch.setenv("VIDEO_ANALYZER_PROVIDER", "none")

    shot = av.Shot(number=1, start_time=0.0, end_time=2.0, frame_path=str(tmp_path / "x.jpg"))
    out = av.analyze_all_frames([shot])
    assert out[0].visual_description == ""

    kd, rl, ss = av.analyze_video_content([], [shot], "Offline Demo")
    assert "Offline mode" in kd
    assert rl == ""
    assert ss == ""
