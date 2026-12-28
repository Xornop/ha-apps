#!/usr/bin/env python3
"""Home Assistant app launcher: turns /data/options.json into env vars,
then hands over to Simposter's own entrypoint."""
import json
import os

OPTIONS_FILE = "/data/options.json"
ENV_MAP = {
    "log_level": "LOG_LEVEL",
    "tmdb_api_key": "TMDB_API_KEY",
    "tvdb_api_key": "TVDB_API_KEY",
    "fanart_api_key": "FANART_API_KEY",
    "plex_url": "PLEX_URL",
    "plex_token": "PLEX_TOKEN",
    "jellyfin_url": "JELLYFIN_URL",
    "jellyfin_api_key": "JELLYFIN_API_KEY",
}

options = {}
if os.path.exists(OPTIONS_FILE):
    with open(OPTIONS_FILE, encoding="utf-8") as fh:
        options = json.load(fh)

for key, env in ENV_MAP.items():
    value = options.get(key)
    if value not in (None, ""):
        os.environ[env] = str(value)

for sub in ("output", "uploads", "assets", "settings", "logs"):
    os.makedirs(os.path.join("/config", sub), exist_ok=True)

print("[simposter-app] starting Simposter on port 8003", flush=True)
# Same command as the image's own CMD. --no-proxy-headers: Simposter (2.2.0 and
# later) reads X-Forwarded-For itself, only from the proxies you list there.
cmd = ["/usr/local/bin/docker-entrypoint.sh",
       "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8003",
       "--no-proxy-headers"]
os.execv(cmd[0], cmd)
