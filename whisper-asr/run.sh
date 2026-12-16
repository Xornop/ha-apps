#!/bin/bash

echo "==============================================="
echo "[Whisper ASR] run.sh is executing!"
echo "==============================================="

OPTIONS_FILE="/data/options.json"

# Read an option from options.json, with a default. Python is in the image
# already, so no jq (and no apt-get at build time) is needed.
opt() {
    python3 - "$OPTIONS_FILE" "$1" "$2" <<'PY'
import json, sys
path, key, default = sys.argv[1:]
try:
    value = json.load(open(path)).get(key)
except Exception:
    value = None
print(default if value in (None, "") else value)
PY
}

if [ -f "$OPTIONS_FILE" ]; then
    echo "[Whisper ASR] Reading configuration from HA addon options..."
else
    echo "[Whisper ASR] No options.json found, using defaults..."
fi
ASR_MODEL=$(opt ASR_MODEL small)
ASR_ENGINE=$(opt ASR_ENGINE faster_whisper)
ASR_COMPUTE_TYPE=$(opt ASR_COMPUTE_TYPE int8)
WHISPER_LANG=$(opt WHISPER_LANG ja)
WHISPER_TASK=$(opt WHISPER_TASK translate)
ASR_PORT=$(opt ASR_PORT 9001)

export LOG_LEVEL="debug"
export ASR_MODEL_PATH="/data/models"
export ASR_MODEL="${ASR_MODEL}"
export ASR_ENGINE="${ASR_ENGINE}"
export ASR_COMPUTE_TYPE="${ASR_COMPUTE_TYPE}"
export WHISPER_LANG="${WHISPER_LANG}"
export WHISPER_TASK="${WHISPER_TASK}"
export ASR_PORT="${ASR_PORT}"

echo "[Whisper ASR] Starting with:"
echo "  Model:        $ASR_MODEL"
echo "  Engine:       $ASR_ENGINE"
echo "  Compute type: $ASR_COMPUTE_TYPE"
echo "  Language:     $WHISPER_LANG"
echo "  Task:         $WHISPER_TASK"
echo "  Port:         $ASR_PORT"
echo "[Whisper ASR] ASR webservice will be available on port $ASR_PORT"

echo "[Whisper ASR] Checking entrypoint..."
cat /entrypoint.sh 2>/dev/null || echo "no entrypoint.sh"
ls / | grep -i entry 2>/dev/null
which uvicorn 2>/dev/null
which python3 2>/dev/null

exec /app/.venv/bin/uvicorn app.webservice:app --host 0.0.0.0 --port "${ASR_PORT}" --log-level debug
