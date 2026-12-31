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

### Upstream [1.6.1](https://github.com/ventura8/Whisper-Pro-ASR/releases/tag/v1.6.1)

#### Release v1.6.1 - Crash Reporting On by Default, with an Opt-Out

##### Highlights

###### Sentry crash reporting is now on by default

- Crashes and the fixed analytics event list (`app.started`, `task.completed`, `task.failed`, `engine.init_failed`, `engine.device_unavailable`, `task.preempted`, `dashboard.js_error`) now go to the project's Sentry without any setup, so failures on real hardware reach the developers.
- **Opting out**:
  - Set `SENTRY_ENABLED=false` in the environment. This also locks the dashboard switch.
  - Or turn off **Settings → Crash reporting & usage analytics** on the dashboard and press *Save Configuration*. It takes effect immediately and is remembered across restarts.
- Set `SENTRY_DSN` to send to your own Sentry project instead.
- The privacy filtering from v1.6.0 is unchanged. Audio, transcripts, file paths, file names, IP addresses, request bodies and API keys are never sent.
- The settings API adds a `CRASH_REPORTING` field to `GET /system/settings` and accepts `crash_reporting_enabled` in `POST /system/settings`; both need the admin key.
- The full event list and the opt-out details are in [docs/OBSERVABILITY.md](../OBSERVABILITY.md).

###### Richer, still anonymous, crash and usage data

- `task.completed` is now sent for every finished task, including language detection, with the endpoint class, the hardware unit that ran it, the detected language and its confidence, the segment count, the audio length, queue and inference time, and the real-time factor. Before, it carried no properties and only covered transcription.
- New `task.preempted` event when a running transcription pauses for a priority language-detection task.
- Crashes are tagged with the machine's accelerators (`hardware_units`, `unit_types`, `unit_count`) and CPU count, so a crash shows which hardware path failed.
- Events no longer carry the host name: `server_name` is the build target. Stack traces group on this service's own code.

### Upstream [1.6.0](https://github.com/ventura8/Whisper-Pro-ASR/releases/tag/v1.6.0)

#### Release v1.6.0 - Material 3 Expressive, Sentry Observability, Intel Word Timestamps

##### Highlights

###### Material 3 Expressive dashboard

`/dashboard` and `/analytics` have been restyled to Material 3 Expressive. A single new layer, `modules/monitoring/templates/m3_expressive.css`, loads after the page stylesheets:

- **Color**: every M3 color role, with tonal surface containers from lowest to highest, in both light and dark themes. The old page variables now point at these roles.
- **Shape**: the expanded expressive corner scale, from 4 px to 48 px plus full. Buttons, chips and tabs change shape when pressed or selected (round to square, or square to round), and cards grow their corners on hover.
- **Motion**: spring motion is approximated with CSS `linear()` easing. Movement uses spatial springs, which overshoot; color changes use effects springs, which do not. `prefers-reduced-motion` turns all motion off.
- **Type and icons**: Roboto Flex variable type with heavier, wider headline styles. Icons use Material Symbols Rounded and switch to the filled style on active states.
- **Spec-checked**: values come from the official M3 token set. That covers the Small button (40 px high, 16 px padding, pressed corners shrink from full to 8 px), the connected button group (2 px gaps, 8 px inner corners that shrink to 4 px when pressed), and the 3 px focus ring in the secondary color. It also covers emphasized type weights, the 4 px linear progress track with a 4 px gap and stop indicator, the wavy fill (3 px amplitude, 20 px wavelength), 48 px touch targets, and the disabled opacities (12 % and 38 %). Browsers without `linear()` fall back to the emphasized cubic-bezier curves.
- **Components**: a floating top app bar, a connected button-group tab bar, tonal status badges, a thick rounded progress track with a wavy fill while busy, and filled text fields with focus rings.

###### Opt-in Sentry crash reporting and analytics

