# Wraps a ready-made image instead of building it: the ha-test branch of the
# Xornop/Simposter fork (upstream's webui-overhaul-dev plus fixes being tested)
# is published to GHCR on every push, so installing or updating the app only
# pulls that image and adds the launcher (no Node, npm, apt or pip here).
# That image is amd64-only, hence arch: amd64 in config.yaml.
ARG BUILD_FROM=ghcr.io/xornop/simposter:ha-test
FROM ${BUILD_FROM}

# Run as root inside the app container (/config is the app's own folder).
ENV PUID=0 \
    PGID=0 \
    UMASK=0022

COPY run.py /run.py

# run.py turns the app options into env vars, then hands over to the image's
# own entrypoint (/usr/local/bin/docker-entrypoint.sh).
ENTRYPOINT []
CMD ["python3", "/run.py"]

LABEL \
    io.hass.version="2.1.23.1" \
    io.hass.type="app" \
    io.hass.arch="amd64"
