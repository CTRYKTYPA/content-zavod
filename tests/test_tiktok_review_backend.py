from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlparse


MODULE_PATH = Path(__file__).resolve().parents[1] / "tiktok-review-site" / "review_backend.py"
SPEC = importlib.util.spec_from_file_location("review_backend", MODULE_PATH)
review_backend = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules["review_backend"] = review_backend
SPEC.loader.exec_module(review_backend)


def test_load_settings_uses_expected_defaults():
    settings = review_backend.load_settings({})
    assert settings.base_url == "http://127.0.0.1:8088"
    assert settings.redirect_uri == "http://127.0.0.1:8088/callback"
    assert settings.scope == "user.info.basic,video.publish"
    assert not settings.is_oauth_configured


def test_build_code_challenge_returns_sha256_hex():
    verifier = "abc123XYZ-._~"
    challenge = review_backend.build_code_challenge(verifier)
    assert len(challenge) == 64
    assert all(ch in "0123456789abcdef" for ch in challenge)


def test_build_authorize_url_contains_required_query_params():
    settings = review_backend.Settings(
        base_url="https://review.example.com",
        client_key="client_key_123",
        client_secret="secret_456",
        redirect_uri="https://review.example.com/callback",
        scope="user.info.basic,video.publish",
        session_cookie="rise_review_session",
    )
    url = review_backend.build_authorize_url(settings, "state_1", "challenge_1")
    parsed = urlparse(url)
    params = parse_qs(parsed.query)
    assert parsed.scheme == "https"
    assert parsed.netloc == "www.tiktok.com"
    assert parsed.path == "/v2/auth/authorize/"
    assert params["client_key"] == ["client_key_123"]
    assert params["response_type"] == ["code"]
    assert params["scope"] == ["user.info.basic,video.publish"]
    assert params["redirect_uri"] == ["https://review.example.com/callback"]
    assert params["state"] == ["state_1"]
    assert params["code_challenge"] == ["challenge_1"]
    assert params["code_challenge_method"] == ["S256"]