- Set `SENTRY_DSN` to turn it on; nothing is sent by default. Unhandled exceptions and `logger.error` records are reported, along with a fixed list of events: `app.started`, `task.completed`, `task.failed`, `engine.init_failed`, `engine.device_unavailable` and `dashboard.js_error`.
- The dashboard reports its own uncaught JS errors through the new `POST /system/client-error` endpoint. It forwards only the error kind and page, reads at most 4 KB, and accepts 30 reports a minute.
- Personal data is removed before sending: request bodies, cookies, query strings, user and IP data, and anything that looks like a key or token. Request headers are cut down to a safe allowlist (no client IPs or user agent). File paths, media file names, IP addresses and `key=value` secrets are redacted from breadcrumbs, exception messages and tags, and admin audit lines are never sent. Source paths (local-path requests, conversion and stream-alignment logs) and uploaded file names (including names with spaces) are logged only at DEBUG, which never reaches Sentry; the name-pattern redaction is a second line of defence for single-word names. Audio and transcripts are never sent.
- The full event list is in [docs/OBSERVABILITY.md](../OBSERVABILITY.md).

###### Merged community pull requests

- ventura8/Whisper-Pro-ASR#31: the Intel engine now runs `detect_language` on a single 30 s window, so long audio no longer hangs the unit (fixes ventura8/Whisper-Pro-ASR#30).
- ventura8/Whisper-Pro-ASR#39: word-level timestamps on INTEL-WHISPER (opt-in, `INTEL_WORD_TIMESTAMPS`). Near the end of the audio, the lead shift is capped so words never reorder or overlap.
- Resuming a paused isolated INTEL-WHISPER decode now pins the language the worker actually detected, not its initial `en` placeholder.
- ventura8/Whisper-Pro-ASR#40: INTEL-WHISPER segment times are corrected after decoding (`INTEL_SEGMENT_TIMING`, on by default).
- ventura8/Whisper-Pro-ASR#41: a paused decode resumes on a slice of the file for engines that cannot decode clips.
- ventura8/Whisper-Pro-ASR#25, partially adopted: startup now warns separately for a missing `API_KEY` and a missing `ADMIN_API_KEY`, naming the routes each one leaves open. The docs tell LAN deployments to set both. The proposed localhost-only Compose default was **not** adopted, because it would break Bazarr running on another host.

##### Dependencies

- Includes the v1.5.1 dependency sweep. On top of it: fastapi 0.168.0, uvicorn 0.56.0, pyyaml 6.0.4, httpx2 2.18.1, pylint 4.2.0, ruff 0.17.7, black 26.12.0, pytest-xdist 3.9.0 and check-jsonschema 0.40.0.
- New: sentry-sdk 3.1.0, with the `fastapi` extra.
- Security: filelock 4.5.3 (fixes the CVEs reported by pip-audit) and minimatch 11.0.13 (GHSA-3924-r96c-gp9w). `npm audit` reports 0 vulnerabilities.
- The npm packages were already at their latest versions.

##### Verification

- **Docker quality gate** (`scripts/ci/build-and-test.sh`): 3,297 Python tests passed (580 skipped), 97% coverage. 195 Vitest tests passed. Playwright passed 35 fixture-backend and 18 real-backend end-to-end tests. Pylint scored 10.00/10. Ruff, Black, isort, Flake8, Radon (rank A), Stylelint, ESLint, Markdownlint, pip-audit and npm audit all passed.
- **Intel NUC** (Intel GPU + NPU): INTEL-WHISPER on the Intel GPU with UVR preprocessing on the NPU (Intel AI Boost via the OpenVINO execution provider) passed all 9 real-speech accuracy tests. The logs show both accelerators were used.
- **NVIDIA laptop GPU**: FASTER-WHISPER on CUDA passed all 9 accuracy tests, with ASR and UVR confirmed on CUDA.
- **Intel UHD iGPU** (same laptop): INTEL-WHISPER on the Intel GPU passed all 9 accuracy tests. ASR and UVR were confirmed on the iGPU, through the OpenVINO execution provider.
- **Not validated on hardware**: AMD targets (no AMD host), and the opt-in `INTEL_WORD_TIMESTAMPS` path with words switched on. Its mocked suite passes.

##### Security

