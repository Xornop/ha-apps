# Changelog

## 1.6.4

### Upstream [1.6.4](https://github.com/ventura8/Whisper-Pro-ASR/releases/tag/v1.6.4)

#### Release v1.6.4 - CUDA transcription recovery and exception reporting

Isolated Faster-Whisper on CUDA now retries a native SIGABRT once in a fresh worker.
It checks previously delivered text, timestamps and word details before continuing without
duplicates. A mismatch, a shorter replay or a second abort fails the request.

Docker startup now checks the default Hugging Face Hub and Xet caches independently.
An unwritable cache gets a private fallback so a blocked mount no longer prevents
downloads to a writable model destination. Explicit paths and credentials stay in place.

Better Stack Logs gets two seconds to flush during normal shutdown. If delivery
fails, the service can exit while the uploader is waiting to retry.

Intel vocal separation now avoids starting an accelerator session when OpenVINO
lists only CPU. It reports the fallback and checks again on later work.

Better Stack receives the caught exception and traceback for handled HTTP 500 responses
and engine initialization failures. Isolated model load failures add up to eight worker
code locations. A recovered abort remains visible for diagnosis.
Reporting opt-outs are unchanged. Upload storage errors now return a generic HTTP 500
instead of reporting missing audio. Cancelled uploads discard partial files without retrying.
Error reports redact quoted paths, dotted directories and bearer credentials.
Structured traceback frames omit local file and package paths. A slow local log destination
can no longer hold a diagnostic reader open for each restarted worker.

Startup, successful tasks and preemptions no longer create issues in Better Stack Errors.
To keep receiving these analytics, configure `LOGTAIL_SOURCE_TOKEN` and the matching Logs host.
The structured Logs copy of a failure no longer creates a second SDK issue.
Completion analytics now report end-to-end real-time factor and available isolation and
montage durations. Structured analytics include release and configured engine and device
when available, alongside actual task hardware.

Audio conversion now removes partial output and preserves permission and storage exceptions
for server error handling. Invalid media still returns HTTP 400. Model provisioning reports
which CTranslate2 asset failed validation. Interrupted downloads keep partial data for retry.
Only confirmed invalid output is discarded after the last download exception.

Ten older Systran Faster-Whisper exports now load without the optional preprocessing file.
Switching between those sizes uses separate caches and preserves the default large-v3 weights.
Custom repositories also get independent caches. A failed GPU load no longer purges an
unrelated download directory when the engine used provisioned weights.
Validation rejects malformed configuration and tokenizer JSON before loading cached weights.

Recognized native CUDA, cuBLAS and cuDNN errors add a coarse cause to worker death reports on POSIX.
Filter by `fallback_stage` to investigate handled failures in preprocessing, speech detection,
gap filling, diarization, model cleanup, uploads and persistent storage.
The dashboard respects reduced motion for analytics cards and limits transitions to named properties.
Task and resource bars follow the interface direction, including the progress wave and end
marker. Browser tests cover LTR and RTL desktop and mobile layouts and live direction changes.

Intel-Whisper now decodes language switches in separate speech regions while keeping
same-language sentences together. This preserves both halves of the English–French fixture
during transcription and translation. Segment and
word timestamps stay on the original timeline. Whole-file requests still resume from an audio
slice after a pause. Short chunk settings can no longer select the same split point repeatedly.

##### Verification

- Docker test image at `f26ed32` — 3,665 backend tests passed, 580 skipped, 97.18% coverage.
- Frontend — 204 unit tests and 25 progress checks across Chromium, Firefox and WebKit passed,
  including Playwright's Edge, Safari, iPhone 16, iPad Pro 11 and Pixel 8 profiles.
  Windows Chrome inspection confirmed both left and right anchors during live updates.
- The official small model passed nine CUDA checks and an offline restart without downloading replacement weights.
- RTX 5090 with Faster-Whisper and vocal separation — all 39 accuracy and smoke tests passed.
- Intel NUC with Intel-Whisper on the GPU and vocal separation enabled — all 9 accuracy tests and
  30 smoke tests passed, including both `mix_en_fr` cases that failed on v1.6.3.
- A controlled SIGABRT after metadata on the Spanish speech fixture triggered one reload on CUDA.
  The original request and the following request both returned HTTP 200 and passed transcript checks.
  A second test aborted immediately after the first segment. The recovered response and follow-up
  matched the uninterrupted transcript and both segment timestamps exactly. These checks verify
  recovery from the signal. The cause of the original CUDA runtime error remains unknown.

### Upstream [1.6.3](https://github.com/ventura8/Whisper-Pro-ASR/releases/tag/v1.6.3)

#### Release v1.6.3 - Better Stack reporting, dependency updates, and merged bugfixes

Patch release.

##### Highlights

###### Crash reporting and analytics go to Better Stack

Rejected local paths stay out of warnings. The scrubber removes dot-relative paths and avoids repeatedly scanning long filename candidates. Analytics delivery to Logs still runs if Errors capture fails.

