# Changelog

## 2.0.1

### Upstream [2.0.1](https://github.com/ahmetoner/whisper-asr-webservice/blob/main/CHANGELOG.md)

#### Fixed

- The `whisperx` engine failing to start in the Docker images because `libgomp` was missing

### Upstream [2.0.0](https://github.com/ahmetoner/whisper-asr-webservice/blob/main/CHANGELOG.md)

#### Added

- OpenAI-compatible API: `/v1/audio/transcriptions`, `/v1/audio/translations` and `/v1/models`, with every response format including `verbose_json` and `diarized_json`, word timestamps, streaming and OpenAI's error format, so the OpenAI SDKs and applications built for OpenAI work by changing the base URL
- `Authorization: Bearer` authentication with `API_KEY`, next to the `X-API-Key` header
- `CORS_ALLOW_ORIGINS` to allow browser-based applications on other origins to call the API
- `ROOT_PATH` to serve the service behind a reverse proxy under a path prefix, including the documentation and Swagger UI
- `ASR_VAD_THRESHOLD`, `ASR_VAD_MIN_SILENCE_MS` and `ASR_VAD_SPEECH_PAD_MS` to tune voice activity detection; the threshold also applies to WhisperX, which drops the start or end of some non-English audio with its default
- `ASR_PROMPT_RESET_ON_TEMPERATURE` to keep punctuation and capitalization on long recordings
- `ASR_CONDITION_ON_PREVIOUS_TEXT` to stop Whisper from skipping speech at the end of a file, such as an outro after the main content
- `vad_filter` for `/detect-language`, so the language is detected from speech instead of leading silence
- `ASR_CPU_THREADS` to use more CPU cores; `faster_whisper` and `whisperx` use 4 threads by default
- GPU Docker image for ARM64, e.g. NVIDIA DGX and Grace, with PyTorch built for CUDA 12.9; only the `openai_whisper` engine can use the GPU there, so it is the default on these systems

#### Breaking