… [read the rest](https://github.com/ventura8/Whisper-Pro-ASR/releases/tag/v1.6.0)

### Upstream [1.5.1](https://github.com/ventura8/Whisper-Pro-ASR/releases/tag/v1.5.1)

#### Release v1.5.1 - Bazarr uploads without media mounts

##### Summary

Fixes the production failure mode where every Bazarr job returned `No audio source provided` when media volumes were not mounted and `/tmp/whisper` was not writable by the service user (Portainer/custom compose with `tmpfs` size but missing `mode=1777`).

Media mounts remain an optional zero-copy optimisation. The upload path is the supported default.

##### Fixes

- **Unwritable `TEMP_DIR` fallback**: startup `_temp_dir()` falls back to a dedicated whisper-owned directory under `whisper-runtime` (never bare `/tmp`), and runtime `resolve_temp_dir` / `get_temp_dir` check writability before free space and may select `PERSISTENT_TEMP_DIR` instead of silently failing materialization.
- **Approved roots for persistent temp**: `get_approved_roots()` includes `PERSISTENT_TEMP_DIR` so materialized uploads that landed there are accepted.
- **Trust server-materialized uploads**: `MaterializedUploadPath` is used without re-applying the caller-facing approved-roots gate (avoids a crash when re-copying a path we just wrote).
- **Clearer materialization errors**: failed upload writes log the real cause instead of collapsing into `No audio source provided`.

##### Tests

- E2E module `tests/integration/test_bazarr_upload_without_mounts_e2e.py`:
  - Mounts absent: detect-language and ASR with unresolvable `video_file`, plus unwritable `TEMP_DIR` fallback.
  - Mounts present: resolvable `video_file` / `local_path` win over multipart upload (no materialization, raw-PCM flags cleared, stream alignment on the container).
- Unit coverage for writability fallback in `resolve_temp_dir` / `get_temp_dir`.
- Compose pin: `tmpfs` must be `/tmp/whisper:size=2G,mode=1777`.

##### Ops note

If you deploy outside the repo compose (e.g. Portainer), keep:

```yaml
tmpfs:
  - /tmp/whisper:size=2G,mode=1777
```

`size=2G` alone is not enough after a compose restart.

##### Dependency sweep

Full sweep to current releases (no ASR/scheduler behaviour change). Audit-only bumps from the first cut are superseded by this list.

###### Python

- App: `fastapi` 0.163.1, `python-multipart` 0.0.34, `numpy` 2.5.5
- ML: `ctranslate2` 4.9.0, `librosa` 1.0.1 + `audio-separator` 0.48.0 (paired; still uses `get_duration(path=...)`), `transformers` 5.23.0, `huggingface-hub` 2.4.0
- Dev: `pytest` 9.2.0, `httpx2` 2.16.2, `ruff` 0.17.5, `flake8` 7.5.0, `pylint` 4.1.4, `check-jsonschema` 0.39.0
- Build: `pip` 26.3, `setuptools` 84.2.1 (Poetry 2.5.1 unchanged)

Held deliberately: `torch` 2.13.0 / `torchaudio` 2.11.0 / `torchvision` 0.28.0 (CUDA 13 vs `libcublas.so.12` / CTranslate2); vendored `braces`; cosmiconfig `js-yaml` on 4.x.

###### npm

- Playwright 1.65.1 / MCP 0.0.85, Vitest 5.1.0, stylelint 18.0.0 + config-standard 41.0.0, jsdom 31.0.1, html-validate 11.21.1, globals 17.14.0, eslint 10.15.0, markdownlint-cli2 0.24.1
- Overrides: `markdown-it` 15.0.3, `minimatch` 11.0.9, `undici` 8.12.4, `fast-uri` 4.2.3, `glob` 14.0.6, `katex` 0.19.1, `smol-toml` ^1.9.1
- Global npm in the test image: 12.2.2

##### Verification

- Focused Docker pytest: mount helpers, SSD/temp selection, Bazarr wire format, upload-without-mounts e2e — passed.
- `npm audit --audit-level=low` and `pip-audit` (main+dev) — clean after lock refresh.
- Intel NUC: recreated with `tmpfs mode=1777`; Bazarr-shaped `/detect-language` upload without `/tv` mounts returned `language_code=en`.
- UVR path (`librosa`/`audio-separator`) should be re-checked on a host with vocal separation before claiming that path validated.

### Upstream [1.5.0](https://github.com/ventura8/Whisper-Pro-ASR/releases/tag/v1.5.0)

#### Release v1.5.0 - PARAKEET and CANARY: NVIDIA NeMo Engines

Two new opt-in ASR engines run NVIDIA's NeMo models through onnx-asr: **PARAKEET**
(Parakeet-TDT-0.6B-v3) and **CANARY** (Canary-1B-v2). Both cover 25 European languages.
A Whisper companion on `ASR_MODEL` serves language detection and every other language, so
`/detect-language`, Bazarr and every other API caller see the same contract as before.
**The default engine is unchanged** (`ASR_ENGINE=AUTO` still resolves to FASTER-WHISPER),
and so are the API and the task statuses. Two things change for every engine: the scheduler
now sends idle work to the fastest idle unit kind, and the dashboard's accelerator-load
figure follows where work really runs (see *Scheduling and monitoring*).

---

##### Highlights

###### PARAKEET and CANARY engines

- `ASR_ENGINE=PARAKEET` or `CANARY`. One engine per hardware unit, like every other
  engine; inside it are the NeMo model and a Faster-Whisper companion.
- **Routing per decode call** (`[NeMo] route=nemo|whisper reason=...` in the log): a
  language outside the model's 25 goes to Whisper, as does a call with no language. NeMo
  models never fail on an unknown language; they quietly transcribe it as the nearest one
  they know, so they are never given one. Translation goes to Canary natively, and to
  Whisper under Parakeet.
- **Decoding by speech region and pause/resume work unchanged.** The engines honour
  `clip_timestamps`, split anything over `NEMO_MAX_CHUNK_SEC` (20 s) at its quietest point,
  and yield segments a batch at a time, so preemption stops them at the next batch.
- **Timestamps:** Parakeet's token times become word timestamps and lines (at most 7 s and
  84 characters). Canary reports no times, so its lines are spread across their chunk by
  length and wrapped at 84 characters.
