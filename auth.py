import json
import os
import stat
import tempfile
import time
import requests

import urllib.parse
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler

from config import CC_TOKEN_URL, CC_AUTH_URL, CC_REDIRECT_URI, CC_TOKEN_FILE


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


def get_access_token(
    client_id: str, client_secret: str, token_file: str = CC_TOKEN_FILE
) -> str:
    tokens = load_tokens(token_file)
    if is_token_valid(tokens):
        return tokens["access_token"]
    if tokens is not None:
        print("Access token expired. Refreshing...")
        tokens = refresh_access_token(tokens, client_id, client_secret, token_file)
        return tokens["access_token"]
    print("No token file found. Starting one-time OAuth flow...")
    tokens = run_oauth_flow(client_id, client_secret, token_file)
    return tokens["access_token"]


def run_oauth_flow(client_id: str, client_secret: str, token_file: str) -> dict:
    import secrets
    state = secrets.token_urlsafe(16)
    params = {
        "client_id": client_id,
        "redirect_uri": CC_REDIRECT_URI,
        "response_type": "code",
        "scope": "campaign_data contact_data offline_access",
        "state": state,
    }
    auth_url = f"{CC_AUTH_URL}?{urllib.parse.urlencode(params)}"
    print("Opening browser for authorization...")
    webbrowser.open(auth_url)

    code_holder = {}

    class CallbackHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            parsed = urllib.parse.urlparse(self.path)
            params = urllib.parse.parse_qs(parsed.query)
            if "code" in params:
                code_holder["code"] = params["code"][0]
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Authorization complete. You can close this tab.")

        def log_message(self, format, *args):
            pass  # suppress server logs

    server = HTTPServer(("localhost", 8080), CallbackHandler)
    print("Waiting for authorization callback on http://localhost:8080/callback ...")
    while "code" not in code_holder:
        server.handle_request()

    response = requests.post(
        CC_TOKEN_URL,
        data={
            "grant_type": "authorization_code",
            "code": code_holder["code"],
            "redirect_uri": CC_REDIRECT_URI,
        },
        auth=(client_id, client_secret),
    )
    if response.status_code != 200:
        raise RuntimeError(
            f"Token exchange failed: {response.status_code} {response.text}"
        )
    data = response.json()
    tokens = {
        "access_token": data["access_token"],
        "refresh_token": data["refresh_token"],
        "expires_at": time.time() + data["expires_in"],
    }
    save_tokens(tokens, token_file)
    print(f"Tokens saved to {os.path.expanduser(token_file)}")
    return tokens
