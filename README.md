---

# 🛠️ Xornop's Home Assistant Apps

A curated collection of custom Apps designed to extend the capabilities of your Home Assistant ecosystem, focusing on media automation and network privacy.

---

## 📦 Current Apps

| App | Description |
| --- | --- |
| **Subgen** | Automatic subtitle generation for your media library using Whisper AI. |
| **Whisper ASR** | Not maintained. It works, but my Subgen app can handle larger movies - Whisper ASR addon is faster though, so recommended for TV series. |
| **Whisper Pro ASR** | Basically the same as above, but this adds a couple features like chunking to save on RAM usage. Has not been stress tested but works fine. Includes the GPU options, which makes it big (about 30 GB). |
| **Whisper Pro ASR (CPU)** | Whisper Pro ASR on the CPU only, at about 5 GB instead of 30 GB. |
| **Prefetcharr** | Automatically search for the next season of a TV series in Sonarr as soon as you reach the end of the currently downloaded season. |
| **Gluetun** | A secure VPN/Wireguard routing service, optimized for seamless integration with `*arr` stacks. |
| **HA Gatekeeper** | Provides a web adress that a non-HA user can visit to trigger an action in your home - with login and long lived access tokens |
| **slskd** | A client for the Soulseek peer-to-peer network with a web UI and REST API. Optionally routes Soulseek traffic through a WireGuard VPN via a local SOCKS5 proxy. |
| **DroppedNeedle** | A self-hosted, all-in-one music platform combining library management, music discovery, requests, downloads, and streaming into a single application. |
| **QDirStat** | Disk usage analyzer. Browse a treemap of your storage right from the sidebar and find out what is eating your disk space. |
| **HA Guest panel** | Allow local access to certain specified HA entities without requiring login. |
| **HA mDNS Aliases** | Get more mDNS adresses for your local network to point at your HA instance. |
| **HA WLED Emulator** | Pretends to be one or more WLED controllers, each on its own IP address, and passes the colour on to your Home Assistant lights. Made for the Jellyfin Ambilight plugin, so Zigbee lamps can follow what's on screen. |
| **Simposter** | Custom posters for Plex, Jellyfin, Emby and Silo, or overlays on the posters you already have: who requested it in Seerr, Maintainerr leaving dates, ratings, resolution badges and more. amd64 only. |

---

## 🚀 Installation

Adding these Apps to your Home Assistant instance is straightforward:

1. Navigate to your Home Assistant dashboard.
2. Go to **Settings** > **Apps** *(formerly the App Store)*.
3. Click on the **App Store** button in the bottom right corner.
4. Click the three dots (menu) in the top right and select **Repositories**.
5. Copy and paste the following URL into the field:

```
https://github.com/Xornop/ha-Apps
```
6. Click **Add**, close the dialog, and refresh your browser. The Apps will now Appear under the **Xornop's HA addons** section.

Alternatively, click this button:

[![Open your Home Assistant instance and show the add app repository dialog with a specific repository URL pre-filled.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fxornop%2Fha-apps)

### ⏳ Installing or updating takes a while

Most of these apps are built on your own Home Assistant machine when you install or update them, and Home Assistant shows no progress while it builds: the progress stays at 0% until it's done. Some apps download a big image first (Whisper ASR is almost 1 GB, Whisper Pro ASR about 9.5 GB), so an install or update can easily take 10 to 20 minutes. Don't worry: as long as the Supervisor log (**Settings** > **System** > **Logs**, then **Supervisor** in the top right) shows no errors, it's going fine and is simply still busy.

---

## 🔄 Updates

Apps that run an upstream image on a moving tag (such as `latest`) are checked once a day. When the upstream project has a new release, the app's version is raised to match, Home Assistant offers the update, and updating pulls the newest image. Which apps are checked, and where each one's version comes from, is listed in [`.github/app-updates.yaml`](.github/app-updates.yaml). Each update also adds the upstream release notes to the app's `CHANGELOG.md`, so Home Assistant shows what changed in the update dialog. Apps that pin a specific upstream version are updated by hand.

---

## 🛠️ Support & Contributions

If you encounter any issues or have feature requests, feel free to open an issue or submit a pull request in this repository.

## Disclaimer
Use at your own risk!