- **Devices:** CUDA, and Intel GPUs through ONNX Runtime's OpenVINO provider; NPU and AMD
  units run the model on the CPU. Providers are always named explicitly, and the startup
  banner reports the one actually in use.
- **Supply chain:** `NEMO_MODEL` can only name a catalog entry, and each entry is pinned to
  one Hugging Face revision. Provisioning downloads it and integrity-checks the result,
  never onnx-asr. The engine checks the pinned files again at load and refuses to start
  without them, so a failed provisioning can never let onnx-asr fetch the repository head.
- **Settings:** `NEMO_MODEL`, `NEMO_QUANTIZATION` (AUTO = fp32 on accelerators, int8 on
  the CPU), `NEMO_MAX_CHUNK_SEC`, `NEMO_BATCH_SIZE`, `NEMO_GPU_MEM_LIMIT_MB`, and
  `NEMO_COMPANION_DEVICE` (CPU keeps the companion off a card too small for both). A CUDA
  out-of-memory error at load falls back to the CPU. Mid-decode, a batch that runs out of
  memory is retried one chunk at a time, and a chunk that still does not fit is decoded on
  a CPU copy while the engine stays on the card.

###### Scheduling and monitoring

- With several idle units, a task goes to the fastest kind
  (`engine_registry.AUTO_DEVICE_PRIORITY`). Units of the same kind keep FIFO rotation. This
  matters once one engine drives two vendors: PARAKEET ran 123x real time on a CUDA card
  and 9x on the iGPU beside it.
- The dashboard counts a NeMo engine's work as accelerator load only where it really runs.
  Language detection on an Intel unit is the CPU-bound companion's work.

###### Engine evaluation

`docs/ASR_ENGINE_EVALUATION.md` records the measurements behind keeping FASTER-WHISPER the
default, and the benchmark harness that produced them (`tests/real_audio/test_engine_benchmark.py`,
`scripts/remote_validate.sh --suite bench|codeswitch|longform`). On an RTX 5090, Parakeet
decodes about 6.5x faster than Whisper large-v3, at a WER about three points higher on the
matrix clips. Canary sits between them on both. Canary also translates a short foreign line
into the language detection gave its region, rather than transcribing it, which makes it
the weaker choice for code-switched material.

###### Dependencies

Every dependency without a hardware-backed reason to stay put moves to its current release.

| | |
| --- | --- |
| Python | fastapi 0.143.0, uvicorn 0.54.0, numpy 2.5.4, tokenizers 0.23.3, openvino / -genai / -tokenizers 2026.4.1, transformers 5.19.0, huggingface-hub 2.2.0, onnx-asr 0.12.0 (new); dev: httpx2 2.13.1, ruff 0.17.0, flake8 7.4.1, pylint 4.1.3, black 26.10.1, isort 9.0.2, check-jsonschema 0.38.2 |
| npm | @playwright/test 1.64.0, @playwright/mcp 0.0.83, vitest and @vitest/coverage-v8 5.0.3, eslint 10.12.0, globals 17.13.0, html-validate 11.16.2, jsdom 30.1.2, stylelint 17.16.0; override fast-uri 4.2.2 |
| Build | FFmpeg 9.0.2 (signed source, both images), Poetry 2.5.1, npm 12.2.0 |

