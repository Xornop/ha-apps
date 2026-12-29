# Simposter

Home Assistant app for [Simposter](https://github.com/PJGitHub9/Simposter):
template-based poster generation for Plex, Jellyfin, Emby and Silo. Make
clean, consistent custom posters with TMDb/TVDB/Fanart.tv/MediUX artwork,
or keep the posters your server already has and only add overlays.

- **Overlays**: resolution, codec and rating badges, lists, and much more,
  built in a live-preview editor.
- **Seerr** (Seerr, Overseerr, Jellyseerr): show who requested a title,
  their avatar, the request date, status and 4K.
- **Maintainerr**: "Leaving soon" layers with the removal date.
- **Automation**: batch editing, new titles on each library scan,
  Radarr/Sonarr webhooks and scheduled overlay refreshes.

The app currently runs a test image from the `ha-test` branch of
[Xornop's fork](https://github.com/Xornop/Simposter/tree/ha-test)
(`ghcr.io/xornop/simposter:ha-test`): Simposter's `webui-overhaul-dev`
(development) branch plus fixes that are being tested,
with a small launcher on top. Nothing is built from source, so installing
and updating only download that image.

**Requirements**: an amd64 (x86-64) machine, such as an Intel NUC or any
other PC. Simposter publishes its image for amd64 only, so the app doesn't
run on aarch64 (Raspberry Pi).

## Installation

1. Settings > Apps > App store > ⋮ > Repositories, and add:
   `https://github.com/Xornop/ha-apps`
2. Find **Simposter** in the store and install it. This downloads
   Simposter's image; nothing is compiled.
3. Start the app, then open its web UI (port 8003). A setup wizard walks you
   through your media servers, API keys and libraries.

## Configuration

Every option is optional: all of them can also be set from Simposter's own
Settings page, which is where you'll normally manage them. Values filled in
here are passed to Simposter as environment variables at start-up.

| Option              | Default | Description                                                    |
| ------------------- | ------- | -------------------------------------------------------------- |
| `log_level`         | `INFO`  | `DEBUG`, `INFO`, `WARNING` or `ERROR`.                         |
| `tmdb_api_key`      |         | TMDb API key (artwork, metadata).                              |
| `tvdb_api_key`      |         | TVDB API key (TV artwork).                                     |
| `fanart_api_key`    |         | Fanart.tv API key (logos, collection artwork).                 |
| `plex_url`          |         | Plex address, e.g. `http://192.168.1.10:32400`.                |
| `plex_token`        |         | Plex token.                                                    |
| `jellyfin_url`      |         | Jellyfin address, e.g. `http://192.168.1.10:8096`.             |
| `jellyfin_api_key`  |         | Jellyfin API key.                                              |

Emby, Silo, Radarr/Sonarr, Seerr, Maintainerr, MDBList and the rest are set
up in Simposter's Settings.

### Without a TMDb key

Simposter needs a TMDb key to make its own posters (the **Simposter design**
poster plan). Without one, you can still put overlays on the posters your
media server already has: in Simposter, open Settings > Libraries, click
**Edit** on a library and set its **Poster plan** (under Library default) to
**Server poster + overlays**.

## Data

Everything Simposter stores (its database, rendered posters, uploads and
logs) lives in the app's config folder,
`/addon_configs/<id>_simposter/` on the host, so it's included in Home
Assistant backups. `/share` is mapped too, for posters you want to export
or pick up from elsewhere.

## Moving from a local build

To keep the data of a Simposter you ran as a local app (for example
`/addons/simposter_seerr`), stop both apps and copy the contents of its
config folder (`/addon_configs/local_<slug>/`) into this app's
(`/addon_configs/<id>_simposter/`), then start this app. Simposter upgrades
the database on start-up.

## Updating

The app follows Simposter's `webui-overhaul-dev` image, which is republished on
every change. Home Assistant only downloads it again when the app itself is
updated or rebuilt:

- To get the newest Simposter straight away, open the app and click
  **Rebuild** (⋮ menu). That pulls the current `webui-overhaul-dev` image; your
  settings and posters are kept.
- A new app `version` in `config.yaml` (and the `io.hass.version` label)
  makes Home Assistant offer it as an update, which does the same.

## Notes

- Not run through HA ingress: Simposter's web UI expects to be served from
  `/`, not from a subpath, so it's exposed on its own port (8003) instead.
- Simposter talks to your media servers over their APIs; it doesn't need
  access to your media files.

## License

This app packaging is provided as-is. Simposter itself is licensed under
the MIT license; see the [upstream repository](https://github.com/PJGitHub9/Simposter).
