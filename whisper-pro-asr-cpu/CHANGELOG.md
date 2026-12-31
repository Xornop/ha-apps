# Changelog

## 1.6.7

### Upstream [1.6.7](https://github.com/ventura8/Whisper-Pro-ASR/releases/tag/v1.6.7)

#### Release v1.6.7 - Model downloads, NVIDIA hosts and subtitle timing

This version fixes the failures that installations of 1.6.6 reported, and two timing errors.

##### Fixed

**Models that never downloaded.** If the model folder held a saved Hugging Face login that the service
may not read, no model could be downloaded and every request failed with
`Could not open the file ... openvino_encoder_model.xml`. The login is now skipped, with a warning in
the log. Public models need none. For a private model, set `HF_TOKEN` or give the file to the service
user.

**The `cpu` image on a computer with an NVIDIA card.** When Docker passed the card into the `cpu` or
`intel` image, the service chose it and failed with `Library libcublas.so.12 is not found`. These images
have no CUDA libraries, so the card is now left alone and the log names the images that can use it.

**Vocal separation skipped after a five-minute wait.** The first request that needed vocal separation
asked `raw.githubusercontent.com` for a list before it fetched the model. Where that host does not answer,
the request waited 300 seconds and went on without separation. The default model now comes from its own
address, and its settings are built in. One of those built-in settings, used until now only when the host
could not be reached, was slightly off and is corrected.

**Word times.** With `word_timestamps=true` on `FASTER-WHISPER`, one stretch of sound whose words could
not be timed failed the whole request with `boolean index did not match indexed array`. The text and its
segment times are now kept. Only the segments of that stretch have no `words` field.