See the [upgrade guide](https://ahmetoner.github.io/whisper-asr-webservice/migration/) for what to check when upgrading from v1.

- Docker images no longer include the `ffmpeg` binary; audio is decoded in-process with PyAV
- `/asr?output=json` returns the same structure for every engine, following OpenAI's `verbose_json` format; `language` is now a name such as `english`
- `SUBTITLE_MAX_LINE_WIDTH` and `SUBTITLE_MAX_LINE_COUNT` are unset by default, so subtitles contain one cue per segment
- The default engine is `faster_whisper` instead of `openai_whisper`; set `ASR_ENGINE=openai_whisper` to keep the previous engine

#### Changed

- Audio is decoded in-process with PyAV instead of an `ffmpeg` subprocess, so running from source no longer requires FFmpeg
- Removed the `ffmpeg-python` dependency and the FFmpeg build layer from the Docker images
- All engines share one set of output writers, and the `SUBTITLE_*` settings apply to every engine
- `/asr` and `/detect-language` are documented as the legacy API
- The documentation explains how to run offline with cached models, including WhisperX
- The documentation lists the distilled models and explains how to use custom and fine-tuned models
- `/detect-language` no longer rounds the WhisperX confidence to two decimals
- The project uses uv instead of Poetry: `uv sync` installs the CPU build of PyTorch, `uv sync --no-group cpu --group cuda` the CUDA build, and locking and Docker builds are much faster
- The CPU Docker image no longer includes `pip`
- The CPU Docker image is based on Debian 13 instead of Debian 12, which has far fewer known vulnerabilities

#### Fixed

- WhisperX subtitles missing the spaces between words, and merging many segments into one subtitle
- `word_timestamps` missing from the Swagger UI with the `openai_whisper` engine, which supports it
- Installing without extras failing on macOS and arm64 because the CUDA build of PyTorch was selected
- Transcription with more than 4 CPU threads being several times slower because the model was loaded in a thread that exits

### Upstream [1.11.0](https://github.com/ahmetoner/whisper-asr-webservice/blob/main/CHANGELOG.md)

#### Added

- API test suite and a CI workflow running ruff and pytest
- `ASR_BEAM_SIZE`, `ASR_BATCH_SIZE` and `ASR_VAD_FILTER` environment variables
- `MODEL_UNLOAD_AFTER_REQUEST` environment variable to unload the model as soon as each request finishes
- `MAX_UPLOAD_SIZE_MB` and `MAX_PENDING_REQUESTS` limits that reject oversized uploads (413) and excess requests (503); both are off by default
- `/health` endpoint for container health checks, public even when `API_KEY` is set
- Docker images define a `HEALTHCHECK` that uses the `/health` endpoint
- Docker images carry OCI labels: title, description, version, revision, creation time, license, documentation and source URLs
- Logging with timestamps and a `LOG_LEVEL` setting: startup configuration, model loading and every request with its duration at `INFO`, and decoding times and engine options at `DEBUG`
- Optional API key authentication with the `API_KEY` environment variable
- GitHub release is created automatically when a version tag's Docker images are published successfully
- Docker images can run as a non-root user (`--user`) with `XDG_CACHE_HOME` pointing to a writable cache directory; `ASR_MODEL_PATH` now defaults to `$XDG_CACHE_HOME/whisper`
- Request flow diagram in the README and the development guide
- Trivy vulnerability scans on pull requests and before publishing images: fixable HIGH/CRITICAL findings fail the pipeline, MEDIUM findings produce a warning
- Per-architecture Docker image tags (`<version>-amd64`, `<version>-arm64`, `<version>-gpu-amd64`); arm64 images are built on native runners instead of under emulation

#### Changed

- The service starts accepting connections immediately and loads the model in the background; `/health` returns 503 with `{"status": "loading"}` until the model is ready, and requests sent meanwhile wait for it
- Upgraded
  - Python requirement to >=3.12,<3.14
  - Poetry to v2.5.2
  - PyTorch to v2.8.0 (CUDA builds now use CUDA 12.8, adding RTX 50xx / Blackwell `sm_120` support)
  - whisperx to v3.8.6 and pyannote-audio to v4.1.1
  - fastapi to v0.165.0
  - uvicorn to v0.54.0
  - python-multipart to v0.0.34
  - tqdm to v4.70.1
  - llvmlite to v0.50.0
  - numba to v0.68.1
  - GitHub Actions to their latest major versions
- WhisperX diarization now uses `pyannote/speaker-diarization-community-1`; accept its conditions on Hugging Face
- Only the selected ASR engine is imported at startup, reducing startup time and memory use
- Docker images use the FFmpeg n9.1 build layer
- Refreshed locked dependencies to pick up security fixes (aiohttp, certifi, filelock, lightning, nltk, pillow, urllib3 and more)
- CPU Docker image is based on `python:3.12-slim-bookworm`
- Docker images include the FFmpeg license (LGPL v2.1+) at `/usr/local/share/doc/ffmpeg`
- Docker images no longer include development dependencies, and dependencies are installed in their own layer so rebuilds after code changes are faster
- Docker images are built in a separate stage and no longer contain Poetry, its dependencies or download caches, making them several GB smaller
- Rewrote the README and documentation, adding the API reference, a complete configuration table and the development guide

#### Fixed

- Model being unloaded right after a request that took longer than `MODEL_IDLE_TIMEOUT`
- WhisperX crash loop at startup (`Weights only load failed`) caused by lightning 2.6 with pyannote-audio 3.x
- Model failing to reload after `MODEL_IDLE_TIMEOUT` unloaded it, especially with WhisperX
- `initial_prompt` causing HTTP 500 with the WhisperX engine
- WhisperX diarization ignoring `min_speakers` and `max_speakers`
- `/detect-language` returning the confidence of the wrong language with the openai_whisper engine
- Empty transcripts for M4A/MP4/MOV files that store their index at the end of the file
- Undecodable, empty or malformed raw (`encode=false`) uploads now return HTTP 400
- `/asr` responses now use a `Content-Type` matching the requested `output` format
- Swagger UI showing a text field instead of a file picker for `audio_file` in Docker images
- Server becoming unresponsive, including `/docs`, while a transcription is running
- Missing contact URL in the OpenAPI metadata

#### Security

- CPU Docker image base switched to `python:3.12-slim-bookworm`, reducing OS package findings reported by Trivy from 21 critical / 688 high to 2 critical / 99 high
- CPU Docker image applies Debian security updates at build time
- Upgraded the system pip in the CPU Docker image, which bundles urllib3 and certifi, fixing
  - GHSA-6q48-6c7w-9gw2
  - CVE-2025-50181
  - CVE-2025-66418
  - CVE-2025-66471
  - CVE-2026-21441
  - CVE-2026-44431
  - CVE-2026-97687
  - CVE-2026-97689
- Upgraded the FFmpeg build layer from n7.1 to n9.1, which includes upstream FFmpeg security fixes
- Upgraded torch to v2.8.0, fixing
  - CVE-2025-3730
- Upgraded aiohttp to v3.14.5, fixing
  - CVE-2026-111063
  - CVE-2026-111064
  - CVE-2026-111065
  - CVE-2026-111066
  - CVE-2026-111748
  - CVE-2026-111749
  - CVE-2026-111750
  - CVE-2026-123817
  - CVE-2026-128124
  - CVE-2026-128125
  - CVE-2026-128126
  - CVE-2026-128127
  - CVE-2026-128128
  - CVE-2026-128129
  - CVE-2026-128130
  - CVE-2026-128131
  - CVE-2026-128132
- Upgraded certifi to v2026.11.20, fixing
  - GHSA-6q48-6c7w-9gw2
- Upgraded filelock to v4.3.0, fixing
  - CVE-2026-112907
  - CVE-2026-112908
  - CVE-2026-112909
  - CVE-2026-112910
  - CVE-2026-112911
  - CVE-2026-112913
  - CVE-2026-112915
  - CVE-2026-112935
  - CVE-2026-112936
  - CVE-2026-112938
  - CVE-2026-112939
  - CVE-2026-112940
- Upgraded lightning to v2.6.6, fixing
  - CVE-2026-58659
- Upgraded mako to v1.4.3, fixing
  - CVE-2026-102991
- Upgraded multidict to v7.2.1, fixing
  - CVE-2026-104874
- Upgraded nltk to v3.10.4, fixing
  - CVE-2026-12876
  - CVE-2026-71513
  - CVE-2026-71514
  - CVE-2026-78680
  - CVE-2026-78681
  - CVE-2026-78682
  - CVE-2026-79657
  - CVE-2026-79674
  - CVE-2026-79675
  - CVE-2026-79676
  - CVE-2026-80206

… [read the rest](https://github.com/ahmetoner/whisper-asr-webservice/blob/main/CHANGELOG.md)

### Upstream [1.10.0](https://github.com/ahmetoner/whisper-asr-webservice/blob/main/CHANGELOG.md)

#### Changed

- Upgrade CUDA image to 12.9.2-cudnn-runtime-ubuntu24.04
- Upgraded
  - Python to v3.12
  - Poetry to v2.4.1
  - fastapi to v0.141.1
  - uvicorn to v0.52.1
  - python-multipart to v0.0.32
  - faster-whisper to v1.2.1
  - tqdm to v4.70.0
  - llvmlite to v0.48.0
  - numba to v0.66.0
  - whisperx to v3.4.5

### Upstream [1.9.1](https://github.com/ahmetoner/whisper-asr-webservice/blob/main/CHANGELOG.md)

#### Fixed

- Fixed Whisperx diarization pipeline initialization
- Fixed Whisperx language detection

### Upstream [1.9.0](https://github.com/ahmetoner/whisper-asr-webservice/blob/main/CHANGELOG.md)

#### Changed

- Upgraded
  - Poetry to v2.1.3
  - [openai/whisper](https://github.com/openai/whisper)@[v20250625](https://github.com/openai/whisper/releases/tag/v20250625)
  - [SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper) to [v1.1.1](https://github.com/SYSTRAN/faster-whisper/releases/tag/v1.1.1)
  - [whisperX](https://github.com/m-bain/whisperX)@[v3.4.2](https://github.com/m-bain/whisperX/releases/tag/v3.4.2)
  - torch to v2.7.1
  - torchaudio to v2.7.1
  - numpy to v2.2.6
  - fastapi to v0.115.14
  - uvicorn to v0.35.0
  - numba to v0.61.2

### Upstream [1.8.2](https://github.com/ahmetoner/whisper-asr-webservice/blob/main/CHANGELOG.md)

#### Changed

- Reduced GPU image size by using `nvidia/cuda:12.6.3-base-ubuntu22.04`

### Upstream [1.8.1](https://github.com/ahmetoner/whisper-asr-webservice/blob/main/CHANGELOG.md)

#### Fixed

- Fixed issues with Torch CUDA and cuDNN
- Updated Torch and Torchaudio dependencies for multi-architecture support

### Upstream [1.8.0](https://github.com/ahmetoner/whisper-asr-webservice/blob/main/CHANGELOG.md)

#### Added

- Added support for [whisperX](https://github.com/m-bain/whisperX)@[v3.1.1](https://github.com/m-bain/whisperX/releases/tag/v3.1.1)

#### Changed

- Upgraded Cuda GPU image to v12.6.3
- Upgraded dependencies
  - torch to v2.6.0
  - fastapi to v0.115.8
  - llvmlite to v0.44.0
  - numba to v0.61.0
  - ruff to v0.9.6
  - black to v25.1.0
  - mkdocs-material to v9.6.4
  - pymdown-extensions to v10.14.3

### Upstream [1.7.1](https://github.com/ahmetoner/whisper-asr-webservice/blob/main/CHANGELOG.md)

#### Fixed

- Fix JSON serialization of segments due to Faster Whisper v1.1.0 changes

… and 16 older upstream releases. [View all on GitHub](https://github.com/ahmetoner/whisper-asr-webservice/blob/main/CHANGELOG.md)
