import json
import os
import stat
import tempfile
import time
import requests

from config import CC_TOKEN_URL


def load_tokens(token_file: str) -> dict | None:
    path = os.path.expanduser(token_file)
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r") as f:
            return json.load(f)
    except json.JSONDecodeError:
        print(f"Warning: token file {path} is corrupt. Will re-authenticate.")
        return None


def save_tokens(tokens: dict, token_file: str) -> None:
    path = os.path.expanduser(token_file)
    dir_name = os.path.dirname(path) or os.path.expanduser("~")
    fd, tmp_path = tempfile.mkstemp(dir=dir_name)
    try:
        os.chmod(tmp_path, stat.S_IRUSR | stat.S_IWUSR)  # 0o600
        with os.fdopen(fd, "w") as f:
            json.dump(tokens, f)
        os.replace(tmp_path, path)
    except Exception:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def is_token_valid(tokens: dict | None) -> bool:
    if tokens is None:
        return False
    return tokens.get("expires_at", 0) > time.time() + 60


def refresh_access_token(
    tokens: dict, client_id: str, client_secret: str, token_file: str
) -> dict:
    response = requests.post(
        CC_TOKEN_URL,
        data={
            "grant_type": "refresh_token",
            "refresh_token": tokens["refresh_token"],
        },
        auth=(client_id, client_secret),
    )
    if response.status_code != 200:
        raise RuntimeError(
            f"Token refresh failed: {response.status_code} {response.text}"
        )
    data = response.json()
    new_tokens = {
        "access_token": data["access_token"],
        "refresh_token": data["refresh_token"],
        "expires_at": time.time() + data["expires_in"],
    }
    save_tokens(new_tokens, token_file)
    return new_tokens