Held deliberately: torch 2.13.0 / torchvision 0.28.0 (torch 2.14 needs CUDA 13, which
CTranslate2 cannot load), and the `js-yaml` override on 4.x (cosmiconfig's API). Checked
against published metadata: openvino 2026.4.1 still declares `numpy<2.6.0`, and
transformers 5.19.0 accepts `huggingface-hub<3.0`. huggingface-hub 2.x is a major version;
the only call this project makes, `snapshot_download`, keeps every argument it passes.

---

##### Verification

- **Tests:** backend 3069 passed / 0 failed, coverage 97 %, all run in the Docker test
  image. Pylint 10.00/10 on code and tests; Ruff, Radon (rank A), Bandit, ESLint, Markdownlint
  and HTML validation pass, with no inline suppressions.
- **npm audit:** clean. GHSA-vfj7-8cjw-p6xm (`braces`, stack exhaustion from deeply nested
  patterns) affects every published version and has no fix, and reaches this project only
  through the lint tooling (`markdownlint-cli2`, `stylelint`). `braces` is overridden to a
  vendored 3.0.3 that refuses nesting past 64 levels (`vendor/npm/braces`). It rejects the
  4,900-level input that crashes the original, and will be dropped once upstream releases a fix.
- **RTX 5090** (`nvidia` build, every engine on `cuda:0`):

  | engine | accuracy | smoke | code-switched | long-form |

… [read the rest](https://github.com/ventura8/Whisper-Pro-ASR/releases/tag/v1.5.0)

### Upstream [1.4.3](https://github.com/ventura8/Whisper-Pro-ASR/releases/tag/v1.4.3)

#### Release v1.4.3 - Zero SonarQube Issues, and Tag Releases That Publish

The first release to actually publish since v1.4.0. The v1.4.1 and v1.4.2 tags were cut,
but neither produced images or a GitHub Release: the pipeline's SonarQube step analysed
each tag as a branch, which SonarQube Cloud does not allow on this plan, and the failed
gate check skipped both publish jobs. v1.4.3 fixes that and ships everything those two
tags carried, so their notes apply here too:

- v1.4.1 (`docs/releases/v1.4.1_github_description.md`): SonarQube Cloud in the pipeline,
  a dependency sweep, and coverage for `scripts/`.
- v1.4.2 (`docs/releases/v1.4.2_github_description.md`): roughly 660 SonarQube findings
  resolved across the Python modules, scripts, dashboard and tests.

The API contract, the decoding path and the language handling are unchanged.

---

##### Highlights

###### Release Tags Publish Again

A tag run no longer scans the tag. It looks up `main`'s own SonarQube analysis of the
tagged commit, by revision across every page of `main`'s history, and publishes only if
that analysis passed the quality gate. So the gate still guards every release, a tag cut
after `main` has moved on still finds its own commit's result, and a tag on a commit
`main` never analysed blocks the release, as it should. A malformed or failed SonarCloud
response is retried rather than crashing the step, and the token travels in a request
header built in Python, never on a `curl` command line.

###### No SonarQube Issues, No Duplications

`main` has no open issues, none marked Accepted or False Positive, and no duplicated
blocks:

- **Log injection** (`pythonsecurity:S5145`): request text no longer reaches the log. The
  task-start line records the requested language only as its canonical code from a fixed
  table, or `unrecognized`; the warning for an unsupported language says it was dropped
  without echoing it. The language lookup itself moved to `languages.supported_code`,
  which never logs, so an unsupported language also stops warning twice per request.
- **Downgrade on redirect** (`shell:S6506`): the CUDA and ROCm installer downloads run
  with redirects disabled (`wget --https-only --max-redirect=0`); the one GitHub release
  asset, which is served through a redirect, is fetched by a Python snippet that refuses
  any hop leaving HTTPS.
- **Unhandled promises** (`javascript:S9383`): the dashboard and analytics pages no longer
  drop a promise. Helpers that handle their own errors are called with `void`, and the
  history fetch now catches and reports a failure instead of leaving it unhandled.
- **`list.extend()`** (`python:S9409`) in the startup banner.
- **Float equality** (`python:S1244`): the audio-matrix CLI compares gain with
  `math.isclose`.
- **Always-true condition** (`pythonbugs:S2583`): the request context's special
  attributes are a table lookup instead of an if-chain that the analysis misread.
- **Duplication**: the Linux and macOS PowerShell bootstrappers shared 122 duplicated
  lines (key generation, the BatchMode SSH wrapper, the wait-for-host loop). They now
  dot-source one helper, `scripts/remote_setup_common.ps1`.

---

##### Hardware Validation

Real speech, driven over HTTP against the built image, with per-request device evidence:

- Intel NUC (Core Ultra 255H): INTEL-WHISPER on the Intel iGPU, vocal isolation on the
  NPU -- accuracy suite 9/9.
- RTX 3080 laptop with an Intel iGPU: FASTER-WHISPER with vocal isolation on CUDA --
  accuracy suite 9/9.

Results, and what was not run on silicon: `docs/validation/v1.4.3/README.md`.

### Upstream [1.4.2](https://github.com/ventura8/Whisper-Pro-ASR/releases/tag/v1.4.2)

No release notes. [View on GitHub](https://github.com/ventura8/Whisper-Pro-ASR/releases/tag/v1.4.2)

### Upstream [1.4.1](https://github.com/ventura8/Whisper-Pro-ASR/releases/tag/v1.4.1)

No release notes. [View on GitHub](https://github.com/ventura8/Whisper-Pro-ASR/releases/tag/v1.4.1)

### Upstream [1.4.0](https://github.com/ventura8/Whisper-Pro-ASR/releases/tag/v1.4.0)

#### Release v1.4.0 - Decoding by Speech Region, and a Language for Every Segment

Whisper commits to one language per decode window. Left alone that window is 30 seconds of
whatever the VAD compacted together, so on audio that changes language faster than that, the
decoder picks one language for the lot and renders the rest of the window in it.

This release makes the speech region the decode window, decides each region's language
before decoding, and reports the language of each segment rather than only of the file.

---

##### Highlights

###### Segment-First Decoding

`ASR_SEGMENT_FIRST` (default **on**, FASTER-WHISPER only) scans for speech regions, detects
the language of each before decoding, groups consecutive regions of one language into runs,
and decodes each language in its own call -- told its language outright, one clip per
region -- so a decode window can no longer span a language change and the decoder is never
left to guess a language from one line. Measured on a 20-minute, 10-language clip that
switches every 7.6 seconds:

| | before | after |
| --- | ---: | ---: |
| windows transcribed in the wrong language | 67 / 118 | **0 / 118** |
| quiet windows filled with invented speech | 11 / 25 | **0 / 25** |

`quiet` improving is the same mechanism rather than a second fix. Clips exclude the silence
between them, so the decoder is never handed a silent window to invent speech into.

The runs are what make this safe on the case most libraries are made of: a film in one
language. Measured on 21 real monolingual films, decoding by region with the decoder
re-detecting each clip labelled a **median 20% of the speech** as another language -- one
line of dialogue is about a second, and language detection on a second of audio is
confidently wrong one time in five, almost always toward a neighbour (Russian as Ukrainian,
Norwegian as Swedish). Grouped into runs, with a block in another language needing 3 s of
confident speech before it counts (`SEGMENT_RUN_MIN_SWITCH_SEC`), that is **1.1%** --
under the 2.7% of whole-file decoding -- and the language reported for a segment is the
language it was decoded in by construction.

Applies to every auto-detected request and to **every translation**. A translation comes out in
English whatever was spoken, so a `language=` on it names the main audio, not the output: a
subtitle client that sends the track's language and asks for English gets each scene
translated from the language it was spoken in. Only a transcription with an explicit
`language=` keeps the single-language path exactly as before -- that language is what the
caller asked to read.

###### A Language Per Segment

`ASR_SEGMENT_LANGUAGES` (default **on**) reports `segment_languages` per run -- one span per
stretch of speech decoded in one language, plus a span for any gap filled in another -- rather
than one entry for the whole file, and stamps each segment with the language of the span its
midpoint falls in (the file language where none does). No shipped engine offers this --
faster-whisper picks a language per window and never says which -- so it is measured directly,
at one encoder pass per clip, before the clips are grouped into runs.

It is deliberately **not** gated behind a whole-file "is this multilingual" check. Every such
signal was measured and reads a genuinely code-switching film as monolingual: the sampling
montage takes a handful of windows across two hours and the localised foreign passages fall
between them. Gating on one would label the synthetic fixture and miss every real film.

###### Force Transcription

`ASR_FORCE_TRANSCRIPTION` (default **off**), or `force_transcription=true` on a request:
one subtitle in the film's language for a film that switches. The runs in the file's
language -- the one the request named, or the detected one -- are transcribed as spoken;
every run in another language is **translated into English**, the only target Whisper has.
A Romanian film with Turkish scenes, requested as Romanian, comes back as Romanian dialogue
with the Turkish scenes in English, where a plain transcription decoded the Turkish under
the Romanian token into noise. Gaps follow the same rule as the run they sit in. Measured
leg by leg on the six code-switched clips (`test_forced_transcription_keeps_the_named_language_and_translates_the_other`).

###### Code-Switched Audio

A file whose two halves are different languages used to come back with one half missing. On
FASTER-WHISPER all six fixtures now return both halves:

| clip | before | after |
| --- | ---: | ---: |
| `mix_en_es` | 0.38 | **0.75** |
| `mix_hi_en` | 0.31 | **0.96** |
| `mix_zh_en` | 0.21 | **0.88** |
| `mix_en_fr`, `mix_de_en`, `mix_ar_fr` | one leg each | **1.00** |

###### A Long-Form Fixture Laid Out From Real Film

The synthetic fixtures had never been measured against the media they stand in for. Doing
so -- the same VAD the suite scores by, over nine excerpts from a real library, numbers only
-- showed the fixtures were wrong on every axis that matters: lines three times too long,
scenes three times too many lines, and a music-and-ambience bed **18 dB quieter** than a
real film's, where the score sits 2.6 dB under the dialogue and sometimes above it. Every
`quiet` number to date was measured against near-silence, a case real media never presents.

`longform_film` is laid out from those measurements: 40 new one-line clips in short scenes
with a long tail, passages over a minute long, and a synthesized bed at a per-scene level
drawn from the measured range, calibrated by re-measuring until it landed where film has it
(3.4 dB). `longform_film_mono` is the same layout in one language -- the library's common
case, which no fixture had -- and both carry a new assertion: the language reported for
each line must be the language spoken. Two more are shaped from 54 further excerpts:
`longform_film_bookends` has a film's opening (105 s of logo and title music before the

… [read the rest](https://github.com/ventura8/Whisper-Pro-ASR/releases/tag/v1.4.0)

### Upstream [1.3.0](https://github.com/ventura8/Whisper-Pro-ASR/releases/tag/v1.3.0)

#### Release v1.3.0 - Process Isolation, Hardware-Independent Engine Selection, and a Real-Audio Validation Layer

This release moves every vendor runtime out of the API process, makes engine selection
independent of the hardware it runs on, and adds the multilingual test corpus and remote
validation tooling that found most of the defects fixed below.

The theme running through it is a single failure mode: **a service that reports an
accelerator while quietly running on the CPU.** Several separate instances of that are
fixed here, and the guards added alongside them exist so it cannot happen silently again.

---

##### Highlights

###### Process Isolation (Architecture Change)

Engines and vocal separation now each run in their own worker process, behind a shared
duplex channel (`modules/inference/engines/worker_channel.py`).

Vocal separation is isolated on supported units only. Pre-Alchemist Intel graphics are the
exception: the UVR worker dies with SIGSEGV on Intel UHD, so isolation is gated on the
OpenVINO-reported GPU generation (`isolation_policy.py`) and separation stays in-process
there -- which means the crash containment described below does not apply on those hosts.

Three reasons, in order of weight:

- **Device-memory reclamation.** Killing a process is the only way to return a
  CUDA/ROCm/OpenVINO context's memory to the OS. In-process teardown reclaims none of it:
  an idle purge logged `CUDA VRAM=193 MB -> 193 MB (Delta: +0 MB)`.
- **Crash containment.** A native segfault in CTranslate2, ROCm or the OpenVINO GPU plugin
  used to kill the API process. It now kills one worker, which respawns on the next call.
- **Mutually exclusive runtimes.** One interpreter cannot hold a CUDA context and an
  OpenVINO GPU context, nor a CUDA torch build and a ROCm one. Separate processes are the
  only way to run them together — which is what lets a hybrid host drive both cards.

Controlled by `ASR_ISOLATE_ENGINES` and `ASR_ISOLATE_PREPROCESSING` (both on by default).
The channel handles generation stamping so a cached handle cannot outlive the worker that
issued it, segment streaming, and cooperative cancellation across the process boundary.

###### Engine Selection No Longer Depends on the Hardware

- **`ASR_ENGINE=AUTO` now resolves to `FASTER-WHISPER` on every host.** Previously AUTO
  picked a different engine per accelerator, which made the decoding behaviour — and
  therefore the transcript — a property of whichever machine a request landed on. One
  engine everywhere makes a deployment reproducible across a fleet.
- **`HYBRID_ENGINES` is off by default and opt-in.** On a host with both a CUDA/AMD GPU
  *and* an Intel GPU/NPU, `true` runs each unit's native engine in its own worker so both
  accelerators stay busy — at the cost of reintroducing per-unit engine variation.
- **`ASR_DEVICE` is now aligned with what the engine can actually drive.** CTranslate2 has
  CUDA and CPU backends and nothing else, so on Intel or AMD the device is reported as CPU
  rather than naming a device it cannot address. The unit stays in the pool for vocal
  isolation, which reaches it through ONNX Runtime.

Accelerator-specific engines remain available; they are now asked for explicitly
(`ASR_ENGINE=INTEL-WHISPER`, or `OPENAI-WHISPER` with the `amd-rocm-torch` image).

###### Code-Switched Audio

- **Per-window language re-detection** (`multilingual=True`) for auto-detected requests.
  An explicitly requested language keeps the single-language path, because the flag
  overrides the request *and* misreports what it returned.
- **Gap-filling re-transcription** (`modules/inference/runtime/gap_filling.py`): speech VAD
  confirms but no segment covers is re-transcribed in its own detected language. Fixes the
  recorded dropped-code-switched-legs defect and, as a side effect, segments stopping short
  of the clip end. Costs one VAD pass and nothing further when there are no gaps.
- **`segment_languages`** is reported per response, so a code-switched file says where each
  language was found.

###### Bug Fixes

- **Transcripts were being truncated on the way to the client.** History truncation mutated
  `task_data["result"]` in place — the same object the request handler returns — while
  `log_completed_task` only shallow-copied afterwards. Measured on a 20-minute clip: 169
  segments reaching 1202s were delivered as 100 segments ending at 765s. This had been
  recorded as an ASR "coverage" defect for some time; it was never the ASR.
- **AMD acceleration was silently disabled in every image.** ROCm pruning deleted
  `librocsolver.so.0`, which the ONNX Runtime ROCm provider links directly. ONNX Runtime
  treats a provider that fails to `dlopen` as merely unavailable — `get_available_providers()`
  still listed `ROCMExecutionProvider` while every model ran on the processor.
  `scripts/docker/verify_ort_provider_links.sh` now fails the build on an unmet provider
  dependency, so this class of fault cannot ship again.
- **OpenVINO reported an NVIDIA card as a plain Intel `GPU`**, which registered it as an
  Intel unit, handed it `INTEL-WHISPER`, and returned 500 for every request routed there —
  31 failures across the real-audio suite on the `full` image. Vendor identity now comes
  from `DEVICE_ARCHITECTURE`'s PCI vendor id.
- **The Intel NPU built a pipeline it could not execute.** The service started healthy,
  printed `ASR Runtime: OpenVINO (NPU)`, and failed every request. `modules/core/device_probe.py`
  inspects the OpenVINO IR for dynamic shapes — metadata, not a trial run — and ASR falls
  back to the CPU while the NPU keeps doing preprocessing, which it does run.
- **The ONNX variant was chosen from `ASR_DEVICE` before `ASR_PREPROCESS_DEVICE`.** On a
  hybrid NVIDIA+Intel host this loaded onnxruntime-gpu, which carries no OpenVINO provider,
  so `ASR_PREPROCESS_DEVICE=GPU` ran UVR on `CPUExecutionProvider` while the logs named the

… [read the rest](https://github.com/ventura8/Whisper-Pro-ASR/releases/tag/v1.3.0)

… and 16 older upstream releases. [View all on GitHub](https://github.com/ventura8/Whisper-Pro-ASR/releases)
