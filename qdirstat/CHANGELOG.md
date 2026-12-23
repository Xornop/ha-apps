# Changelog

## 26.12.2

### Upstream [26.12.2](https://github.com/jlesage/docker-qdirstat/releases/tag/v26.12.2)

Changes in this release:
  - Updated baseimage to version 4.15.4, which brings the following changes:
    - The underlying distro packages have been updated to get all security updates.

## 26.12.1

### Upstream [26.12.1](https://github.com/jlesage/docker-qdirstat/releases/tag/v26.12.1)

Changes in this release:
  - Updated baseimage to version 4.15.3, which brings the following changes:
    - Fixed web interface failing with an error when the browser reclaims an idle H.264 decoder.
    - Fixed web interface not painting the newest decoded full-screen frame.
    - Fixed web interface failing with an error when the browser window is resized.
    - The underlying distro packages have been updated to get all security updates.

### Upstream [26.11.3](https://github.com/jlesage/docker-qdirstat/releases/tag/v26.11.3)

Changes in this release:
  - Updated baseimage to version 4.15.1, which brings the following changes:
    - Fixed issue that could affect application window display.

### Upstream [26.11.2](https://github.com/jlesage/docker-qdirstat/releases/tag/v26.11.2)

Changes in this release:
  - Updated baseimage to version 4.15.0, which brings the following changes:
    - Added web microphone support.
    - Added H.264 encoding support for a moving screen in the web interface.
    - Web audio sample rate is now 48000 Hz.
    - Web audio now skips near-silence.
    - The web interface now shows the browser's own mouse pointer.
    - Improved responsiveness of screen updates in the web interface.
    - Fixed one-pixel border showing above the main application window.
    - Fixed main window un-maximizing on Alt+drag.
    - Fixed web audio staying off after the web interface reconnects.
    - Fixed idle JPEG refresh delaying the next interaction.

### Upstream [26.11.1](https://github.com/jlesage/docker-qdirstat/releases/tag/v26.11.1)

Changes in this release:
  - Updated QDirStat to version 2.0.1.

### Upstream [26.09.1](https://github.com/jlesage/docker-qdirstat/releases/tag/v26.09.1)

Changes in this release:
  - Updated baseimage to version 4.14.0, bringing the following changes:
    - The web interface can now be installed as an application on a computer or phone.
    - Fixed host clipboard synchronization disabling itself.

### Upstream [26.08.2](https://github.com/jlesage/docker-qdirstat/releases/tag/v26.08.2)

Changes in this release:
  - Updated baseimage to version 4.13.2.

### Upstream [26.08.1](https://github.com/jlesage/docker-qdirstat/releases/tag/v26.08.1)

Changes in this release:
  - Updated baseimage to version 4.13.1, bringing the following changes:
    - Host clipboard sync can now be controlled via environment variable and web UI toggle.
    - Improved reliability and security of the web interface.
    - Improved reliability and security of services.

### Upstream [26.07.1](https://github.com/jlesage/docker-qdirstat/releases/tag/v26.07.1)

Changes in this release:
  - Updated baseimage to version 4.12.6, bringing the following changes:
    - Added the ability to run the container with read-only filesystem.
    - Added the ability to configure the shell used by the web terminal.
    - Enabled window shadows to improve support of GTK4 applications.
    - Switched to fastcompmgr as the X compositor.
    - Updated TigerVNC to version 1.16.2.
    - Updated noVNC to version 1.7.0.
    - Improved web authentication compatibility with reverse proxies by using relative redirects.
    - Force usage of the local X display to avoid connecting to the host X server in Docker host network mode.
    - Fixed regression causing container startup failure when the container engine automatically mounts files under /run.

### Upstream [26.05.1](https://github.com/jlesage/docker-qdirstat/releases/tag/v26.05.1)

Changes in this release:
  - Added the ability to automatically scan a folder on startup.

### Upstream [26.03.1](https://github.com/jlesage/docker-qdirstat/releases/tag/v26.03.1)

Changes in this release:
  - Updated baseimage to version 4.11.3, bringing the following changes:
    - Enable xcompmgr output only when debug is enabled.
    - Enhanced self-signed certificates by including the Subject Alternative Name (SAN) and using the container hostname instead of a dummy domain name.

… and 37 older upstream releases. [View all on GitHub](https://github.com/jlesage/docker-qdirstat/releases)
