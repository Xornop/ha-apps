# Changelog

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
