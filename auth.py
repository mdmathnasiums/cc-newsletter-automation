import json
import os
import time
import requests


def load_tokens(token_file: str) -> dict | None:
    path = os.path.expanduser(token_file)
    if not os.path.exists(path):
        return None
    with open(path, "r") as f:
        return json.load(f)


def save_tokens(tokens: dict, token_file: str) -> None:
    path = os.path.expanduser(token_file)
    with open(path, "w") as f:
        json.dump(tokens, f)


def is_token_valid(tokens: dict | None) -> bool:
    if tokens is None:
        return False
    return tokens.get("expires_at", 0) > time.time() + 60


def refresh_access_token(
    tokens: dict, client_id: str, client_secret: str, token_file: str
) -> dict:
    from config import CC_TOKEN_URL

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
