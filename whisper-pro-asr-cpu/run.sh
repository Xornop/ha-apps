#!/bin/bash

echo "==============================================="
echo "[Whisper Pro ASR] run.sh is executing!"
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
if isinstance(value, bool):
    value = str(value).lower()
print(default if value in (None, "") else value)
PY
}

if [ -f "$OPTIONS_FILE" ]; then
    echo "[Whisper Pro ASR] Reading configuration from HA addon options..."
else
    echo "[Whisper Pro ASR] No options.json found, using defaults..."
fi
ASR_MODEL=$(opt ASR_MODEL Systran/faster-whisper-small)
ASR_DEVICE=$(opt ASR_DEVICE CPU)
ASR_COMPUTE_TYPE=$(opt ASR_COMPUTE_TYPE int8)
ASR_BEAM_SIZE=$(opt ASR_BEAM_SIZE 5)
ASR_BATCH_SIZE=$(opt ASR_BATCH_SIZE 1)
ENABLE_VOCAL_SEPARATION=$(opt ENABLE_VOCAL_SEPARATION false)
ENABLE_LD_PREPROCESSING=$(opt ENABLE_LD_PREPROCESSING true)
DEBUG=$(opt DEBUG false)

export ASR_MODEL="${ASR_MODEL}"
export ASR_DEVICE="${ASR_DEVICE}"
export ASR_COMPUTE_TYPE="${ASR_COMPUTE_TYPE}"
export ASR_BEAM_SIZE="${ASR_BEAM_SIZE}"
export ASR_BATCH_SIZE="${ASR_BATCH_SIZE}"
export ENABLE_VOCAL_SEPARATION="${ENABLE_VOCAL_SEPARATION}"
export ENABLE_LD_PREPROCESSING="${ENABLE_LD_PREPROCESSING}"
export DEBUG="${DEBUG}"
export WHISPER_TEMP_DIR="/tmp/whisper"

# Persist model cache across restarts via HA's persistent /data folder
# (the image has its own /app/model_cache folder, which is replaced by a link;
# without it the models were downloaded again every time the app was rebuilt).
mkdir -p /data/model_cache
if [ ! -L /app/model_cache ]; then
    rm -rf /app/model_cache
    ln -s /data/model_cache /app/model_cache
fi

echo "[Whisper Pro ASR] Starting with:"
echo "  Model:                 $ASR_MODEL"
echo "  Device:                $ASR_DEVICE"
echo "  Compute type:          $ASR_COMPUTE_TYPE"
echo "  Beam size:             $ASR_BEAM_SIZE"
echo "  Batch size:            $ASR_BATCH_SIZE"
echo "  Vocal separation:      $ENABLE_VOCAL_SEPARATION"
echo "  LD preprocessing:      $ENABLE_LD_PREPROCESSING"
echo "  Debug:                 $DEBUG"

echo "[Whisper Pro ASR] Locating entry point..."
ENTRY=""
for candidate in /app/whisper_pro_asr.py /whisper_pro_asr.py /app/whisper_server.py /whisper_server.py; do
    if [ -f "$candidate" ]; then
        ENTRY="$candidate"
        break
    fi
done

if [ -z "$ENTRY" ]; then
    echo "[Whisper Pro ASR] Entry point not found in common paths, searching filesystem..."
    ENTRY=$(find / -maxdepth 4 \( -name "whisper_pro_asr.py" -o -name "whisper_server.py" \) 2>/dev/null | head -n 1)
fi

if [ -n "$ENTRY" ]; then
    echo "[Whisper Pro ASR] Found entry point: $ENTRY"
    cd "$(dirname "$ENTRY")"
    exec python3 "$ENTRY"
else
    echo "[Whisper Pro ASR] ERROR: could not locate whisper_server.py automatically."
    echo "[Whisper Pro ASR] Filesystem listing of / and /app for debugging:"
    ls -la /
    ls -la /app 2>/dev/null
    echo "[Whisper Pro ASR] Sleeping to keep container alive for inspection..."
    sleep infinity
fi