**Late subtitles for `.ts` files and recordings**
([#89](https://github.com/ventura8/Whisper-Pro-ASR/issues/89)). For files the server opens itself, the
time at which the file's clock starts was added as silence. By @mandopatriot in
[#90](https://github.com/ventura8/Whisper-Pro-ASR/pull/90).

**Sound cut off at the start** ([#91](https://github.com/ventura8/Whisper-Pro-ASR/issues/91)). Files whose
first audio packet lies before zero, such as a cut `.mp4`, lost up to some tenths of a second, and their
subtitles came early. By @mandopatriot in [#92](https://github.com/ventura8/Whisper-Pro-ASR/pull/92).

##### Error reports

When a worker process fails and the service recovers, the report now says which operation failed, how long
it was silent and how the process ended. It still never contains file names or text. Reports from 1.6.6
showed one Intel UHD 770 whose graphics driver hung, and one worker that was ended on a small computer. The
service recovered each time, but the cause is not known and is **not fixed** in this version.

When an Intel device is refused by its driver, the report now also names the chip's PCI model id.

##### Upgrading

Nothing to change. Uploads, which Bazarr uses, are not affected by the two timing fixes.

##### Verification

Checked against live services on one computer with an NVIDIA RTX 3080 and an Intel UHD iGPU, using the
`small` model:

- These were images of 1.6.6 with the code of this version copied in, not the published 1.6.7 images.
- The `cpu` (int8 on the processor), `nvidia` (CUDA) and `intel` (`INTEL-WHISPER` on the iGPU) builds each
  passed all 9 transcription accuracy tests and all 8 checks of Bazarr's own provider.
- The published 1.6.6 `cpu` image failed on this computer with the `libcublas.so.12` error. The new build
  chose the processor and transcribed correctly.
- A `.ts` file whose clock starts at 9.3 seconds and an `.mp4` cut 0.3 seconds in were opened by path in
  both versions. In 1.6.6 the first subtitles came 9 seconds late, and the first word was lost. In 1.6.7
  they start at zero with every word.
- With `raw.githubusercontent.com` made unreachable, the published 1.6.6 `cpu` image failed to load the
  separation model and skipped separation. The new code separated the vocals on the processor and on the iGPU.
- The word timing and saved login failures were reproduced with the 1.6.6 code and are gone with this one.

Not run on hardware for this release: AMD, Intel NPU and Intel Arc.

## 1.6.6

### Upstream [1.6.6](https://github.com/ventura8/Whisper-Pro-ASR/releases/tag/v1.6.6)

#### Release v1.6.6 - Failures no longer cost a transcription

This version fixes the failures that installations of 1.6.4 and 1.6.5 reported.

##### Fixed

**A crashed or hung engine no longer fails the request.** When the engine process is killed, stops
answering or loses its Intel GPU (`CL_OUT_OF_RESOURCES`), the lines already decoded are kept, the
process is replaced and only the rest is decoded. An Intel engine that fails again finishes on the
CPU, until its model is next unloaded. Language detection recovers the same way: a try that
says nothing for 10 minutes is ended and repeated, where it used to wait up to an hour.

**A full graphics card no longer fails the request.** When another program holds the memory of an
NVIDIA card, `FASTER-WHISPER` could not load its model and answered with an error 500. Idle
separation models are now unloaded and the card is tried again; if it is still full, the work is
done on the CPU, which is slower, until the model is next unloaded.

**Another model on `INTEL-WHISPER`.** With `ASR_MODEL=small`, or any model but the default, every
request failed: large-v3 was downloaded and the name was opened as a folder. The matching OpenVINO
export is now downloaded and used. English-only models such as `tiny.en` work too.

**Vocal separation after a GPU fault.** The separation process is replaced, and the CPU is used if
the new one fails. Before, every later file failed as well.

**Damaged films.** One unreadable spot made language detection lose all its samples. The samples
that can be read are now used, and only those are counted.

**Memory.** When an engine is killed, most likely for lack of memory, idle separation models are
unloaded before the next try.

**Render group.** If the container may not open the GPU, the log now names the group id to add.

##### Upgrading

Nothing to change. On `INTEL-WHISPER` with `ASR_MODEL` set to another model, that model is
downloaded at the first start. There is no OpenVINO export of `large-v1`, `distil-medium.en` and
`distil-small.en`.

Error reports have three new stages: `engine.worker_retry`, `engine.cpu_retry` and
`uvr.device_retry`. Each means that a failure was handled.

##### Verification

- Docker test image: all backend tests (97% coverage), lint, 204 frontend unit tests and 60 browser
  checks passed.
- Intel GPU, Intel Whisper `small`: all 9 accuracy tests passed. With the engine process killed in
  the middle of an 8-minute file, the result had the same 121 lines, with the same times, as an
  undisturbed run.
- Intel GPU, Intel Whisper `tiny.en` with vocal separation: transcription and detection passed.
- NVIDIA GPU, Faster-Whisper `small` with vocal separation: all 9 accuracy tests passed. With the
  engine process killed, the transcript was identical to an undisturbed run. With the separation
  process killed, the request still completed.
- NVIDIA GPU with its memory filled by another process: the transcription completed on the CPU with
  the right text.
- Bazarr's own provider code, run from its image against Intel Whisper: all 8 checks passed.
- Real GPU faults and lack of memory could not be produced on demand. Those paths are tested with a
  real engine process that raises the reported errors.
- Not tested on hardware in this version: Intel NPU and AMD.

## 1.6.5

### Upstream [1.6.5](https://github.com/ventura8/Whisper-Pro-ASR/releases/tag/v1.6.5)

#### Release v1.6.5 - Reliable resume after a pause and working Parakeet downloads

A transcription paused for a language detection request could fail when it resumed, with
ffmpeg exit code 254. The priority request cleans the vocal separation cache by age, and that
removed separated vocals the paused task still needed. Files in use are now protected across
processes, and leaked ones are still cleaned up.

A steady stream of language detection requests could almost stop a transcription. Intel Whisper
decodes up to five minutes of audio at a time, and a pause kept only the first subtitle line of
it, so the rest was decoded again after every pause. One installation advanced by one line every
two minutes. A pause now keeps everything that is already decoded. This also applies to Parakeet,
Canary, OpenAI Whisper and WhisperX.

A slow Intel GPU could lose a whole transcription. It reported nothing while it decoded five
minutes of audio, and when that took more than 30 minutes the transcription was stopped as stuck.
The time is now measured, and a slow device gets shorter parts, cut where the audio is quiet. The
first part is not measured yet, so it can still take too long. Lower `INTEL_ASR_CHUNK_DURATION` if
that happens.

Intel Whisper no longer cuts through a word when people talk for minutes without a silence. Such a
cut used to be made at a fixed second. It now moves to the quietest moment nearby, and the last line
before it is decoded again in the next part, so that its words are always heard whole.

Vocal separation also keeps its progress. A pause used to start it again from the beginning, so
detections that kept arriving could stop a transcription for good. It now stops within a moment
and continues where it was, with exactly the same audio as an uninterrupted separation. With
`UVR_CHUNK_DURATION=0`, a long file that was paused once may finish its separation before the next
pause.

New Parakeet and Canary installations work again. The publisher rewrote the history of its
Hugging Face repositories, which deleted the revisions this project had pinned, so every new
download failed with HTTP 404. The pins now point at the publisher's tagged release for the
same onnx-asr version. The model files match the last revision before that rewrite.
Installations that already have the weights are not affected.

`ASR_MODEL` names the Whisper weights. Setting it to a Parakeet or Canary repository used to
break provisioning and every request. It now logs a warning that points to `NEMO_MODEL` and
uses the default Whisper model.

Language detection on raw PCM uploads (Bazarr with `encode=false`) no longer fails with
`tuple index out of range` when the sampled segments give no confident answer. A file with no
audio stream now returns HTTP 400 instead of 500.

Bazarr no longer loses a correct language detection. When sampling failed and the service checked
the whole file, its answer had no `language_code`, which Bazarr treats as a failed detection. The
field is now always there, and is `und` when no language is clear.

The log cleanup at startup removes only this service's rotated logs. It used to delete any old
file in the log directory, including the task history and statistics (#86).

Task history, statistics and telemetry are better protected. A damaged file used to count as
empty, and the next save replaced it. It is now kept beside the new one with `.damaged-` in its
name, a file that cannot be read is never saved over, and a save is synced to the disk, so
that it survives a power cut wherever the storage and its permissions allow that.

When OpenVINO sees only the CPU, the warning now says whether the device is not mapped into the
container, not accessible to it, or rejected by the driver.

Error reports no longer include the address in the request URL. A failure that repeats on every
request is now reported at most five times an hour, with a count of the rest. The documentation
now states that Better Stack records the network address a report arrives from.

Failed tasks are now grouped by cause in the reports, with the reason attached. Before, every
failed task was one issue, while one bug could be several.

Error reports now carry a random installation id, so failures can be counted per installation and
fixes checked against the installations they were for. It is a random UUID that is derived from
nothing on the machine, kept in the state directory and never created or sent while reporting is
off. To opt out of all reporting, set `SENTRY_ENABLED=false` or use the switch in the dashboard
settings.

The coverage badge is drawn by a small project script. This removes Pillow from the test image,
where an advisory without a fixed release (CVE-2026-137940) failed the dependency audit.

Version 1.6.4 and earlier still have the log cleanup of #86. Before going back to one of them, copy
the state directory, including any `.damaged-` files.

A local folder in `ASR_MODEL` is now used as it is. It is never replaced by a download, and never
deleted when it does not load. This does not apply to the folders where the service keeps its own
downloads.

If the saved choice about error reports cannot be read, reporting now stays off.

##### Verification

- Docker test image - all backend tests, coverage above the 90% gate, lint, frontend unit tests and
  60 browser checks passed.
- Bazarr's own provider code, run from its image against this version on an Intel GPU, passed all
  8 checks with Parakeet and all 8 with Intel Whisper for each of two clients at the same time:
  detection, transcription, translation, silence and a file without audio.
- Intel GPU, pause and resume - a detection during a transcription kept every decoded line, with
  one pause (60 segments), and with three pauses in one job (159 segments, the same as without
  pauses). v1.6.4 fails the resume with HTTP 500.
- Intel GPU, Intel Whisper - all 9 accuracy tests passed. The multilingual smoke set passed with

… [read the rest](https://github.com/ventura8/Whisper-Pro-ASR/releases/tag/v1.6.5)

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
