# Whisper Pro ASR

This App runs [ventura8/whisper-pro-asr](https://github.com/ventura8/Whisper-Pro-ASR) as a Home Assistant App. It's an ASR (Automatic Speech Recognition) webservice built for Bazarr, with dynamic chunking of long media files to keep memory usage stable regardless of file length.

This image is marketed primarily for Whisper Large-V3 on GPU/NPU hardware, but the model is fully configurable via `ASR_MODEL` and works on CPU with smaller models like `small` or `tiny` using `int8` compute.

> **Only using the CPU?** Install **Whisper Pro ASR (CPU)** instead: the same App on upstream's `cpu` edition, about 5 GB instead of 30 GB. This App uses the `full` edition, which includes CUDA, ROCm and Intel support.

**Status: experimental.** This App was built without direct access to the image's internals, so `run.sh` auto-detects the app's entry point at startup. If it fails to start, check the App logs — they will show a filesystem listing to help pinpoint the correct path, which can then be hardcoded into `run.sh`.

## Installation

1. In Home Assistant, navigate to **Settings → Apps → Install App**
2. Click on the **three dots** (top right) → **Repositories**
3. Add `https://github.com/Xornop/ha-apps`
4. Search for **Whisper Pro ASR** and install the App
5. Install takes a while (easily 20 minutes or more) and seems stuck at 0% all that time: Home Assistant shows no progress while it builds the App. The image is upstream's `full` edition, which is very large: about 9.5 GB to download and 30 GB of storage. If installation has failed, it will show in your logs, otherwise be patient!

## Settings

| Setting | Default | Description |
|---|---|---|
| `ASR_MODEL` | `Systran/faster-whisper-small` | Faster-whisper model ID from HuggingFace. Use `Systran/faster-whisper-tiny` for lowest memory, `Systran/faster-whisper-small` for a good balance, or `Systran/faster-whisper-large-v3` for best quality (GPU recommended). |
| `ASR_DEVICE` | `CPU` | `AUTO`, `CPU`, or `CUDA`. |
| `ASR_COMPUTE_TYPE` | `int8` | `AUTO`, `int8`, `float16`, or `float32`. `int8` uses the least memory and is recommended for CPU. |
| `ASR_BEAM_SIZE` | `5` | Search breadth during decoding. Lower = faster/less memory, higher = more accurate. |
| `ASR_BATCH_SIZE` | `1` | Parallel segment batching. Keep at `1` for CPU/single-device stability. |
| `ENABLE_VOCAL_SEPARATION` | `false` | Vocal isolation preprocessing (UVR/MDX-NET). Disabled by default to save memory on CPU-only systems. |
| `ENABLE_LD_PREPROCESSING` | `true` | Language detection preprocessing. |
| `DEBUG` | `false` | Enable verbose logging. |

## Configuring Bazarr

1. Open Bazarr → **Settings → Providers**
2. Add the **Whisper** provider (or "whisper-asr-webservice" if listed — this image is API-compatible)
3. Set the **endpoint** to:
   ```
   http://<your-HA-ip>:9000
   ```
4. Set timeouts very high (e.g. `54000` seconds) for long movies
5. Enable **"Pass video filename to Whisper"** if you want path-based volume mapping to work (only applies if Bazarr and this App share identical media paths, which is unlikely in a typical HA App setup — in that case it automatically falls back to receiving the uploaded audio from Bazarr, same as SubGen/whisper-asr-webservice)
6. Save

## Notes

- Model cache persists across restarts and rebuilds via `/data/model_cache` (the App's persistent storage).
- Upstream's check of a downloaded Faster-Whisper model wrongly demands `preprocessor_config.json`, which only the large-v3 models have, so since upstream 1.3.0 every other model (such as the default `small`) failed with `Could not provision Whisper`. The App leaves that file out of the check, so these models load again.
- On first start, the App downloads the selected model. This may take a while depending on model size.
- This is a third-party image not affiliated with SubGen or the official whisper-asr-webservice project. Behavior and stability are less established — treat this as an experiment, especially for very long files.
- If the App fails to start, check the logs for the filesystem listing that `run.sh` prints, find where `whisper_server.py` (or equivalent) actually lives, and update the `candidate` paths in `run.sh` accordingly.