The default DSN now points at Better Stack Errors. The Sentry SDK stays in place, and `SENTRY_DSN` / `SENTRY_ENABLED` keep their names. Info-level analytics (`app.started`, `task.completed`, `task.preempted`, `engine.device_unavailable`) are sent again, together with error-level events (`task.failed`, `engine.init_failed`, `dashboard.js_error`). Application logs and the same analytics catalog also go to Better Stack Logs through `logtail-python`. Client 4xx failures are logged at WARNING and are not sent as `task.failed`.

Privacy filtering is tighter: request query strings and tags stay redacted, file names with spaces are scrubbed, Hugging Face repo ids such as `Systran/faster-whisper-large-v3` stay readable, and `task_ctx` is replaced with `[task]` in both Errors and Logs. Secret-named extras treat hyphens and underscores as the same key, and request-start logs keep only a simple `type/subtype` Content-Type.

###### Runtime recovery on real hardware

- If the persistent temp directory is unwritable, runtime uses `{temp}/whisper-runtime/temp` instead of raising `PermissionError`. A listing error while claiming a temp directory leaves it unmarked and does not abort startup.
- Faster-Whisper provisions a missing configured `CT2_CACHE_DIR`, refuses an OpenVINO IR directory that CTranslate2 cannot read, fails a missing custom model path instead of writing default weights into it, and never treats a Hugging Face repo id as a filesystem path.
- When an Intel GPU OpenVINO context cannot initialize, `INTEL-WHISPER` falls back to OpenVINO on the CPU and reports that device.

###### Merged bugfix pull requests

This release includes the open bugfix PRs that landed on `feature/v1.6.3`: compose API-key fallback, Sentry URL/tag redaction, v1.6.0 telemetry fixes, dashboard card/error-border restore, per-request `clean_audio`, INTEL-WHISPER docs, heartbeat-test tolerance, empty subtitle cues, UVR OpenVINO device routing, `/status` precision, detect-language FIFO test timing, `task.completed` `total_sec`, unused config cleanup, fork coverage-comment skip, npm `semver` 7.8.6, temp-audio leak cleanup, and generic 404/500 error bodies.

PR #70 (cloud Whisper providers) is not included.

##### Dependencies

Held on purpose:

- `torch` 2.13.0 / `torchvision` 0.28.0, because torch 2.14 pulls CUDA 13 while CTranslate2 still needs CUDA 12.9
- `tokenizers` 0.23.3, because faster-whisper 1.2.1 requires `tokenizers<1` and transformers 5.27.1 requires `tokenizers<0.24`
- `librosa` 1.0.1, because 1.1.0 requires Python >= 3.13
- FFmpeg stays on the 9.0 series (`9.0.2` -> `9.0.3`)

Updated:

- Python: fastapi 0.168.3, uvicorn 0.58.0, python-multipart 0.0.37, pyyaml 6.0.5, tqdm 4.70.2, ctranslate2 4.9.4, torchaudio 2.11.1, openvino / openvino-genai / openvino-tokenizers 2026.5.1, transformers 5.27.1, huggingface-hub 2.8.0, audio-separator 0.49.1, onnx-asr 0.13.0, ruff 0.17.8, piper-tts 1.9.2, logtail-python 0.5.5
- Frontend: eslint 10.17.0, vitest 5.1.2, Playwright 1.66.1, stylelint 18.2.0, jsdom 31.3.0, html-validate 11.29.0, markdownlint-cli2 0.25.0
- Build: pip 26.3.1, Poetry 2.5.3, Hadolint 2.17.0, OpenVINO runtime 2026.5.1

##### Verification

The [PR checks](https://github.com/ventura8/Whisper-Pro-ASR/actions/runs/50772110761) and hardware smoke checks covered commit `6f76787`.
For standalone NVIDIA containers, pass `--gpus all -e ASR_DEVICE=AUTO` to match Compose.
Omitting the device setting on the RTX 5090 left transcription on CUDA but moved vocal separation to CPU.

- Docker quality gates: 3532 passed, 580 skipped; serial 29 passed; coverage 97%; Playwright 35 + 18 passed
- Local NVIDIA RTX 5090: accuracy 9 passed; multilingual smoke 19 passed, 11 skipped; `/status` reported CUDA for ASR and UVR with `fallback: false` and `measured: true`; UVR ran on `CUDAExecutionProvider`
- Intel NUC (`INTEL-WHISPER`, `ASR_DEVICE=GPU`, vocal separation on): smoke 19 passed, 11 skipped; `/status` measured ASR on Intel GPU and UVR on Intel GPU; UVR also ran on Intel AI Boost (NPU)
- AMD ROCm was not validated on this Windows/WSL2 host
- NPU ASR is not claimed: the shipped Whisper OpenVINO IR cannot run on the NPU; NPU validation here is preprocessing only

## 1.6.2

### Upstream [1.6.2](https://github.com/ventura8/Whisper-Pro-ASR/releases/tag/v1.6.2)

#### Whisper Pro ASR v1.6.2

Patch release.

##### Fixed

- Sentry events from the published images now carry the image's build target. In 1.6.1 the `build_target` tag was empty and `server_name` fell back to a generic name, because images set `WHISPER_IMAGE_EDITION` rather than `BUILD_TARGET`. Both now use `BUILD_TARGET` when set, else the image edition.
