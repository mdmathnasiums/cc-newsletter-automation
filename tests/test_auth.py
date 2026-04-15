import json
import time
import pytest
from unittest.mock import patch, MagicMock

from auth import load_tokens, save_tokens, is_token_valid, refresh_access_token


def test_load_tokens_returns_none_when_file_missing():
    result = load_tokens("/tmp/nonexistent_cc_tokens_xyz.json")
    assert result is None


def test_save_and_load_tokens(tmp_path):
    token_file = str(tmp_path / "tokens.json")
    tokens = {
        "access_token": "abc123",
        "refresh_token": "def456",
        "expires_at": time.time() + 3600,
    }
    save_tokens(tokens, token_file)
    loaded = load_tokens(token_file)
    assert loaded["access_token"] == "abc123"
    assert loaded["refresh_token"] == "def456"


def test_is_token_valid_when_not_expired():
    tokens = {"expires_at": time.time() + 3600}
    assert is_token_valid(tokens) is True


def test_is_token_valid_when_expired():
    tokens = {"expires_at": time.time() - 60}
    assert is_token_valid(tokens) is False


def test_is_token_valid_when_expiring_soon():
    # Tokens expiring within 60 seconds are treated as invalid
    tokens = {"expires_at": time.time() + 30}
    assert is_token_valid(tokens) is False


def test_is_token_valid_returns_false_for_none():
    assert is_token_valid(None) is False


def test_refresh_access_token_updates_tokens(tmp_path):
    token_file = str(tmp_path / "tokens.json")
    old_tokens = {
        "access_token": "old_access",
        "refresh_token": "old_refresh",
        "expires_at": time.time() - 60,
    }
    save_tokens(old_tokens, token_file)

    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "access_token": "new_access",
        "refresh_token": "new_refresh",
        "expires_in": 7200,
    }

    with patch("auth.requests.post", return_value=mock_response):
        new_tokens = refresh_access_token(old_tokens, "client_id", "client_secret", token_file)

    assert new_tokens["access_token"] == "new_access"
    assert new_tokens["refresh_token"] == "new_refresh"
    assert new_tokens["expires_at"] > time.time()


def test_refresh_access_token_raises_on_failure(tmp_path):
    token_file = str(tmp_path / "tokens.json")
    old_tokens = {"refresh_token": "old_refresh", "expires_at": 0}

    mock_response = MagicMock()
    mock_response.status_code = 401
    mock_response.text = "Unauthorized"

    with patch("auth.requests.post", return_value=mock_response):
        with pytest.raises(RuntimeError, match="Token refresh failed"):
            refresh_access_token(old_tokens, "client_id", "client_secret", token_file)


from auth import get_access_token


def test_get_access_token_returns_token_when_valid(tmp_path):
    token_file = str(tmp_path / "tokens.json")
    tokens = {
        "access_token": "valid_token",
        "refresh_token": "refresh_token",
        "expires_at": time.time() + 3600,
    }
    save_tokens(tokens, token_file)
    result = get_access_token("client_id", "client_secret", token_file)
    assert result == "valid_token"


def test_get_access_token_refreshes_when_expired(tmp_path):
    token_file = str(tmp_path / "tokens.json")
    tokens = {
        "access_token": "old_token",
        "refresh_token": "old_refresh",
        "expires_at": time.time() - 60,
    }
    save_tokens(tokens, token_file)

    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "access_token": "refreshed_token",
        "refresh_token": "new_refresh",
        "expires_in": 7200,
    }

    with patch("auth.requests.post", return_value=mock_response):
        result = get_access_token("client_id", "client_secret", token_file)

    assert result == "refreshed_token"
