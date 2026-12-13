"""Tiny WaAPI client: read .env and call a WaAPI instance action (standard library only)."""
import json
import os
import urllib.error
import urllib.request


def load_env(path=".env"):
    """Read KEY=VALUE lines from .env into os.environ (no extra package)."""
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip().strip('"'))


def call(action, body):
    url = (f"https://waapi.app/api/v1/instances/"
           f"{os.environ['WAAPI_INSTANCE_ID']}/client/action/{action}")
    req = urllib.request.Request(
        url, data=json.dumps(body).encode(), method="POST",
        headers={"authorization": f"Bearer {os.environ['WAAPI_TOKEN']}",
                 "content-type": "application/json",
                 "accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as e:
        # Raise (not exit) so the bot logs it and keeps polling. Never prints the token.
        detail = e.read().decode(errors="replace")[:300]
        raise RuntimeError(f"WaAPI {action} failed: HTTP {e.code} {detail}") from None