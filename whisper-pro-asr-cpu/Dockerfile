# Upstream's `cpu` edition: Whisper on the CPU only, about 5 GB on disk.
# The whisper-pro-asr app is the same on the `full` edition (about 30 GB),
# with the GPU options.
FROM ventura8/whisper-pro-asr:cpu

USER root

# Upstream bug (since 1.3.0): the check of a downloaded Faster-Whisper model
# demands preprocessor_config.json, which only the large-v3 models have, so
# every other model (tiny, small, medium, ...) is thrown away as corrupt and
# never loads. faster-whisper doesn't need that file, so it's left out of the
# check. If upstream changes this line, the edit simply does nothing.
RUN sed -i 's/("config.json", "preprocessor_config.json", "tokenizer.json")/("config.json", "tokenizer.json")/' \
        /app/modules/core/model_integrity.py

COPY run.sh /run.sh
RUN chmod +x /run.sh

ENTRYPOINT ["/run.sh"]
