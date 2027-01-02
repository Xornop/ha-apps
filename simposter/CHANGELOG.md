# Changelog

## 2.2.3

### Upstream [2.2.3](https://github.com/PJGitHub9/Simposter/blob/webui-overhaul-dev/CHANGELOG.md)

#### Fixed
- **New lines in custom text**: the Kometa collection creator and the editor's Custom Text Overlay panel used single-line inputs, so a name such as "Disney+ / TOP 10 / Movies" couldn't be split over three lines. Both are now multi-line boxes (press Enter). The renderer already drew new lines, so presets and posters made before look the same.

## 2.2.2

### Upstream [2.2.2](https://github.com/PJGitHub9/Simposter/blob/webui-overhaul-dev/CHANGELOG.md)

#### Changed
- **Documentation review**: the Architecture page still described v1.5 (Plex only, Pinia, tables that don't exist) with the v1.6 "How It Works" page below it, and is rewritten from the current code. Also fixed: the upgrade notes' old plan names, the MediUX "Apply MediUX now" step, the Tautulli webhook address (no preset needed), the longer Jellyfin/Emby/Silo webhook lookup, Boxsets and TV collections, the Security tab in the settings list, the files and environment variable references, and the contributing checks. No app behaviour changed.

### Upstream [2.2.1](https://github.com/PJGitHub9/Simposter/blob/webui-overhaul-dev/CHANGELOG.md)

Dependency updates from Dependabot. Nothing changes in how Simposter works.

#### Changed
- Backend: FastAPI 0.168.4, python-multipart 0.0.37, APScheduler 3.11.4.
- Frontend build tools: Tailwind CSS 4.3.5, PostCSS 8.5.35, Prettier 3.10.3, eslint-plugin-vue 10.14.0, @vue/tsconfig 0.9.1, minimatch 11.0.31.

### Upstream [2.2.0](https://github.com/PJGitHub9/Simposter/blob/webui-overhaul-dev/CHANGELOG.md)

Everything from the v2.2.0 betas, on top of v2.1.24.

#### Added
- **Optional login** (Settings → Security): Simposter's own login page, or your reverse proxy's (Authelia, Authentik). With the login on, webhooks need a webhook secret and the Poster API needs its key. Public address and reverse proxy IP settings.
- **"Should have overlays" flag** in the List view, with **Fix** and **This is fine**, and a **Needs a look** filter.
- **Change poster plans from the List view**, an **Overlays** column, and badges on hand-sent posters a plan will replace.
- **A title's own "If missing"** in the editor's plan card.
- **Title card uploads as JPEG** (quality 85, default) and an opt-in JPEG option for posters (PNG stays the default).
- **Download logs** and a **Debug package** button on the Logs page.
- **`{season name}`** in custom text, for a season's own name.
- Title cards in History show small pictures of the cards sent.

#### Faster
- Overlay Refresh reads settings and plans once per run, renders once for all servers, and only re-checks the title cards an edit can change.
- Title cards for a whole show are sent to every server at the same time.
- TMDb answers are cached, so missing seasons aren't asked for again all day.
- The TV List view and the vignette effect are much quicker.

#### Smaller
- The database stores MediUX data compressed and tidies old History daily (one test database went from 201 MB to 112 MB).
- Cache trims: title card clean copies kept once, smaller resend copies and History thumbnails, with a fallback for disks that can't make hard links.
- Old logs are trimmed every day, and only the newest 5 upgrade backups are kept.

#### Changed
- One set of poster plan names everywhere, with older options under Advanced.
- The first-run wizard is shorter.
- Clearer logs: one category per line, one line per send, and Problems grouped by kind.
- Docs folded from 63 pages into 30.
- The unused scripts API key is gone.

#### Fixed
- The webhook send switch in Settings → Automation is now read.
- MediUX + overlays never quietly sends nothing; "Keep the server's" with overlays draws them.
- "Database is locked" errors at busy times.
- Many editor fixes: lost TMDb ids, wrong logos, save-to-disk names, season thumbnails on Jellyfin, Emby and Silo.
- Security: login bypasses, an open redirect after login, DNS rebinding, and scripts hidden in shared overlay files.

#### Before you update
- **You can't go back to v2.1.x with the upgraded database.** To go back, restore the upgrade backup Simposter makes (`settings/simposter_<old version>.db.bak`).

The v2.1.15, v2.1.16, v2.1.22 and v2.1.23 notes below were missing from the v2.2-test changelog and are back in place; their fixes were already in the betas.

## 2.1.24

### Upstream [2.1.24](https://github.com/PJGitHub9/Simposter/blob/webui-overhaul-dev/CHANGELOG.md)

Merges PR 130 by Xornop (thank you!).

#### Fixed
- **Title cards without a TMDb key use the episode stills**: with no TMDb key (or no still on TMDb), Batch Edit and the title window drew every card on the show's backdrop and so replaced the stills the server had. A card is now drawn on the episode's own image on the media server, else the picture its last card was drawn on (kept in the new `title_card_sent.still` column), else the one Jellyfin or Emby finds online (`/Items/{id}/RemoteImages`), and only then on the backdrop. A card Simposter made is never taken for a still, and overlays Simposter drew on the server's image aren't drawn over again. The log says what a show's cards were drawn on. If that picture can't be downloaded (say a dead link from Jellyfin's online lookup), the card falls back to the backdrop. The title window's preview looks at every server that has the show, as making the cards does.
- **Overlay Refresh uses a title card image replaced on the server**: after a metadata refresh put the server's own still back, a card made with a preset was still counted as Simposter's, so no overlay was drawn on the new image. It's now compared with what was sent, and a replaced image gets the overlays when the show's plan draws them on the server's cards. Re-send all still sends Simposter's own card again.
- **Batch Edit works for shows without a TMDb key**: the poster pick, preview and render failed with "TMDB_API_KEY not set". A show and each of its seasons now draw on the media server's own poster, as movies have since v2.1.15. A season's preview no longer takes its Jellyfin id for a Plex one.
- **Maintainerr on title cards and season posters**: the show is also found by its own id on the media server, so its leaving date no longer goes missing when the TMDb/TVDB ids differ.
- **Full backup size estimate**: it comes from the real file sizes in the last backup, per title, season and title card, instead of a fixed guess.
- **Presets**: the Logo tag says "No logo" when a preset's logo is off, instead of "Any".

## 2.1.23

### Upstream [2.1.23](https://github.com/PJGitHub9/Simposter/blob/webui-overhaul-dev/CHANGELOG.md)

#### Fixed
- **A new show on Jellyfin/Emby gets its poster from Sonarr's webhook**: a show Sonarr had just added (All the Love Our Hearts Carry, in a user's log) was looked for 5 times 15 seconds apart, by its TVDB id only, and then given up. Jellyfin 10.9 and later has no TheTVDB without its plugin, so a new show there often has only TMDb and IMDb ids, and Jellyfin may still be adding it. Now:
  - The lookup also uses the TMDb and IMDb ids Sonarr sends (Radarr's IMDb id too), then the title's name and year. A name match is used only when exactly one show or movie in the library fits and the server has no other id for it that disagrees.
  - It keeps looking for about 10 minutes, with growing waits (15 s up to 2.5 min), instead of 75 seconds.
  - A lookup that gives up clears the webhook's 5-minute cooldown, so the show's next import event tries again. Before, every later episode event was skipped as a duplicate and the show never got a poster.
  - The log says plainly what happened: "Gave up on tv … after about 10 minutes: no library has it by TVDB …, TMDb … or by its name and year", and a miss on one library while still waiting is info, not a warning.

### Upstream [2.1.22](https://github.com/PJGitHub9/Simposter/blob/webui-overhaul-dev/CHANGELOG.md)

#### Fixed
- **Preset names fit in the plan box**: the Overlays (and Preset) box beside From in Settings → Libraries and in tag rules was squeezed to half the row and cut off preset names ("simposter-main" showed as "simposter-mair"). It now grows to fit the name and moves under From when the row is too narrow; on phones each box keeps its own line. Pointing at a box shows the full choice, here and in the editor's Poster plan card.

### Upstream [2.1.21](https://github.com/PJGitHub9/Simposter/blob/webui-overhaul-dev/CHANGELOG.md)

#### Changed
- **One plan box for the poster**: Settings → Libraries (the library default), each tag rule and the editor's Poster plan card now use the same box. **From** picks MediUX, Simposter design, Server's poster or Don't touch; **Overlays** sits beside MediUX or the server's poster (None or a preset; a Simposter design shows its preset instead, since it brings its own overlays); **If missing** sits under MediUX: Simposter design with a preset, or keep the server's. It replaces the five plan names in these places and takes in "While MediUX has none" and, for MediUX libraries, "Fill gaps in followed MediUX sets". On phones, Overlays goes under From. Example: From MediUX, Overlays pj2; If missing Simposter design: pj.
- **Tag rules for the server's poster pick their overlay preset**: a "Server's poster" rule can name the preset whose overlays are drawn, before the preset last sent and the library's. An overlay preset left on such a rule from an earlier MediUX choice (it did nothing then) is cleared once on update, so nothing draws differently.
- **Which tag won**: when a title has two labels or tags whose rules want different poster plans, "Why this poster" in the editor names the other rule and says which won and why (the more hands-off plan, or the higher rule).
- **Why this poster in the List view**: hover over a title's poster or plan to see where its plan comes from, what the poster is now and when Simposter last sent it.
- **Batch Edit's Set poster plan...** says after a change that Make posters (or Process) sends the Simposter design posters and that the other plans start on their own, so nothing is sent twice.
- "Until then" and "While MediUX has none" read **If missing** everywhere. The editor no longer says a MediUX plan waits for Apply (it hasn't since v2.1.19).

Nothing you've set changes: every library default, rule and title keeps its plan, overlays and fallback, and nothing is sent again because of the update.

### Upstream [2.1.20](https://github.com/PJGitHub9/Simposter/blob/webui-overhaul-dev/CHANGELOG.md)

#### Fixed
- **Docs and checks for v2.1.19**: the help page link to "How Keep the server's poster, add overlays works" works again after the plan names changed, and the overlay preset tooltip names "this library's MediUX overlay preset" as the rest of the app does. Nothing else changed.

### Upstream [2.1.19](https://github.com/PJGitHub9/Simposter/blob/webui-overhaul-dev/CHANGELOG.md)

#### Fixed
- **Overlays with scans off**: a library with "Also check for new titles when a library scan runs" off ignored its design preset when looking for overlays. Titles set to "Keep the server's poster, add overlays" (for example shows tagged by Aura) got no overlays when another app changed the poster, and MediUX titles no ranked creator had drawn on before stopped with "no overlays to draw", while Settings still showed the preset. Overlays now fall back to the library's overlay preset, else its design preset, whether or not scans make posters.

#### Changed
- **Plans act as soon as they apply**: a title that becomes "Keep the server's poster, add overlays", by hand or through a tag rule, has the overlays drawn on its current poster about a minute later, instead of waiting for another app to change the poster. Once after updating, every such title with no overlays yet gets them (one log line, no notification per title). A poster Simposter sent itself never gets them drawn twice, and imports and Batch Edit still draw their own.
- **No Apply step in the editor**: a plan changed in the editor's Poster plan card is sent right away. MediUX plans that were waiting for "Apply MediUX now" are sent once after updating.
- **Why this poster**: the Poster plan card says in one line where the plan comes from (set by hand, a tag rule or the library default), what it does, and when Simposter last sent the poster or drew its overlays. **Back to rules** clears a plan set by hand.
- **Set a plan from the List view**: tick titles in the library page's List view and pick a plan from **Set poster plan...**. After one question it's sent right away; **Back to rules** hands the titles back to the tag rules and the library default.
- **Plainer plan names**: "MediUX, with overlays", "MediUX, no overlays", "Keep the server's poster, add overlays" and "Don't touch (keep the server's poster)". Tag rules read as a sentence ("When a title has the Plex label Aura-poster, keep its poster, add overlays") and name the preset their overlays come from.

### Upstream [2.1.18](https://github.com/PJGitHub9/Simposter/blob/webui-overhaul-dev/CHANGELOG.md)

#### Changed
- **Library artwork plan is easier to read** (Settings → Libraries → a library → Artwork): rows that depend on a piece's From choice (Preset, Overlays, and what a title gets while MediUX has nothing) now sit indented under From with a guide line, in every box: Poster, Season posters, Backdrop, Thumb art and Title cards.
- **"Until then" is now "While MediUX has none"**, in the artwork plan, the setup guide and the label/tag rules, so it says what it waits for.
- **The design preset has its own part of the Poster box**: when posters come from MediUX or the server, Design preset sits under "Titles set to Simposter design", with a line saying it's for titles you switch to Simposter design by hand or that a rule sends there without its own preset, and for other choices that say "the design preset". It used to look like part of the MediUX rows above it. Nothing about what it does changed.
- **Other settings that only apply when a box is ticked are indented under it**: the retry interval and attempts (Automation → Retry queue), Scheduled cleanup, Scheduled scans, the Discord and Apprise settings (Notifications, which now use the same guide line as the rest), and the Sync tags buttons on a Radarr/Sonarr card.

## 2.1.17

### Upstream [2.1.17](https://github.com/PJGitHub9/Simposter/blob/webui-overhaul-dev/CHANGELOG.md)

#### Fixed
- **No Plex calls for Jellyfin/Emby titles on the library page**: the label lookup Batch Edit (movies and TV) makes for the titles on screen sent every title to Plex, even a Jellyfin or Emby one. On a setup with no Plex each failed in the log with "Invalid URL '/library/metadata/...': No scheme supplied". Jellyfin, Emby and Silo titles now get no Plex call (labels are read from Plex only, as the single-title lookup already did), and with no Plex set up a Plex title gets the labels its last scan stored.
- **"Plex isn't set up"**: any other Plex call made while no Plex address is set now stops at once with that message instead of the "Invalid URL" error.

#### Changed
- **The overlay log says what Seerr matched**: when an overlay uses Seerr (requester text or picture), the Data line now ends with "Seerr: requested by …", "(no picture in Seerr)" when the requester has none, or why nothing matched and which ids were tried (TMDb, IMDb, the title's id on its server). A missing requester picture now shows its cause in the log.

## 2.1.16

### Upstream [2.1.16](https://github.com/PJGitHub9/Simposter/blob/webui-overhaul-dev/CHANGELOG.md)

#### Fixed
- **Seerr requester on a title with no TMDb id**: a Jellyfin movie with only an IMDb id (no TMDb id, no TMDb key) got its poster and Maintainerr overlay, but no Seerr requester name or picture, because Seerr requests were matched by TMDb id only. Seerr keeps each title's item id on your media server (Jellyseerr's Jellyfin/Emby id, Overseerr's Plex rating key) and its IMDb id, so a title is now also matched by those. Plex keys and Jellyfin/Emby ids are kept apart, so a Plex key never matches an Emby item with the same number.
- **TMDb id from Seerr**: since Seerr keys every request by TMDb id, a requested movie with no TMDb id in the library now gets Seerr's id, in a scan, Batch Edit or the preview, with no TMDb key. Rules and overlays that use the TMDb id then work for it too. The Seerr list picks up the new ids at its next update (hourly, or at the start of an Overlay Refresh run).

### Upstream [2.1.15](https://github.com/PJGitHub9/Simposter/blob/webui-overhaul-dev/CHANGELOG.md)

#### Fixed
- **Movies with no TMDb id on Jellyfin/Emby get a poster**: a movie the media server knows only by IMDb id (no TMDb id), on a setup with no TMDb key, failed Batch Edit and webhooks with "No TMDb ID found.", while its preview worked from the server's poster. Batch now does what the preview does: with no TMDb id, or no TMDb key, it draws the preset on the media server's own poster. It never draws on a poster that already has Simposter's overlays (it uses the clean copy, or the art Simposter last drew on). No logo is added, since the server's poster already shows the title, and designs built from TMDb art (a textless poster with a logo, a backdrop, TMDb text) get the server's poster as it is, with the preset's overlays and effects.
- **IMDb-only movies are matched on TMDb**: with a TMDb key set, a scan, Batch Edit and the preview look up the TMDb id for a movie the server knows only by IMDb id, and keep it in the library cache.
- **A movie identified after the last scan**: when the library cache has no TMDb id for a Jellyfin or Emby movie, Batch Edit and the preview ask its server again, instead of waiting for the next scan.
- **ProviderIds in any case**: Jellyfin/Emby ids written as "tmdb" or "TMDb" by other metadata plugins were missed; they're now read without regard to case.
- **No TMDb key is no longer an error**: with no key set, each TMDb lookup logged an ERROR, which the Logs page listed as "TMDb request failed", and every preview warned "TMDB lookup failed". It's now said once at info level, and the preview and batch say plainly why they used the server's poster (e.g. "no TMDb id in Jellyfin, only IMDb id tt…, and no TMDb key is set to look it up").
- **Overlay Refresh draws a changed Seerr requester picture**: the picture was kept for a week by its link, and Seerr gives a local or Jellyfin user's picture the same link after it changes, so a refresh drew the old one and saw no change. Each Overlay Refresh run now downloads the pictures again (once per run), and a new picture counts as a change ("new requester picture"). A second refresh of the same title no longer reuses the first refresh's render either. Posters with a requester picture are redrawn once on the first refresh after updating.

### Upstream [2.1.14](https://github.com/PJGitHub9/Simposter/blob/webui-overhaul-dev/CHANGELOG.md)

#### Fixed
- **A batch no longer runs again when the browser sends it again**: a computer that went to sleep while a long Batch Edit ran never got the answer, and when it woke the browser sent the same request again on its own. Simposter only refused a second batch while one was still running, so each late resend started the whole run again (one 183-movie Make posters run ran four times in a user's log, each a few minutes after the last had ended, with a notification each time). Each Make posters (movies and TV), MediUX Import and Title cards press now sends a one-time id. A request with an id Simposter has already seen isn't run again: if the first run has finished it gets that run's result back, and if it is still running the page says so. The log says when a repeat was turned away. Ids are kept in memory for a day, so a restart forgets them; requests with no id (older pages, scripts) work as before.

### Upstream [2.1.13](https://github.com/PJGitHub9/Simposter/blob/webui-overhaul-dev/CHANGELOG.md)

#### Fixed
- **Shows with only a TVDB id get their TMDb id**: when a library scan (Jellyfin, Emby or Plex), a media server webhook, Batch Edit, the preview or the poster picker meets a show its media server knows only by TVDB id, Simposter now asks TMDb which show that is and keeps the TMDb id in its library cache. Title cards, MediUX import, follow and MediUX first, and copying a sent poster to the same show on another server all look a show up by its TMDb id, so they skipped such shows before. A later scan that again reports no TMDb id keeps the stored one. Needs a TMDb API key; shows TMDb doesn't know stay as they were. Existing shows get the id on their next scan or the next time Batch Edit or the preview opens them.

### Upstream [2.1.12](https://github.com/PJGitHub9/Simposter/blob/webui-overhaul-dev/CHANGELOG.md)

#### Fixed
- **Batch Edit for shows with only a TVDB id**: a show its media server knows only by TVDB id (common on Jellyfin for a new show) failed Batch Edit with "No TMDB ID found for TV show", though its preview worked. Batch Edit, the poster picker and the preview now ask TMDb which show matches the TVDB id. When TMDb has no match, the show poster, season posters and logo come from TVDB and Fanart, and the poster is still sent to linked servers (they match shows by TVDB id). The poster picker no longer answers 404 for such a show.
- **Make posters stayed greyed out after a run**: every Batch Edit run (movies and TV) cleared the template, which only opening the page sets, so the button stayed off until you left the page and came back. The template now stays, and titles that failed stay ticked with their preset so you can run them again.
- **Plex box on a server with no Plex**: Batch Edit's Send to showed a ticked Plex box on a Jellyfin or Emby library with no Plex server. It now shows only when the library's group has a Plex library.

### Upstream [2.1.11](https://github.com/PJGitHub9/Simposter/blob/webui-overhaul-dev/CHANGELOG.md)

#### Added
- **Same size for every logo**: network and streaming logo layers have a new option, *Same size for every logo*. Each logo gets the same area inside the logo box, so a long wordmark like Netflix and a square or stacked logo look alike in size; the logo width and height are now the most a logo can take. Saved as `logo_fit: "even"`; layers without it are drawn as before. The Streaming & network logos and Backdrop logos starters in simposter-assets use it.

#### Fixed
- **Channel logos**: a streaming service TMDb lists as another service's channel ("HBO Max Amazon Channel", "AMC+ Roku Premium Channel", "... Apple TV Channel") now shows the service's own logo, not the channel's stacked logo.
- **Bundled starters match simposter-assets**: the copies of the Ratings & info pills, Awards season and Spoiler blur starters that ship with Simposter (used when simposter-assets can't be reached) have the slimmer TV sizes: pills and flags about 54 px text in boxes about 1.4x the text, the award pill on its own along the bottom, and Awards season pills stacked up from the bottom left.

### Upstream [2.1.10](https://github.com/PJGitHub9/Simposter/blob/webui-overhaul-dev/CHANGELOG.md)

#### Fixed
- **Tests no longer depend on simposter-assets**: the tests for the Ratings & info pills and Spoiler blur starters installed the live copies from simposter-assets, so the bigger pills pushed there on Dec 27 broke the pills' spacing test on dev. They now use the copies that ship with Simposter, with no network. Nothing in the app changed.

### Upstream [2.1.9](https://github.com/PJGitHub9/Simposter/blob/webui-overhaul-dev/CHANGELOG.md)

Visual guides for the docs site. Nothing in the app changed.

#### Docs
- **The big picture** (Getting started): Simposter on one page, as diagrams where every box is a link: how servers, library groups, the artwork plan, rules, presets and overlays fit together, what starts a poster, and a new movie's trip from Radarr to your server, step by step.
- **What should I use?** (Getting started): four question-by-question guides that end on the setting to use and where to read more: where posters come from, how titles get posters, which artwork is which, and where overlays go. Each one's answers are also listed in a table on the page.
- **Poster doctor** at the top of Troubleshooting: the same kind of guide for "no poster arrived", fallback looks, double posters and more.
- **Clickable screenshots**: numbered points on the main screen (The interface) and the poster editor explain each part, with links.
- **Starter overlay gallery** (Overlays): every starter overlay with its picture, read live from simposter-assets, with the app's tabs and groups.
- **Enlarge** under every diagram opens it full screen, with + and − to zoom. The How it works overview links each box to its page.
- The docs build checks the links in the guides, in diagram boxes and in screenshot notes, so a broken one fails the build.

### Upstream [2.1.8](https://github.com/PJGitHub9/Simposter/blob/webui-overhaul-dev/CHANGELOG.md)

#### Changed
- **Logos are back to simposter-assets' set**: network and streaming logo layers and studio, network and streaming badges use the transparent, poster-ready logos again, as in v2.1.5 and before. TMDb's logos (v2.1.6 and v2.1.7) often have a background and don't sit well on a poster. The badge mode is called **Simposter Asset** again.
- The set is lynxstrike's "Studio Icons - Coloured - Modded" pack, based on Kodi's studio icons and licensed CC BY-SA 3.0 US. Help → Credits and the README now say so.

### Upstream [2.1.7](https://github.com/PJGitHub9/Simposter/blob/webui-overhaul-dev/CHANGELOG.md)

#### Changed
- **Studio, network and streaming badges** set to the logo mode (renamed **TMDb logo**, was **Simposter Asset**) now use TMDb's logos: the title's own studio or streaming service logo as TMDb lists it, else the name looked up on TMDb (a streaming service in the layer's country, a TV network or a company). They used to come from the logo collection in simposter-assets, which has no license, and Simposter no longer downloads its list. A name TMDb has no logo for falls back to text, as before.

… and 8 older upstream releases. [View all on GitHub](https://github.com/PJGitHub9/Simposter/blob/webui-overhaul-dev/CHANGELOG.md)

## 2.2.0-beta.18

### Upstream [2.2.0-beta.18](https://github.com/PJGitHub9/Simposter/blob/v2.2-test/CHANGELOG.md)

#### Added
- **Title card uploads** in Settings > Output, next to **Poster uploads**: title cards now have their own upload format, **JPEG** (default) or **PNG**, with their own JPEG quality (**85** by default, 50 to 100). TitleCardMaker uses about 70. Posters keep "Send posters to media servers as JPEG" (PNG by default), unchanged.
- A 1920x1080 card that went up as a PNG of about 2 MB now goes as a JPEG of about 350 KB at 85 (about 130 KB at 70), so each card uploads faster and takes less room on the media server.
- Every title card send uses it: Batch Edit title cards, MediUX title cards, cards sent by hand, webhooks and automatic sends, Overlay Refresh on title cards, and Full Copy.
- A card that's already a JPEG (a MediUX card, a card Simposter drew) goes as it is when that file is smaller than the re-encoded one, so it never grows. When overlays come off and the server's own card is put back, or a card is copied from another server, the JPEG goes as it is.
- Over Plex's upload size limit, a JPEG card steps its quality down until it fits. A PNG card keeps its JPEG fallback, as before.

#### Changed
- Existing installs: title cards switch to JPEG at 85. Pick PNG under Title card uploads to keep them lossless. The poster setting no longer changes title cards.

### Upstream [2.2.0-beta.17](https://github.com/PJGitHub9/Simposter/blob/v2.2-test/CHANGELOG.md)

#### Added
- **Download logs** on the Logs page (Activity > Logs): a **Download** button next to Refresh saves the day you're viewing as `simposter-YYYY-MM-DD.log`, or every kept day as one `simposter-logs-YYYY-MM-DD.zip`, so a log can be sent from a phone or any other device without going to the log folder. It's a plain file download, so it works in phone browsers.
- API keys, tokens, passwords, webhook secrets and the login cookie are hidden in the downloaded copy. Besides the usual log redaction, the download also hides keys written as JSON or dict text (`"api_key": "..."`), header lines (`X-Plex-Token: ...`, `Authorization: Basic ...`), tokens inside encoded addresses (`X-Plex-Token%3D...`), and keys you saved after the line was written. A short note by the button says so.
- `GET /api/logs/download` (`?date=YYYYMMDD` for one day, `?all=true` for the zip) is behind the login like the rest of the API, and only serves Simposter's own log files (`simposter.log` and `simposter-YYYYMMDD.log` in the log folder).

### Upstream [2.2.0-beta.16](https://github.com/PJGitHub9/Simposter/blob/v2.2-test/CHANGELOG.md)

#### Added
- **Change the poster plan from the List view**: click a title's plan to pick another, or **Back to rules** to forget a plan set by hand. Tick titles (the heading's box ticks every title shown) and use **Set poster plan…** in the bar at the bottom to change many at once (2,000 per request, sent in parts beyond that). The page's Filter menu and the Posters view pick up the new plans.
- **Will be replaced / Can be replaced badges** on posters sent by hand that the plan replaces. Will be replaced: the plan is MediUX and the poster isn't held back (a rule or a plan moved the title into MediUX after you sent it). Can be replaced: the plan is Simposter design, the library or the rule has a design preset, and you sent a different one, so the next automatic send puts the design back. **Keep mine** keeps your poster: on MediUX it marks the poster kept by hand (MediUX still does seasons and title cards; Resume plan undoes it), on Simposter design it sets the plan by hand to Keep server poster (Back to rules undoes it). POST `/api/library-list/keep-mine`.
- **Overlays column**: one line per piece (Poster, and for TV Seasons and Title cards) with the overlay preset drawn on it and how many seasons or episodes, or "none". "none yet" marks a plan that adds overlays to the poster with none drawn yet.
- **Overlays menu and Needs a look** above the list: filter by overlay preset, no overlays on any piece, or overlays not drawn yet; Needs a look (with a count) shows the badged and "none yet" titles.

#### Changed
- **Rules column shows the rule that decides**, such as "3 Plan: Aura-poster", instead of every matching rule. **+N** opens them all with what each decides for the title (Season posters, Title cards, Backdrop… or "nothing here (another rule wins)"), worked out the same way rule stacking picks.
- The plan cell says "rule 3" instead of repeating the rule's label; the Overlays lines under the poster and title card chips moved to the Overlays column.
- With no library picked (the TV page's default), the list uses the one library all the titles come from, so plans, rules and title cards show for a Jellyfin, Emby or Silo library too.

### Upstream [2.2.0-beta.15](https://github.com/PJGitHub9/Simposter/blob/v2.2-test/CHANGELOG.md)

#### Fixed
- **MediUX imports with overlays skipped posters the preset draws nothing on**: when the overlay preset has show overlays but no season overlays (or none at all), those season posters weren't sent anywhere. Each one was logged as an error, "preset has no overlays", once per server, and the import counted it as an error. Those posters now go out as the set made them, and the import no longer counts them as errors.

#### Changed
- **Logs page: Problems starts closed**, since the log is right below it. Opening or closing it is remembered in this browser.
- **Problems groups the same kind of line on different shows** into one row with a count: a MediUX import problem is logged with the reason first ("Import problem: season 2 on plex-1: timed out (for Bait)"), server ids like plex-1 or silo-… count as the same, older "preset has no overlays" lines are one row, and "No background URL available" for previews is one row.
- **TMDb not having a season** (a 404 for a season or its episodes, common for new seasons and specials) is logged as a note instead of a warning, so it no longer fills Problems as "TMDb request failed". Other TMDb failures are still warnings.
- "... and N more" after a MediUX import's problems is a note now, not a warning.

### Upstream [2.2.0-beta.14](https://github.com/PJGitHub9/Simposter/blob/v2.2-test/CHANGELOG.md)

#### Changed
- **Title cards for a whole show are much faster** (Batch Edit's Title cards mode, a new show's cards, set fallbacks): cards were drawn and sent one at a time, to one server after another, about 2 seconds a card. Now up to 3 cards are in flight: the next ones are drawn while earlier ones upload, and each card goes to every server at the same time (at most 2 uploads per server at once). The upload file (PNG by default) is made once per card instead of once per server. TMDb season data, season names and the preset's overlay list are read once per show instead of once per card. Counts, errors, History and the notification picture come out in episode order, as before. A log line says how long the show took per card.
- **MediUX title card imports and a card made by hand** also send to every server at the same time.
- **Batch Edit's Title cards mode** shows the card it's on ("card 120 of 278") under the show's name, and the progress bar moves during a big show instead of only between shows.

### Upstream [2.2.0-beta.13](https://github.com/PJGitHub9/Simposter/blob/v2.2-test/CHANGELOG.md)

#### Added
- **`{season name}` in custom text**: the season's own name, such as "Murder House", on season posters and title cards. It's the name your server has, or TMDb's when the server only says "Season 1", as Plex and Jellyfin often do. A season without one gets "Season 1". `{season_name}` works too. Listed under the Text field and in the poster editor docs.

#### Changed
- **`{season}` is always "Season 1" (or "Specials")**: Batch Edit, its preview, webhooks and new titles used the name the server has for the season, while the editor wrote "Season 1". To keep the name on your posters, put `{season name}` in the preset's text instead.

#### Fixed
- **A season with "Special" in its name was labelled "Specials"** in the editor's rendered posters, saves and sends. Only season 0 is now.

### Upstream [2.2.0-beta.12](https://github.com/PJGitHub9/Simposter/blob/v2.2-test/CHANGELOG.md)

#### Fixed
- **Opening a show in the editor lost its TMDb id**: for a show Plex knows only by TVDB id, `GET /api/tv-show/{key}/tmdb` wrote Plex's missing TMDb id over the one a scan had stored, so the editor had no artwork and MediUX and title cards lost the show. It now keeps the stored id, or asks TMDb. If Plex can't be reached, the stored ids are used.
- **Wrong TMDb id after the first scan**: when Plex lists two TMDb ids for a title, TMDb decides which is right. The wizard's first scan ran before the TMDb key was entered, so it guessed, and the guess was kept until a restart. The wizard now starts that scan after the API keys step, and a guess made without TMDb isn't remembered: the next scan checks again.
- **A show whose posters all failed counted as done**: Batch Edit with season posters returned `ok` even when every poster failed. Such a show is now `error`; one with only some failures stays `ok` with `seasons_failed`. Both count as failed in the message and stay ticked. A run where everything failed shows a red message and a red activity pill, and one with some failures no longer shows a green one.
- **Save to disk in the movie editor used the "default" folder**: `{library}` in the save path is now the title's library, also for API calls without a `library_id`. Editor saves are listed in History, and local saves and failures are listed under the title's own server instead of Plex.
- **Saving square art or thumb art to disk replaced the saved poster**: with a save path that names the file (the default), all three got the same name. They are now saved next to it as `<name>-square-art` and `<name>-thumb`.
- **Opening another show in the editor could first draw it with the last show's poster**, and leave that picture under Rendered Posters. The editor now starts clean and draws once the new show's artwork is in.
- **Back from an editor opened through search shows the title's own library**, and reloading the page keeps the right copy when a title is in both a 4K and a regular library.
- **Opening a season drew the same preview up to three times.** It's drawn once.
- **Setup wizard: groups arranged by hand were lost** when going back to Select libraries and on again. They stay as long as the picked libraries are the same.
- **Batch Edit changed a title's stored logo without sending one**: after saving to disk (or a poster-only send) Logos could list it under Missing logo, or show TMDb's logo as the current one. Only a logo that was sent changes it now.
- **The white logo pick could change from one time to the next** when two logos scored the same.
- **Save to disk with an image that no longer exists** failed with a server error; it now says to pick another image.
- **Season thumbnails in the show editor** were broken for Jellyfin, Emby and Silo shows.
- **Choices for servers you don't have** are gone: square art without Plex; thumb art without Jellyfin, Emby or a Silo that takes it (title window, Batch Edit, MediUX import, the artwork plan, its walkthrough and map); the Plex label setting, labels to remove and History's Plex filters. Search can open the thumb art editor. Backup / Restore, Logos and Backdrops no longer say Plex on other servers.
- **The editor and Batch Edit picked different logos**: the editor went by file names to find white logos. It now asks for the pick Batch Edit and webhooks make (which never use MediUX logos). A logo you pick yourself stays.
- **Logo and backdrop editors said nothing was cached** when opened from a title's window.
- **Activity pill**: it moves up when a bar with buttons is at the bottom of the page, instead of covering them.
- Smaller ones: disk-only runs say "saved" in Batch Results; the wizard's last page says when Auto-send is off; its "Walk me through it" and "Edit" buttons are styled; the library header counts all titles, not the page; the show page of Batch Edit follows Default Sort Order and says "shows"; the selected count uses all titles while filtering; "Import for 1 TV show"; no failed request for collections when no Plex library is picked; the thumb art designer fits a phone and its buttons are styled; opening another show in the editor no longer draws a first preview with the last show's artwork; rating sources list only the servers you have; the activity pill says how many failed after a mixed run; a missing Fanart.tv key is no longer logged as a warning for every title; an empty library page fills in while its first scan runs; show and season posters that fail in Batch Edit are listed in History.

### Upstream [2.2.0-beta.11](https://github.com/PJGitHub9/Simposter/blob/v2.2-test/CHANGELOG.md)

#### Changed
- The test build includes dev's v2.1.11 to v2.1.13 (listed below): same size for every logo, channel logos, slimmer bundled starters, Batch Edit for TVDB-only shows, the Make posters button after a run, the Plex box, and TMDb ids for shows known only by TVDB id.

### Upstream [2.2.0-beta.10](https://github.com/PJGitHub9/Simposter/blob/v2.2-test/CHANGELOG.md)

#### Security
- **While the login is on, the Poster API needs its key.** With no key set, every Poster API request (`/poster`, `/api/poster`, `/api/poster/movie/...`) is refused with a message saying so, whether the Poster API was already on when you turned the login on or you turn it on later. Before, a Poster API with no key stayed open to anyone who could reach Simposter. Settings → Security, Settings → General and the Poster API page warn when it's on without a key. With the login off nothing changes.

### Upstream [2.2.0-beta.9](https://github.com/PJGitHub9/Simposter/blob/v2.2-test/CHANGELOG.md)

#### Changed
- **Settings → Security:** "Your reverse proxy's address" is now **Reverse proxy IP (NPM, Traefik…)**, with a note that it's the proxy's IP as Simposter sees it (usually its Docker network IP), not your domain. The domain goes in **Public address (your domain, if you use one)**. Nothing else changed; saved settings stay as they were.

… and 23 older upstream releases. [View all on GitHub](https://github.com/PJGitHub9/Simposter/blob/v2.2-test/CHANGELOG.md)

## 2.0.1

### Upstream [2.0.1](https://github.com/PJGitHub9/Simposter/blob/main/CHANGELOG.md)

Docs and maintenance only. No changes in the app itself.

#### Added
- **Docs version picker.** The docs site gets Material's version selector next to the site name, with two versions built by [mike](https://github.com/jimporter/mike) on the `gh-pages` branch: **stable** (from `main`, also called `latest`, and the one the site opens on) and **dev** (from `webui-overhaul-dev`). The dev docs show a banner saying they can describe features that aren't in the latest image yet, with a link to the stable docs (`docs/overrides/main.html`). `mike==2.2.0` is in `docs/requirements.txt`; `mkdocs.yml` has `extra.version` and `theme.custom_dir`.
- `.github/workflows/docs.yml` has a new `versions` job: pushes to `main` publish `stable` (alias `latest`, set as default), pushes to `webui-overhaul-dev` publish `dev`, one at a time. It also puts `.github/docs-404.html` at the root of `gh-pages` as `404.html`, so old links without a version (such as `/Simposter/getting-started/install.html` in the README) open the same page in the stable docs.
- The old GitHub Actions Pages deploy from `webui-overhaul-dev` stays until the repository's Pages source is switched to **Deploy from a branch**, `gh-pages`, `/ (root)`; the versioned site goes live then, and the old deploy job will be removed.

#### Notes
- **Dependabot alert (Pillow, GHSA-rr9w-vmjp-9cg9, moderate)**: ImageMath integer divide or modulo can crash on a crafted 32-bit TIFF. It covers every Pillow release up to 13.0.0, and there is no fixed release yet, so nothing to update to. Simposter never uses ImageMath, so it isn't affected. Dependabot's weekly pip check will open an update once Pillow publishes a fix.

### Upstream [2.0.0](https://github.com/PJGitHub9/Simposter/blob/main/CHANGELOG.md)

Simposter v2 is now the stable release: `main` and the `latest` image move from v1.8.107 to v2.0.0. Same code as v1.9.180 on `webui-overhaul-dev`, plus the docs changes below.

#### Changed
- **Version 2.0.0.** `webui-overhaul-dev` (with the merged `simposter-v2` work) is merged into `main`, tagged `v2.0.0` and published as `latest`. Installs on `latest` get the curated "Simposter v2" highlights (majorReleases v1.9.0) and the **Welcome to Simposter v2** tour once; the setup wizard doesn't run on an existing install.
- **`v1.8-stable` branch and image** (`ghcr.io/pjgithub9/simposter:v1.8-stable`, v1.8.107) kept for going back. `branches.json` lists it as retired with a pointer to `main`.
- **Docs, Upgrading to v2**: `latest` is v2 from v2.0.0 (it said `latest` was v1.8 and to switch to `webui-overhaul-dev`); new **Before you upgrade** (make a Full backup: upgrades don't get the wizard's Before Simposter backup), first-start notes (nothing is redrawn on its own, the old webhook keeps working, the image's new memory settings), and **Going back to v1.8** (restore the `.db.bak` copy, `v1.8-stable` image). The upgrade's database copy is `simposter_<old version>.db.bak`, or `simposter_pre-upgrade.db.bak` when v1.8 hadn't stored its version since the last settings save (v1.8's settings save cleared it).
- **README**: the quick start's `webui-overhaul-dev` comment now says development builds, not v2.
- Docs: removed two empty links (Poster API, Overlays).

#### Notes
- `main` and `webui-overhaul-dev` both used v1.8.104 to v1.8.106 for different releases in December. Both sets are kept below: the ones marked `main` branch are main's, the others are webui-overhaul-dev's. Main's dependency updates were already in v1.9.164.

### Upstream [1.9.180](https://github.com/PJGitHub9/Simposter/blob/main/CHANGELOG.md)

#### Added
- Docs site: a **How it works** tab, drawn from the code as flowcharts and tables. Seven pages: an overview; **Triggers** (Radarr/Sonarr webhooks: events, ids, dry run, the 5-minute duplicate check, the wait-and-look-up, the group's other servers; library scans: setup not finished, first scan, recent webhook; Batch Edit; the editor); **The poster plan gate** (hand, rules, library default; what MediUX, a followed set or a boxset turn the plan into; other pieces); **Making a Simposter design** (which preset, Resend or render fresh, picking art and the poster/logo fallbacks, sending and afterwards); **MediUX paths** (auto pick, followed sets, boxsets); **Retries, upgrades and changes** (the retry queue job, upgraded files, posters changed on the server, Overlay Refresh); **What's never touched**. The home page lists it.

### Upstream [1.9.179](https://github.com/PJGitHub9/Simposter/blob/main/CHANGELOG.md)

#### Added
- **Simposter defaults** (simposter-assets `presets/defaults.json`, no app code change): a fourth starter title card preset, **simposter-titlecardcoded**. It's simposter-titlecard with the episode code (`{episode_code}`, 48 px, box 1500×100 at y 88%) in the second text box, and the main text box 152 px high instead of 302 so the episode name sits above it. It has no overlays. `min_version` v1.9.169, so older installs skip it. Imported with Presets → Import → **Import Simposter defaults**.
- Docs, Presets: the starter presets box says they include thumb art and title card presets.

### Upstream [1.9.178](https://github.com/PJGitHub9/Simposter/blob/main/CHANGELOG.md)

#### Fixed
- Docs site: three bullet lists that followed a numbered list (MediUX → Applying a boxset, Overlays on other artwork → Rules, Title cards → Edit one title card by hand) were drawn as extra numbered steps. They now have a lead-in line and show as bullets.

### Upstream [1.9.177](https://github.com/PJGitHub9/Simposter/blob/main/CHANGELOG.md)

#### Changed
- Docs site, "How it compares" (Why Simposter?): now a table, and the Posterizarr row is corrected. It said Posterizarr was automation-only with no manual per-item customization; it now describes Posterizarr's web UI for single titles (Manual mode with search, upload or URL and a logo browser, the Asset Replacer, Dynamic Overlays with Kometa-style YAML and a live preview studio) and its servers and triggers, from Posterizarr's own docs and release notes.
- Docs site made easier to scan: long paragraphs turned into tables, step lists, short bullet lists, "at a glance" boxes and Mermaid diagrams, with no facts dropped. Reshaped most: MediUX, the title window, poster plans, Settings, the setup wizard (a 14-step summary; the duplicate picture at the top is gone), webhooks, Batch Edit, presets, overlays on other artwork, Kometa overlays, ratings and lists, collections, History, library tools, environment variables, Silo, backups and the interface page (a List view table). Old link labels such as "OVERLAYS.md" now name their pages.

### Upstream [1.9.176](https://github.com/PJGitHub9/Simposter/blob/main/CHANGELOG.md)

#### Changed
- Docs site: the last five pages without a screenshot have one, taken on v1.9.175 with no keys, tokens, usernames or server addresses showing: the v2 tour (Upgrading to v2), Silo in Settings → Media Servers (Silo), the Retry Queue tab (History), the Collection type chooser and the Kometa collection editor (Collections).

### Upstream [1.9.175](https://github.com/PJGitHub9/Simposter/blob/main/CHANGELOG.md)

#### Changed
- Docs site screenshots retaken on v1.9.174 at 1920x1080 (Batch Edit at 2560x1440), from a real Plex + Jellyfin install with no keys, tokens, usernames or server addresses showing. The 30 old v1.8.85 screenshots are replaced or deleted (`history-retry.png`, `settings-group-card.png`, `kometa-creator.png`, `collection-chooser.png`; `settings-ratings.png` is now `settings-sources.png`, matching the tab). New shots on pages that had none: title window, title cards, backups, poster plans (a library's Edit window), MediUX boxsets, Radarr and Sonarr, overlays on title cards and thumb art, plus TV Shows grid, Help page, Poster Import, square art and the Settings General, Sources, Performance and Advanced tabs. The README screenshot is the new Movies grid.

### Upstream [1.9.174](https://github.com/PJGitHub9/Simposter/blob/main/CHANGELOG.md)

#### Added
- `scripts/docs-screenshots/`: takes the docs site's screenshots from a demo install with no real data. `mock_servers.py` runs stand-in Plex (32400), Jellyfin (8096) and TMDb (8091) servers with 12 made-up movies, 4 made-up shows and a made-up collection whose art is drawn by Pillow (`demo_data.py`). `run_demo.py` starts the app on 127.0.0.1:8003 from an empty config with placeholder tokens and points its TMDb client at the stand-in (in that process only). `seed.py` finishes setup, scans, sends six posters, adds three starter overlays, makes title cards for one show and a full backup. `capture.py` takes 41 shots at 1440x900 with Playwright into `out/` (git-ignored). Not used by the app or its tests.

### Upstream [1.9.173](https://github.com/PJGitHub9/Simposter/blob/main/CHANGELOG.md)

#### Changed
- README is short: what Simposter is, a screenshot, a feature summary, a Docker Compose quick start and links to the docs site (https://pjgithub9.github.io/Simposter/). The long feature list, screenshot table and docs table are gone; their content is on the site. The "Why Simposter?" comparison, credits and license note moved to a new docs page, `docs/getting-started/why-simposter.md` (first in Getting started).

… and 5 older upstream releases. [View all on GitHub](https://github.com/PJGitHub9/Simposter/blob/main/CHANGELOG.md)

## 1.9.167

### Upstream [1.9.167](https://github.com/PJGitHub9/Simposter/blob/simposter-v2/CHANGELOG.md)

#### Changed
- The tour, What's new, Settings → Advanced and the docs say **Simposter v2** instead of "Simposter 2" ("Welcome to Simposter v2").

### Upstream [1.9.166](https://github.com/PJGitHub9/Simposter/blob/simposter-v2/CHANGELOG.md)

#### Fixed
- **Setup backup cut off by a restart**: its copy stayed "Being made…" forever with Delete greyed out, and the existing-titles run was dropped without a word. `full_copy.mark_interrupted()` marks such a copy (wizard or manual) as stopped early at startup, so it can be deleted and the libraries it finished restored. `first_run` keeps the groups still to do in the database (`first_run_pending`); `first_run.recover()` turns them into a `notice` on `/api/first-run/status`, which the app shows once (`POST /api/first-run/notice-seen`). The run isn't picked up again by itself.
- **Removing an older webhook first**: Settings → Media Servers copied its preset only to libraries that already had their own webhook. It now goes to every library of that Radarr/Sonarr without a design preset, unless another older webhook with a preset still draws them. A library's own webhook with a preset in its address does the same for that library. The message says which libraries got it.

#### Added
- Tests: `tests/test_restart_during_setup.py`, more in `tests/test_hook_presets.py`.

### Upstream [1.9.165](https://github.com/PJGitHub9/Simposter/blob/simposter-v2/CHANGELOG.md)

#### Fixed
- **Setup backup**: a poster that couldn't be downloaded counted as "no poster" and the library as backed up, so the existing-titles run replaced posters it had no copy of. Media server clients have `read_image()` (None only when there's no such image, raises otherwise); `full_copy` records the titles it couldn't save in each library's `manifest.json` (`failed`, with `hold` for posters, season posters and logos). The wizard passes the copy's id to `/api/first-run/start` (`backup_required`, `backup_copy_id`), and `first_run` leaves those titles alone, skips a library the copy didn't finish, and skips everything when the backup never started. The app says which libraries or titles were left alone.
- **Per-library webhooks after webui-overhaul-dev**: the preset in an older webhook's address was lost when it was replaced, so a library with no design preset got no posters. New `hook_presets.copy_to()` copies it to those libraries when their webhook is added, moved, or the older webhook is removed, without turning on posters for scanned titles. The tour, the wizard and Settings → Libraries warn about a library with no design preset, and the webhook's log line is a warning.
- Wizard: a change made after going Back past Performance is saved (`saveSettings` ran once per wizard).
- A new title whose poster a followed boxset sends still gets its library's backdrop and thumb art, unless the boxset has that piece (`auto_extras.send_for_boxset_title`).
- Settings → Libraries: Discard with an empty saved **Labels to remove** list no longer leaves the page unsaved; the same for ticking and unticking a label.
- Restoring title cards in parallel no longer logs "duplicate column name" (`title_cards._ensure_sent_table`).
- v2 tour: the last page's webhook result ends with a full stop before the next sentence.

#### Added
- Wizard, Radarr & Sonarr step, and the docs: a download that lands before Finish may already get a poster.
- Tests: `tests/test_setup_backup_guard.py`, `tests/test_hook_presets.py`, `tests/test_boxset_library_backdrop.py`, `tests/test_v19165_fixes.py`.

## 1.9.164

### Upstream [1.9.164](https://github.com/PJGitHub9/Simposter/blob/simposter-v2/CHANGELOG.md)

#### Improvements
- **Dependency updates** (the Dependabot updates merged on main as v1.8.105 and v1.8.106): fastapi 0.165.0 → 0.168.3 (starlette 1.11.2), uvicorn 0.54.0 → 0.58.0, apprise 2.2.0 → 2.4.0, pydantic-settings 2.16.3 → 2.16.4, PyYAML 6.0.4 → 6.0.5; vue-router 5.3.1 → 5.7.6, @vitejs/plugin-vue 6.0.8 → 6.1.2, autoprefixer 10.5.4 → 10.7.1, eslint-plugin-vue 10.10.0 → 10.13.0, vue-tsc 3.3.10 → 3.4.3. Vite stays on 8.3.7. uvicorn 0.58 only changes defaults when the optional zttp or zuvloop packages are installed; neither is. No app changes.

### Upstream [1.9.163](https://github.com/PJGitHub9/Simposter/blob/simposter-v2/CHANGELOG.md)

#### Changed
- Artwork plan → Backdrop follows the Thumb art pattern (pj): source **Simposter design** (`design`, new in `art_plan.SOURCES`) with a **Preset** row, instead of v1.9.161's separate Design dropdown under TMDb. `design` is stored as before (`backdropSource` unset + `autoBackdropPresetId`), so sending is unchanged; **TMDb (first textless)** now always means as it is (the preset is cleared). MediUX's **Until then** offers "Make it with <backdrop preset>" (`waiting: design`, stored as `backdropWaiting` unset + `autoBackdropPresetId`). `from_legacy` shows a v1.9.161 group with a preset as `design` (or MediUX waiting `design`), `_backdrop_piece`. The Artwork walkthrough, library map and the title's plan ("Simposter design: <preset>") use the same words. Simposter design is greyed out until a backdrop preset exists.
- Batch Edit: "Backdrop: TMDb, as it is" for no preset.
- Tests in `tests/test_backdrop_collection_presets.py`.

### Upstream [1.9.162](https://github.com/PJGitHub9/Simposter/blob/simposter-v2/CHANGELOG.md)

#### Changed
- Collection posters get no overlays (pj: collections shouldn't have overlays). `overlay_engine.without_overlays()` empties the overlay lists, drops a preset's legacy `overlay_config_id` and sets `no_overlays`, which `uniformlogo.py` and the overlay-cache path in `rendering.py` honour (no preset-linked overlay either). Applied to `/api/preview` (`is_collection` or template `collection`), `/api/save`, `/api/plex/send` for collections; a Jellyfin/Emby/Silo collection send never re-renders for a "Media server" overlay rule (`_editor_render_for_server`). Collection (Simposter) presets are saved and created with empty overlay lists. UI: the editor's Overlays card is hidden for collections, and Collection (Simposter) presets have no Overlays tab (Kometa presets never had one).
- Overlay Refresh never tracks collection posters: `record_send` stops tracking (and forgets) a collection, and a group run or `prune_without_overlays` drops collection rows tracked before (`_is_collection_state`). Tests in `tests/test_collection_no_overlays.py`.

### Upstream [1.9.161](https://github.com/PJGitHub9/Simposter/blob/simposter-v2/CHANGELOG.md)

#### Added
- **Backdrop template** (`backdrop`): presets drawn by the uniformlogo renderer on the 16:9 Thumb canvas (`canvas.for_template`, `NATIVE_16X9`), like thumb art. `POST /api/presets/backdrop-new` starts one from `BACKDROP_DEFAULTS` (the plain backdrop: no fade, no logo, no text) or a copy of a backdrop/thumb art/title card preset. The thumb art designer has a backdrop kind (`ThumbArtDesigner kind="backdrop"`), and Presets has a Backdrop group with New preset, Preview (`/api/batch-thumb-preview` with `template_id: "backdrop"`) and Design. Backdrop presets pick their backdrop with `backdrop_filter` and its fallback, as thumb art presets do, and can carry thumb art overlays.
- Sending: `batch_art.send_designed_backdrop` renders the TMDb backdrop through the preset (once, or per copy when it has overlays) and sends it as a data URL to every copy, Plex included (`_send_backdrop` now takes `art_data`/`image_data`). Library groups have `autoBackdropPresetId` (artwork plan `backdrop.presetId`, shown as **Design** on the Backdrop row when the source is TMDb or MediUX with the TMDb one until then); Batch Edit (movies and TV) sends `backdrop_preset_id` next to Backdrops. No preset keeps the old behaviour (the backdrop as it is). MediUX backdrops are never redrawn; a title whose only backdrop is the server's own still gets nothing sent. The title's plan shows "TMDb, as <preset>".
- **Collection (Simposter) template** (`collection`): saved looks for Simposter-type collection posters, rendered like poster presets on the 2:3 canvas, no season settings or fallbacks. `POST /api/presets/collection-new` copies a poster or collection preset. In the poster editor a collection lists Collection presets, then Poster presets (`usePresetService().collectionMode`; the picked id sets the template), and Save As from a collection saves a collection preset. Collections stay manual only: nothing automatic was added for them.
- `GET /api/presets` leaves `backdrop` and `collection` out unless `include_thumb=1` (`NOT_POSTER_TEMPLATES`), so poster pickers don't list them; exports, the tour, onboarding's summary and the thumb art editor know both. Tests in `tests/test_backdrop_collection_presets.py`.

#### Changed
- Boxset window: with **Follow boxset** ticked the Apply button reads **Apply and follow boxset** (**Apply again and follow boxset** once applied); the title count moved to its tooltip.

#### Fixed
- Library pop-out (Settings → Libraries): Plex **Labels to remove** are compared with the saved lists (`savedRemoveLabels`, from SettingsView's snapshot), so a change marks the Server changes section and the pop-out Unsaved, closing asks to save, and Discard restores them (`reset-labels`). Before, only the page's section outline showed it, behind the pop-out.
- Thumb art editor: title card presets were listed as poster presets to fit to 16:9 (`EXCLUDED_TEMPLATES`).

### Upstream [1.9.160](https://github.com/PJGitHub9/Simposter/blob/simposter-v2/CHANGELOG.md)

#### Added
- Full copies of every library's artwork (`backend/full_copy.py`): posters, season posters, logos, backdrops, square art (Plex), thumb art (Jellyfin/Emby) and, optionally, episode title cards (`title_cards.episodes()`/`download()`), downloaded with each server's client four at a time, the server's own bytes kept. Each copy is a dated folder `config/backups/full-copies/<id>/` with `copy.json` and one folder per library (`manifest.json` maps each file to its server, item id, art type, season/episode). A copy is written once: a clash gets the item id added, never an overwrite (the per-library backups in `api/backup.py` replace their files on every run). Uses `backup_status`, so the corner popup shows it and only one backup or restore runs at a time.
- Setup wizard → **Your existing titles**: **Back up the artwork your servers have now** (ticked on a new install) and **Include episode title cards**, with a size estimate (`GET /api/backup/full-copy/estimate`) and free space. **Finish** starts the copy (`kind: "setup"`, shown as **Before Simposter**) before the existing-titles run; `first_run._run` waits for each group's libraries (`full_copy.pending()`/`wait_for()`) and skips a group whose libraries weren't copied because the copy stopped (`full_copy.covered()`).
- Backup / Restore → **Full backups** (`FullBackupsPanel.vue`): list, make (`POST /api/backup/full-copy/start`), delete, browse a library's titles with their poster, and restore ticked titles, a library or everything, by art type (`/api/backup/full-copies/{id}/titles|file|count|restore`). A restore uploads to the recorded item (falling back to a single title/year match in the library for top-level art), records the drift baseline, stops Overlay Refresh tracking of restored posters (and drops the Plex refresh label), and forgets the title-card-sent record of restored title cards. Tests in `tests/test_full_copy.py`.

### Upstream [1.9.159](https://github.com/PJGitHub9/Simposter/blob/simposter-v2/CHANGELOG.md)

#### Fixed
- No automatic posters from library scans while a new install's setup wizard is still open (`first_run.setup_finished()`, `onboarding_completed` is `"false"`), on Plex (`_new_for_auto_generate` in `api/library_scan.py`) and Jellyfin/Emby/Silo (`api/media_server.py`). A tester's log from a new install (on v1.9.157) showed the wizard's Plex scan finishing on the Group settings step, counting all 649 movies in one library as new, and auto-generate (turned on by the wizard) rendering them one by one, before the TMDb key step was done (194 failed with no key, 100 were sent to Plex in 20 minutes). v1.9.158 already makes a library's first scan a starting point; this adds the setup check, so nothing is made automatically before **Finish**. Radarr/Sonarr webhooks are unchanged. Tests in `tests/test_first_scan_baseline.py`.

### Upstream [1.9.158](https://github.com/PJGitHub9/Simposter/blob/simposter-v2/CHANGELOG.md)

#### Changed
- Setup wizard → Performance: **Send the saved copy (faster)** is the default for new installs (`existingContentMode` ref in `OnboardingModal.vue`, and the `AutomationSettings.existingContentMode` default in `schemas.py` is now `"resend"`). A re-run of the wizard still starts from the saved choice. Saved settings from before the field existed (automation settings saved without it) are read as `"regenerate"`, which is how auto-generate and the webhooks already treated them (`_read_settings` in `api/ui_settings.py`), so no existing install changes.

#### Fixed
- **New titles only** on a new install: the Plex scan compared each title with the cache from before the scan, and on a library's first scan that cache is empty, so every title counted as new. Once the wizard had turned on auto-generate (saved on the Performance step, while the wizard's first scan is often still running), the end of that scan made a poster for every title. Now a library whose titles were all unknown before the scan is a first scan: it only records the starting point and makes no posters (`_new_for_auto_generate` in `api/library_scan.py`, movies and TV). This also covers a Plex library added later. The Jellyfin/Emby/Silo scan already skipped a library's first scan (`media_server.py`). New test `tests/test_first_scan_baseline.py`.

### Upstream [1.9.157](https://github.com/PJGitHub9/Simposter/blob/simposter-v2/CHANGELOG.md)

#### Fixed
- Setup wizard: the Radarr/Sonarr webhooks are now added while **Next** on the Group settings step waits (`syncArrWebhooks` in `OnboardingModal.vue`), instead of in the background. When one fails (most often a Simposter address Radarr/Sonarr can't reach), the step shows which and why, once; **Back** fixes the address, **Next** again carries on without trying again. The Finish page says that some webhooks weren't added and where to add them. Before, the only sign was a toast that was gone while the next step was read.
- The failure message names libraries that failed the same way together (`groupReasons` in `services/arrSync.ts`) instead of repeating the whole reason for each one, and only says a Radarr/Sonarr "keeps its older webhooks" when it has some.
- Welcome to Simposter 2 tour: the Radarr and Sonarr step is now the wizard's step (`ArrStep`). Adding the first Radarr no longer switches the step to another view that hid **+ Add Sonarr** (since v1.9.99), and each Radarr/Sonarr shows its **Libraries** checkboxes, so the Libraries step's "go Back and tick the library there" is true. After the Libraries step the tour adds or moves the webhooks the same way as the wizard (`librarySyncOptions`, now shared in `services/arrSync.ts`). **Add a webhook for each library** starts unticked when Radarr/Sonarr were already connected, so stepping through still changes nothing.
- Settings → Media Servers → Webhooks: the Simposter address starts as the one this Radarr/Sonarr's webhooks already use (as the wizard does), not the browser's address, until you type one.
- Wording: the note about an older webhook for every library reads "A, B and C each still have ... next to them"; the wizard's Radarr step explains older one-preset webhooks only when there are some.

### Upstream [1.9.156](https://github.com/PJGitHub9/Simposter/blob/simposter-v2/CHANGELOG.md)

#### Changed
- Settings → Media Servers, Radarr/Sonarr card: a **Libraries** list of checkboxes, one per library of its kind (movie libraries on a Radarr, TV libraries on a Sonarr, `arrLibraryRows` in `services/arrWebhook.ts`). Ticking a library sets its `arrInstanceId` to this one, moving it from another (each library still uses exactly one); a library on another one says "on <name>". Unticking sets `arrInstanceId` to `"none"` (`ARR_NONE`): the library uses no Radarr/Sonarr, so no webhook and no tags. Staged like the rest of the card (the section turns yellow, Save sends it), and after the save `syncLibraryWebhooks` moves or removes the webhook as before, where webhooks are in use. Existing links carry over as they are.
- The card's webhook target dropdown ("Each movie library (one webhook each)") and preset dropdown are gone. **Webhooks** lists the webhooks and, for ticked libraries with none yet, one **Add webhook** button (`POST /api/arr/{id}/webhook`). Each library's webhook uses its library's design preset; older one-preset webhooks keep their preset. The list reads itself again when a save's webhook sync finishes (`simposter-arr-webhooks-synced` event).
- Settings → Libraries → Rules: the Radarr/Sonarr is shown as text with its address and an **Edit** link that closes the window and opens that card in Media Servers (`?tab=media-servers&arr=<id>`), instead of a dropdown. Rules still use its tags.
- Setup wizard (and the v2 tour): the Radarr & Sonarr step lists each one's libraries as the same checkboxes (`ArrStep.links()`); the Group settings step shows the link as text and writes it with the rest.
- Backend: `arr_client.library_arr_id` returns "" for `"none"`, saving settings keeps `"none"` instead of filling in the first enabled one, the sync's prune pass (`prune_moved`) also removes the webhook of a library that now uses none, and the one-library add refuses such a library. Messages point to the Libraries list on the card instead of Settings → Libraries. New test `tests/test_arr_library_ticks.py`.

### Upstream [1.9.155](https://github.com/PJGitHub9/Simposter/blob/simposter-v2/CHANGELOG.md)

#### Changed
- Drift detection covers collection posters, report only. A collection poster that changed on the server (scan sees a new version of a poster it had cached, `cache_collection_poster`) goes through `poster_drift.check_after_download(..., is_collection=True)`: listed under Changed Outside Simposter, and notified when the action is notify or resend. The resend action is turned into notify for collections, poster plans and overlay-only handling are skipped, and `_rerender_and_send` never redraws a collection. Collection posters are made by hand; nothing automatic puts them back. The drift list names a collection from `collection_cache`.

#### Fixed
- Setup wizard, Radarr/Sonarr step: with "Add a webhook for each library" ticked and no Simposter address (nothing typed and no existing webhook to take one from), Next stops with a message instead of moving on and adding nothing. `syncLibraryWebhooks` also reports "No Simposter address to give ..." instead of returning silently.
- Switching to per-library webhooks when one Radarr/Sonarr fails to take its new webhooks: the others still switch over (their ticked older webhooks are removed), the one that failed keeps its older ones and is named in the message. Webhooks of libraries that moved are only removed when every Radarr (or every Sonarr) took its new ones, so a moved library never ends up with none.
- Settings → Media Servers, webhooks: says why **Add webhook** is greyed out when the Simposter address is empty or doesn't start with http:// or https://.

… and 5 older upstream releases. [View all on GitHub](https://github.com/PJGitHub9/Simposter/blob/simposter-v2/CHANGELOG.md)

## 1.9.149

### Upstream [1.9.149](https://github.com/PJGitHub9/Simposter/blob/pr-116-test/CHANGELOG.md)

#### Changed
- Overlays page: the Poster / Title card / Thumb art overlay tabs moved out of the Your overlays header onto their own full-width row, 44 px tall, with an accent underline and count badge (they were a small segmented toggle).
- Overlays page: Scheduler and Advanced open by default, so they show as full sections like Your overlays and Your images. They can still be collapsed.
- Live Kometa files: roomier file cards, actions drawn as bordered buttons (Remove in red), and a status dot before each file's last result.

### Upstream [1.9.148](https://github.com/PJGitHub9/Simposter/blob/pr-116-test/CHANGELOG.md)

#### Fixed
- Radarr/Sonarr webhooks: the setup wizard and a Settings save no longer add library webhooks to a Radarr/Sonarr that still has an older webhook for every library (each title would have been sent twice). A note says which one and how to switch it.
- Settings: changing a library's Radarr/Sonarr only touches that library's webhook, not every library of that kind.
- Setup wizard: with "Add a webhook for each library" off, a library moved to another Radarr/Sonarr on the Group settings step still takes its existing webhook with it.
- Setup wizard: an edited Simposter address now also updates the existing Simposter webhooks; an address typed without http:// gets it added, and one that isn't an address shows an error instead of being skipped.
- Setup wizard: the address field shows the first Radarr/Sonarr's webhook address, not whichever answered last, and says when they use different ones.
- The note after a sync says what happened: added, moved, readdressed or removed.

### Upstream [1.9.147](https://github.com/PJGitHub9/Simposter/blob/pr-116-test/CHANGELOG.md)

#### Fixed
- Presets: a thumb art or title card preset's Overlays tab with no overlays of that kind yet now says so, with a link that opens Overlays on the right kind (it showed only "No overlays on this preset" and no way to add one). The Overlays tab shows how many overlays the preset has.
- Overlays page opens on poster, title card or thumb art overlays from a link (?kind=).

### Upstream [1.9.146](https://github.com/PJGitHub9/Simposter/blob/pr-116-test/CHANGELOG.md)

#### Fixed
- **Wizard older webhooks:** older ones ticked for removal are checked again after the new ones go in, so a webhook that became a library's own (after you moved that library) is kept and no library is left without one.
- **"Add a webhook for each library" off now adds nothing**, also when Radarr/Sonarr already has Simposter webhooks.
- **Simposter address:** the wizard shows the address your existing webhooks use; if you change it, every new webhook uses yours.
- **"On Import" warning** is back on the wizard's Radarr/Sonarr cards.
- **Settings moves a library's webhook:** changing a library's Radarr/Sonarr (or adding a library) and saving adds its webhook to the new one and removes it from the old one, where Simposter webhooks are in use.
- **One per library, also in the API:** a library's webhook can only be added to the Radarr/Sonarr it uses.
- **Addresses** show their path too, so two behind one reverse proxy can be told apart.

### Upstream [1.9.145](https://github.com/PJGitHub9/Simposter/blob/pr-116-test/CHANGELOG.md)

#### Changed
- **Simpler Radarr/Sonarr step in the wizard:** it now only connects them. Each one shows its address (host and port), with Test, the tag option, and a tick to remove older Simposter webhooks once the new ones are in. One tick, on by default, adds a webhook for each library after the next step, when each library has its Radarr or Sonarr; a note says how many were added. The per-instance Set up buttons, library lists and "Use for all" choice are gone.
- **One Radarr or Sonarr per library:** "Not linked" is gone. A library uses the one picked for it, else the first enabled one, and saving writes that in. Webhooks, tag rules and tag syncing all go by it, and Settings lists only that library's webhooks under its Radarr/Sonarr.
- **Addresses in lists:** the wizard's library step, Settings → Libraries and the poster setup guide show each Radarr/Sonarr as "Name (host:port)", and Settings → Media Servers shows the address next to the libraries that use it.

### Upstream [1.9.144](https://github.com/PJGitHub9/Simposter/blob/pr-116-test/CHANGELOG.md)

#### Fixed
- **Older webhooks reach Jellyfin/Emby libraries:** a webhook with no library in its address (or one for a removed library) now searches Plex first, then the Jellyfin/Emby libraries in your library groups, so a title in a Jellyfin-only library still gets its poster.
- **Older webhook held for a later download:** a title found by a library's webhook earlier no longer stops the older webhook on the next download, when every library's webhook misses.
- **No second drawing:** once the older webhook has run for a title, a library webhook that arrives late for it is skipped.
- **Wizard webhooks with a switched-off Radarr/Sonarr:** the wizard now reads the webhooks of switched-off ones too, so a library that isn't linked still gets its webhook in the next one.
- **Webhook docs:** "first Radarr" now says first enabled; the debugging section uses the per-library address with `&test=true`, and a wrong secret is listed as 401.

### Upstream [1.9.143](https://github.com/PJGitHub9/Simposter/blob/pr-116-test/CHANGELOG.md)

#### Fixed
- Setup wizard re-run: moving a library to a Radarr/Sonarr that had no webhook yet could leave the library with none. The wizard now uses the address typed on the Radarr/Sonarr step or another one's, adds every new webhook first, and removes old ones only once they're all in; if adding fails, the old ones stay and a note says so.
- A kept older webhook could draw a title twice when one library's webhook missed it while another library's found it. The older one now runs only when every library webhook that took the title missed it, and is dropped as soon as one finds it.
- A library set back to "Not linked" loses its webhook in the Radarr/Sonarr that no longer serves it.
- A webhook for a library that no longer exists (`?library_id=`) searches every library instead of blocking the title.
- Unlinked libraries go to the first enabled Radarr/Sonarr. Settings → Libraries says "Not linked" and explains that the link also picks who sends the library's webhook.
- A Simposter behind a reverse-proxy path keeps that path when the wizard reuses an existing webhook's address.
- Clearer message when a second Radarr/Sonarr has no library linked to it. WEBHOOKS.md now shows per-library addresses only.

### Upstream [1.9.142](https://github.com/PJGitHub9/Simposter/blob/pr-116-test/CHANGELOG.md)

#### Fixed
- Setup wizard: changing which Radarr/Sonarr a library uses moves its webhook on a re-run too, not only when Set up webhooks was pressed in that run. A Radarr/Sonarr left with no library loses its webhook, and a failed update shows a note instead of being dropped.
- A library that isn't linked to a Radarr/Sonarr gets its webhook from the first one only, as the wizard and Settings show it. The group step says so beside "Not linked".
- Webhooks with `?library_id=` in their address are recognised as that library's, and a webhook for a renamed or removed library counts as an older one.
- An older webhook skipped because a library's webhook got the title first now runs if that library doesn't have the title, so the title still gets a poster.
- Settings: a valid webhook is no longer offered for removal when only some libraries are checked, and adding one library's webhook lists older ones the same way as Each library.
- Settings → Automation's webhook URL maker needs a library; it no longer makes an address for every library.
- Webhook rate limit raised to 60 a minute, since each library has its own webhook.

### Upstream [1.9.141](https://github.com/PJGitHub9/Simposter/blob/pr-116-test/CHANGELOG.md)

`pr-116-test` branch. Fixes from the third run of the new-user and dev-to-v2 wizard walkthroughs.

#### Fixed
- **No double drawing with an older webhook:** an older Simposter webhook with no library, kept next to the per-library ones, no longer draws and sends a title a second time. Whichever arrives first makes the poster.
- **Unlinked libraries get a webhook:** a library not linked to any Radarr/Sonarr belongs to the first one of its kind (as the wizard shows), and to any Radarr/Sonarr nothing is linked to, also once another library is linked to it.
- **Wizard webhooks follow the library links:** after the group step, the wizard adds the webhooks for libraries now linked to a Radarr/Sonarr and removes the ones left in the first Radarr. In Settings, a webhook for a library linked to another Radarr is listed with the older ones.
- **One Radarr, two libraries:** the other library's webhook stops at once when Simposter already knows the title is in another library, and otherwise logs a quiet note instead of an error after its retries.
- **Settings → Automation's webhook address** uses the library's id, and an older `?group=<name>` address counts as that library's webhook everywhere (setup check, older list, duplicates).
- **MediUX title cards with no creators ranked** also come from the most popular set with title cards for shows whose poster is from MediUX.
- **Wizard re-run:** the group step keeps each library's Radarr/Sonarr link and says each library keeps its plan; the last page no longer waits on a scan it didn't start.
- **Set up webhooks** in the wizard no longer needs a default preset.
- **Finish page:** "2 thumb art presets", with poster presets first.
- Docs: which libraries a Radarr/Sonarr serves, older webhooks, and the URL maker.

### Upstream [1.9.140](https://github.com/PJGitHub9/Simposter/blob/pr-116-test/CHANGELOG.md)

`pr-116-test` branch. Fixes from the second run of the new-user and dev-to-v2 wizard walkthroughs.

#### Changed
- **A webhook for each library:** the setup wizard, the v2 tour and Settings → Media Servers add one Radarr/Sonarr webhook per library, named after it (e.g. "Simposter (Movies)"). There's no longer an all-libraries webhook. A Radarr serving two libraries gets one for each, and each finds the title only in its own library. Older webhooks with no library (the earlier all-libraries kind, or one with a preset) keep working and are offered for removal so a title isn't drawn twice. Settings → Automation's URL maker picks a library too.
- **Wizard's last page** lists the presets that are really in Presets now, shows the default poster preset by name, says MediUX and server-poster libraries keep their own posters, and on a re-run doesn't say a scan started.
- **Group settings step intro** on a re-run says each library keeps its plan until you change it.

#### Fixed
- **Title card and thumb art ticks** in the wizard name the preset they'll use, stay off when no such preset was imported, and carry that preset into each library's plan.
- **Thumb art tick for Silo** shows when Silo sends thumb art as the backdrop.
- **MediUX title cards with no creators ranked** take the most popular set that has title cards.
- **What's new** no longer pops up right after finishing the v2 tour.
- **The v2 tour's preset import** no longer resets starter presets you edited.
- **Scheduled scan:** saving the schedule in Settings starts or stops it right away, and an empty library pick saved as "None" no longer stops it after a restart.
- Docs: per-library webhooks, TVDB optional, wizard button names, when the scan starts, and MediUX with no ranked creators.

… and 5 older upstream releases. [View all on GitHub](https://github.com/PJGitHub9/Simposter/blob/pr-116-test/CHANGELOG.md)

## 1.9.134

### Upstream [1.9.134](https://github.com/PJGitHub9/Simposter/blob/pr-116-test/CHANGELOG.md)

`pr-116-test` branch. More animations and small touches across the app. All of them only play with **Settings → Advanced → UI animations** on, and none on systems set to reduce motion. Nothing works differently.

#### Changed
- **Buttons** give a little under a press (Batch Edit's bar, the app's accent and outline buttons, small buttons and chips).
- **Batch Edit:**
  - The three mode cards lift under the pointer and the picked one glows; the options below rise in when you switch.
  - The bar at the bottom slides up when you pick titles, and the "selected" count pops when it changes.
  - While an import or batch runs, a light sweeps across the bar's button and the progress bar. The button now keeps the longer progress line from v1.9.133 to one line (the full line shows when you point at it), with or without animations.
  - Each title's result slides in as it finishes; the closing "Done: …" line rises in with a glow, and an error gives a small shake. A finished step's tick pops in the Import steps.
- **Unsaved changes:** the Unsaved marks pop in (Settings header, a library's card, the dots in a library's side menu), the amber edge draws down a changed section of a library's window, and Settings sections ease into their amber look.
- **Settings:** the accent bar beside the open section grows in (sideways on phones), sections fade in when you switch, the Saved line rises in with a glow, and a save error shakes.
- **Side menu:** the accent bar beside the open page grows in.
- **List view:** rows fade in a few at a time and ease their highlight.
- **Title cards** on a show's page pop in like poster cards and lift under the pointer.
- **Toasts and the Activity panel:** the success tick draws itself in toasts and on the Activity pill when a job finishes, and a toast's cross draws in.

### Upstream [1.9.133](https://github.com/PJGitHub9/Simposter/blob/pr-116-test/CHANGELOG.md)

`pr-116-test` branch. Clearer MediUX import progress, and plainer wording for what happens when a new show or movie is added.

#### Changed
- **The MediUX import says what it's doing.** The Activity panel, the pill and Batch Edit's bottom bar used to show only "Importing MediUX sets (1 title)" and "0 of 1". Now:
  - The job is called **Importing MediUX sets for 3 shows** (or movies).
  - While it runs, the line shows the title and its step, e.g. **Fallout (1 of 3): Sending 24 title cards · 6 pieces sent so far**. Steps: looking for a set (from your creators, a named creator or the most popular), using a creator's set, sending the poster and season posters, title cards, logo, backdrop, square art or thumb art, looking at your other creators' sets for missing pieces, filling pieces the set doesn't have, and filling a title that has no set.
  - When it ends: **Done: 2 shows got a set, 1 filled while waiting for a set, 1 skipped · 9 pieces sent, 2 filled with a preset**, plus how many titles had errors. Batch Edit says the skipped ones are listed below with the reason.
  - The Activity panel's line wraps to two lines instead of being cut off, and its count reads "0 of 3 done".
  - Behind it: `mediux_follow.import_set` and `apply_to_titles` report steps through a new `on_step` callback; `/api/mediux-follow/batch` adds `current`, `step`, `index`, `sent`, `filled`, `now_line` and `finish_line`. Test: `tests/test_import_progress.py`.
- **"When should new shows get their artwork?" is now "What happens when a new show is added?"** (step 6 of a library's walkthrough). It explains that when Sonarr or Radarr adds a title, its webhook tells Simposter straight away and Simposter sends the artwork picked on the earlier steps.
  - "Send posters for new shows on their own" is now **Make the poster for each new show automatically**, shown only when the poster is a Simposter design, since a MediUX or server poster is always sent for new titles. Its help says that off means new titles keep the server's poster until you make one, and that backdrops, thumb art and title cards have their own switches.
  - "Also when a library scan finds a new show" is now **Also check for new shows when a library scan runs**, for a library Sonarr or Radarr doesn't manage or as a backup if a webhook is missed.
  - The same wording in a library's Artwork settings: the poster's **Auto-send** is greyed out and ticked for MediUX and server posters, with a tooltip saying why; the scan option and the other Auto-send tooltips say "when Radarr or Sonarr adds a new title". Same in the library map, Help and the docs (`MEDIA_SERVERS.md`, `USER_GUIDE.md`).

### Upstream [1.9.132](https://github.com/PJGitHub9/Simposter/blob/pr-116-test/CHANGELOG.md)

`pr-116-test` branch. A design pass on Batch Edit so its three tabs look alike. Looks and wording only; nothing works differently.

#### Changed
- **Batch Edit's tabs share one set of styles** (`components/batch/batchTabs.css`, loaded from `main.ts`). Create posters, Import from MediUX and Title cards each had their own copy, with different gaps, tick box sizes and alignment, dropdown heights (32, 34 and a taller padded box) and main buttons. Now:
  - Boxes and their text line up the same way in every tab: 16 px tick boxes and radio buttons sitting on the first line of their text, help text under its option in the same size and colour, and the same space between options and between sections.
  - Dropdowns and text boxes are all 34 px high with the same corners, border and text size.
  - The main button of Create posters and Title cards is the app's usual accent button, full width, the same size in both; small buttons (Walk me through it, All options, Switch to Import from MediUX) all use the app's small button size.
  - Warnings are the same amber box in both tabs that have one (Title cards' note on replacing followed cards was plain orange text).
- **The page title** is **Batch Edit** for TV too (it said TV Show Batch Edit), matching the side menu.
- **Wording**: the Create posters tab reads "Make them with a preset" (was "Render with a preset"); the Title cards tab opens with "Makes or checks the episode title cards of the selected shows in one go"; its link to the other tab reads **Switch to Import from MediUX**; Settings paths use arrows like the rest of the page; your creator order is separated with dots.
- **Batch Edit's run summary** uses the theme's text colours in place of fixed light-blue and grey ones, so it matches the rest of the page.
- Removed the page's old, now unused styles for the Create tab (`.checkbox-label`, `.form-control`, `.btn-process` and the like in `BatchEditView.vue` and `TvBatchEditView.vue`).

### Upstream [1.9.131](https://github.com/PJGitHub9/Simposter/blob/pr-116-test/CHANGELOG.md)

`pr-116-test` branch. Fixes from pj's test of v1.9.130: a library's walkthrough and unsaved changes, and a simpler Batch Edit Import from MediUX.

#### Fixed
- **A library's Walk me through it opened behind the library's window** (Settings → Libraries, **Edit**). Walkthroughs now open in front of it (`GuideShell.vue`, z-index 1300 over the window's 1200), and Escape in a walkthrough closes only the walkthrough, not the window behind it (a capture listener that stops the key there).
- **Changes in a library's window didn't show as unsaved.** The page's yellow outline sat behind the window and the footer line was plain grey. Now each changed section (Linked libraries, Artwork, Rules, Server changes) is marked **Not saved yet** with an amber edge, the side menu shows a dot beside it, the footer says what changed in amber, and the group's card says **Unsaved** once the window is closed. **Done**, the Close button, Escape or a click outside asks to **Save changes**, **Keep editing** or **Discard changes** (puts the group back as it was saved). The window compares the group with its last saved copy, which the Settings page now keeps from the moment it loads (`initialLibraryGroups` was only filled after the first change, so the window had nothing to compare with). Plex labels to remove aren't part of that check yet.

#### Changed
- **Batch Edit, Import from MediUX** is simpler:
  - The tab opens with three steps (pick the titles, check the choices, press Import) and **What the import will do**, the choices in plain sentences. Every option is folded under **All options**, numbered in the walkthrough's order: whose sets, pieces, when a set is missing a piece, when no set is found, fill with, titles that already have MediUX artwork, overlays. The three tick boxes for titles Simposter sent to before are now one choice (start over, give them the new set, or leave them).
  - **Walk me through it** waits until titles are picked, since it asks about them, and is also in the bar at the bottom.
  - **Import** moved to the bar at the bottom, next to the titles you picked; it was at the top and the bar's **Go to import** only scrolled there. The bar shows a one-line summary of the choices, progress while it runs, and **See results** afterwards.
  - The choices start on: your creator order only (no most popular fallback; most popular sets when no creators are ranked), every piece, gaps filled for now, titles with no set filled and watched, **The rule's or library's choice** as the fill, and **Start over with these choices** (`defaultChoices` in `services/batchGuide.ts`).
  - The walkthrough's step on gaps, and the form, now say that filling or trying your other creators can mix and match, so a show's title cards may not all look alike.
  - The walkthrough's summary and the tab's summary come from one function (`describeChoices`).

### Upstream [1.9.130](https://github.com/PJGitHub9/Simposter/blob/pr-116-test/CHANGELOG.md)

`pr-116-test` branch. Every walkthrough and guide now looks like the rest of Simposter.

#### Changed
- **Walkthroughs share one frame** (`components/common/GuideShell.vue`): the Poster setup guide now uses the same frame as the library Artwork and Batch Edit walkthroughs. The frame uses the app's own pieces: the theme's surface and border, the main **Next** and **Use these choices** buttons in the accent style of Send to Media Server, **Back** and **Cancel** in the quiet outline style, a "Step 2 of 6" line with a progress bar, choices as selectable rows (the picked one is outlined in the accent colour, like the Send to Media Server list), grouped choices in quiet cards, warnings in the app's amber, and a summary box on the last step. Escape closes it.
- **UI animations** (Settings → Advanced): with them on, a walkthrough fades in like the app's other windows, each step rises in, and the progress bar slides along. With them off, or with reduced motion set on your system, nothing moves.
- **First-run setup, What's new in Simposter 2 and Tour of the pages** used fixed dark colours, so they ignored the theme. They now take their colours from the theme (Neon, Slate, Dracula, Nord, OLED and Light), and fade in like the other windows with UI animations on. Layout and wording are unchanged.
- Batch Edit's **Walk me through it** button uses the app's outline button style.

### Upstream [1.9.129](https://github.com/PJGitHub9/Simposter/blob/pr-116-test/CHANGELOG.md)

`pr-116-test` branch. Guided walkthroughs for a library's Artwork and for Batch Edit's Import from MediUX, in the style of the Poster setup guide.

#### Added
- **Walkthrough for a library's Artwork** (Settings → Libraries, a library's **Edit**, Artwork, **Walk me through it**; `components/settings/LibraryArtGuide.vue`): one question at a time, like the Poster setup guide. Where posters come from (Simposter design, MediUX (auto pick), Keep the server's) and what each means, what MediUX titles get until a creator has a poster, overlays, season posters, title cards, backdrop and thumb art, when new titles get their artwork, filling new seasons and episodes of followed sets, and how rules and a title's own plan win over the library. It ends with what the library will do in plain sentences. **Use these choices** fills in the Artwork box; nothing is saved until **Save Changes**. It warns when MediUX (auto pick) is picked with MediUX off or no creators ranked.
- **Walkthrough for Batch Edit's Import from MediUX** (**Walk me through it** at the top of the tab; `components/batch/MediuxBatchGuide.vue`): whose sets, which pieces, what happens when a set lacks a piece (your other creators first, fill for now, or leave it), titles with no set, Fill with, titles that already follow a set (leave, replace, or start over), MediUX (auto pick) titles and overlays, then a plain summary. It starts on the form's current choices, and **Use these choices** fills in the form; nothing is sent until **Import**.

#### Changed
- The artwork plan's linked choices (MediUX posters bring MediUX title cards; a title card source change) live in `services/artPlanEdit.ts`, shared by the Artwork box and its walkthrough. No change in behaviour.

### Upstream [1.9.128](https://github.com/PJGitHub9/Simposter/blob/pr-116-test/CHANGELOG.md)

`simposter-v2` branch. Title card overlays, contributed by Xornop in pull 116 (thank you!), then reworked and tested on `pr-116-test` so they work like poster overlays: their own overlay kind, title card presets, overlays on cards Simposter designs, and Maintainerr episode collections.

#### Added
- **Overlays on the server's own title cards** (`backend/title_card_overlays.py`). Title card overlays are their own kind of overlay, put in a **title card preset**, and a show gets that preset for its title cards next to its poster preset:
  - **Overlays page**: two lists, **Poster overlays** and **Title card overlays** (the `overlay_configs.shape` column, `"card"` or NULL for a poster; `shape` in the save request and share files, kept when a save leaves it out). **New poster overlay** / **New title card overlay** make one of the kind shown; the editor previews it in its own shape (`PREVIEW_W`/`PREVIEW_H` computed: 416x234 for a card, 380x570 for a poster) and its Poster test value is fixed to **Title card** (`episode`). A title card overlay is previewed on a TV show only (the picker lists TV libraries only) and on an **Episode** you pick: its own title card as the server has it, before Simposter's overlays (`GET /api/overlay-preview/episodes`, `GET /api/overlay-preview/episode-image`), with that episode's code, title and numbers in the text layers. The show's backdrop stands in when the episodes can't be listed. A **Full-card image** layer (the Full-poster image layer, named for title cards) stretches over the whole card; picking an image the shape of the whole card or poster (within 2%) for an **Image** layer turns it into one, and an Image layer that already has such an image offers **Stretch it over the whole title card** (an Image layer is drawn at its own pixel size, so a 1920x1080 frame on the 2000x1125 card stopped short of the edges). Text layers get an **Episode** group: `{episode_code}`, `{episode_title}`, `{episode}`, `{season_number}`.
  - **Presets**: a title card preset has an **Overlays** tab now, offering only title card overlays (poster presets and the poster editors offer only poster overlays). They are drawn on every title card made with the preset: the server's own cards (below) and cards Simposter designs with it. The **title card designer** has them on its **Extras** tab (**Overlays**), and its preview draws them for the picked episode (the preview sends the show's TMDb id, and `/api/preview` reads that episode's values with `title_card_overlays.design_metadata()`; it used to look the TMDb id up as a server key, so no Maintainerr data matched). Saving changed overlays offers **Refresh title cards** for the shows drawn with it (`/api/overlay-refresh/by-preset` and `/run-preset` handle `template_id` `titlecard`).
  - **Libraries**: the artwork plan's **Title cards: Keep the server's** has **Overlays: None / Overlays from <title card preset>** (group field `titleCardOverlayPresetId`, the plan's title card `overlayPresetId`). A label/tag rule's **Title cards** has **Keep the server's, with overlays** and a preset (rule piece `titlecard: {send: false, overlayPresetId}`), stacking like the rule's other pieces. The Libraries map and a show's Plan list say "Keep the server's, with overlays from <preset>" (not for Leave alone or MediUX shows, which never get them). With MediUX posters the stored choice is kept, unused, for a switch back.
  - **Designed cards** (`title_cards._send_designed`): a card made with a title card preset (Make title cards, Send to S01E05) gets the preset's overlays drawn for that episode on each server. The card as designed is kept as its clean copy with a `title_card_overlays` record of `template_id` `titlecard-design`, so Overlay Refresh redraws it from that copy with the preset's current overlays when what they show changes (an episode joining a Maintainerr collection), and puts the design back when nothing applies. A card sent from the designer with overlays the preset doesn't have saved is kept as sent (its record has no preset). Turning a library's server-card overlays off leaves designed cards alone, and the run fetches fresh Maintainerr/Seerr/list data for their presets too (`prepare_states`).
  - Drawn on each episode's own image at 16:9 (`overlay_only.render_overlay_only()` takes a canvas size now). An episode is checked like a poster of its season (the show's ids, ratings and media info), and for Maintainerr against its own collections first: Maintainerr's **episode** collections are read now too (`maintainerr_data.TYPES` has `episode`, matched by the episode's server id only, `lookup_episode()`; an older Maintainerr that refuses episodes keeps the rest), then the season's and the show's. The overlay editor's preview on an episode does the same (`/api/overlay-preview-metadata` takes `episode_key`), with the Poster rule `episode`. A card where nothing applies is left as the server has it.
  - The server's image is kept as a clean copy in `config/cache/title_card_base/`, and the overlays are always drawn on that copy. It is only downloaded again when the server's change stamp moved (Plex/Jellyfin `list_episodes()` now also return the episode's `season_key`); a new image becomes the new clean copy, the same card re-encoded is recognised by its fingerprint. One record per server and episode (table `title_card_overlays`, with the preset it was drawn with).
  - **Overlay Refresh** does the group's title cards after its posters on whole-group runs, and picked ones on their own (keys `card:{server}:{show}:{episode}`, so **Refresh these** after a check includes them). Saving a title card overlay offers to refresh the shows whose title card preset has it (`/api/overlay-refresh/by-overlay`). New episodes get their overlays a couple of minutes after a Sonarr or Tautulli webhook, and once more 15 minutes later.

… [read the rest](https://github.com/PJGitHub9/Simposter/blob/pr-116-test/CHANGELOG.md)

### Upstream [1.9.127](https://github.com/PJGitHub9/Simposter/blob/pr-116-test/CHANGELOG.md)

`simposter-v2` branch (cloud agent).

#### Changed
- **Code housekeeping, no change in behaviour.** The largest backend and frontend files are split into smaller ones. `backend/api/batch.py` -> `batch_shared.py`, `batch_render.py`, `batch_tv.py`, `batch_movie.py`; `backend/api/webhooks.py` -> `webhook_helpers.py`, `webhook_lookup.py`, `webhook_sync.py`; `backend/api/movies.py` -> `asset_cache.py`, `library_scan.py`, `local_assets.py` (their routes are included last, so the route list is unchanged). The old modules re-export every moved name. History page drift tab and retry queue logic moved to `useHistoryDrift` and `useRetryQueue`; the movie and TV Batch Edit pages share their list, filter, paging and cache code through `useBatchList` and `useLibrarySessionCache`. ARCHITECTURE.md and WORKFLOW.md point to the new files. Files changed by the title card overlays work (pull 116) were left alone.

### Upstream [1.9.126](https://github.com/PJGitHub9/Simposter/blob/pr-116-test/CHANGELOG.md)

`simposter-v2` branch (cloud agent).

#### Security
- **Vite 8.3.5 -> 8.3.7** (GitHub advisory GHSA-p4f5-76q4-ffq7, CVE-2026-140097): the Vite dev server could run code sent to it when exposed to the network with `--host` or `server.host`. Only `npm run dev` was affected; the Docker image only uses Vite to build the frontend, so it was not. Lockfile now has rolldown 1.2.19. No app changes.

### Upstream [1.9.125](https://github.com/PJGitHub9/Simposter/blob/pr-116-test/CHANGELOG.md)

`simposter-v2` branch (cloud agent).

#### Changed
Docs only; no app changes.
- **Guides match the app as it is now.** README, User Guide, Getting Started, Collections & Posters, Overlays, Media Servers, Poster API and Webhooks: poster plans (Simposter design, Server poster + overlays, Keep server poster, MediUX) and how rules stack replace the old poster mode wording; Collection type (Kometa or Simposter); Presets Import and Export; Follow again; Plex label to add; Radarr/Sonarr Add webhook and Tag the titles Simposter manages; Settings pages as they are now; the setup wizard's Your existing titles step.
- **Env vars documented:** ALLOWED_ORIGINS, WEBHOOK_SECRET, MDBLIST_API_KEY and PLEX_MOVIE_LIBRARY_NAMES.
- **Tidied:** a repeated Presets line and collections paragraph removed, and a dead link fixed.

## 1.9.124

### Upstream [1.9.124](https://github.com/PJGitHub9/Simposter/blob/simposter-v2/CHANGELOG.md)

`simposter-v2` branch (cloud agent).

#### Changed
Presets and Overlays pages cleaned up. Wording and layout only; no API or stored data changes.
- **Presets: one card shape per template.** Poster, Thumb art, Title card and Collection (Kometa) always show, empty ones included, each with its preset count, a line saying what that image is, and a **New preset** button that opens the create form (primary when the group is empty). Thumb art and title card keep their create forms (moved inside the button); poster and Kometa get "copy a preset you have" plus a pointer to Save As in their editors.
- **Presets: jump bar** under the header with each template and its count; a click scrolls to the group (smooth with animations on) and highlights its heading.
- **Presets: Import and Export in the page header.** The Import presets box at the bottom of the page is now a window from the Import button (same paste box, Open file, and Import Simposter defaults).
- **Presets: Edit shows the preset in the preview** (poster, thumb art, collection), and the previewed preset is tagged "In preview".
- **Presets: preview picker.** "Preview on" (a random movie / show / season / Pick a movie…) and an **Another** button replace the four buttons; changing either renders the preset in the preview again on the new title.
- **Presets: fallback chips in words** and only when they can happen: "No textless poster: skip", "No logo: other preset", thumb art "No backdrop: skip". "Season config" chip is now "Own season look".
- **Overlays: Your overlays and Your images are full width**, one above the other (they were side by side at half width, which squeezed the overlay buttons). Overlays are a grid; each shows "N layers · uses X of your images", an Edit button and a ⋯ menu (Share as a file, Delete…). Import is one menu (Simposter overlay, Kometa overlay files).
- **Overlays: Your images** remembers whether it's open, shows "8 images, 7 in use", and each tile shows which overlays use it ("In 2 overlays", or "Not used" with a dashed border), a checkerboard behind transparent images and a visible Delete… button. Deleting an image in use lists the overlays first. Upload takes several files at once, and files can be dragged onto the box. Pickers say "Pick an image..." (was "Select asset...").
- **Boxsets:** the apply button says "Apply to 1 movie and follow boxset" when Follow boxset is ticked.

#### Added
More effects under Settings → Advanced → UI animations (off with the setting off and for systems set to reduce motion): small menus grow from their button, an opened preset / New preset form / the Your images grid rise into place, image tiles pop in and shrink away with the rest sliding over, image tiles and overlay rows lift under the pointer, the Your images box breathes while files are dragged over it, jump bar chips ease, the "In preview" tag pops, and the Presets preview fades in on each new render.

### Upstream [1.9.123](https://github.com/PJGitHub9/Simposter/blob/simposter-v2/CHANGELOG.md)

`simposter-v2` branch (cloud agent).

#### Changed
One naming rule across the UI: a **template** is a kind of image (Poster, Thumb art, Title card, Collection) and a **preset** is a saved look for one template. Wording only: stored data, settings keys, API paths, webhook URLs and export files are unchanged.
- **Template Manager is now "Presets"** (sidebar, page title, Quick start guide, every "Edit it in ..." message, docs). The page's groups are headed by the template name (`templateLabel`) with a preset count. `/presets` is a new alias of `/templates`, so old links work.
- **Collections have a type.** `kometa` shows as **Collection (Kometa)** (was "Collection art") in Presets, export, History, the v2 tour and onboarding. The collection picker is "Collection type: Simposter / Kometa" (was "Choose your creator: Simposter Creator / Kometa Creator"); Simposter-type collections use poster presets. Kometa editor kicker: "Collection · Kometa".
- `/api/templates/list` names: Poster (was Uniform Logo), Collection (Kometa) (was Kometa Style); group label Posters (was Basic). Ids unchanged.
- History's fallback line shows the fallback preset's name (or the template name) instead of raw ids like `uniformlogo/stock-poster`; filter option "All templates".
- Wording where "template" meant a preset: thumb art tooltip in Batch Edit, preview hint ("uses the poster defaults"), batch error ("select movies and a preset"), Retry Queue button tooltips, Poster plan "Simposter design" tooltip, Image and logo defaults help, Notifications MediUX descriptions, Performance overlay cache help, MediUX First Discord/Apprise summary ("Made with your preset", "N with your preset") and its "no preset to fall back to" error.
- Other meanings renamed so "template" isn't overloaded: Poster API and onboarding "URL templates" → **URL formats**; text overlay hint "template variables" → **placeholders**; Kometa import "Template file" → **Kometa template file** (Kometa's own term).
- README tagline "Preset-based poster generation"; User Guide section renamed **Presets** with the rule; Collections & Posters guide lists the templates (Poster, Thumb art, Title card, Collection) and notes backdrops have no presets.

### Upstream [1.9.122](https://github.com/PJGitHub9/Simposter/blob/simposter-v2/CHANGELOG.md)

`simposter-v2` branch (cloud agent).

#### Changed
- **Try a title** shows what the Library default gives a piece no rule sets, e.g. "Library default (Server's + overlays)", using the library map's own Library default row (6ec8b26, pushed without its own version).

#### Added
More effects under Settings → Advanced → UI animations. All are off with the setting off (the default) and for systems set to reduce motion, short (0.2 to 1 s), and mostly transform/opacity.
- **A poster that was just replaced glows** once in the accent colour on its card (Movies and TV Shows), when the card's poster changes after a send, resend or refresh. Loading a poster for the first time doesn't count.
- **The poster plan badge pops** on a card when it changes (for example when a title starts following a MediUX set).
- **Resend tick draws itself** on a poster card when a resend goes through.
- **Editor previews fade in** when a new render arrives (movie, TV, Kometa creator, thumb art, title card, square art), so you can see the preview really changed.
- **Activity tray:** jobs slide into the list and out of it, the rest close up, a job's row lights up when it finishes, and the pill pulses once when a job finishes (red if it failed).
- **Messages (toasts)** slide out when they go and the others close up; a thin bar along the bottom shows how long each will stay. `useNotification` now keeps each message's duration.
- **Placeholder posters while a library loads** on Movies and TV Shows, with a soft shimmer (new `components/common/LoadingTiles.vue`).
- **Try a title** (poster plan rules): a row lights up when ticking a label or tag changes what that piece gets or which rule decides it.
- New `v-flash` directive (`frontend/src/directives/flash.ts`) for one-shot change highlights; it adds nothing with animations off. The Settings help text lists what the setting now covers.

### Upstream [1.9.121](https://github.com/PJGitHub9/Simposter/blob/simposter-v2/CHANGELOG.md)

`simposter-v2` branch (cloud agent).

#### Changed
- **Label and tag rules stack, piece by piece.** A title that matches several poster plan rules (Plex labels and Radarr/Sonarr tags alike) now gets each piece (poster, season posters, backdrop, thumb art, title cards) decided on its own, only by the matching rules that set it. A piece a rule leaves on "Same as library" is not its say. When two matching rules set a piece differently, the hands-off choice wins ("Keep the server's" season posters, "Don't send"), the same idea as "Keep server poster" winning the poster plan; a tie goes to the higher rule. A piece no rule sets follows the Library default. So Aura-style labels can be one rule per piece Aura handles, e.g. Aura-poster keeps the server poster, Aura-titlecard sets Title cards to "Don't send", and a show with both gets both. Before, one rule won the whole title and the other rules' pieces were ignored. The poster plan itself is still picked as before (strongest rule; label beats tag on a tie). A title that matches one rule gets exactly what it got before. Webhooks, auto-generate, MediUX first, drift checks and overlay refresh all read the stacked plan through `piece_plan._rule_for_key`.
- Which rules each title matched is stored in a new `poster_rule_hits` table, written with the poster plan rules (`poster_mode.evaluate_group` / `evaluate_item`); tag matches are kept while Radarr/Sonarr can't be read. A title not checked since this version uses the single winning rule as before until its library's rules are next applied.

#### Added
- **"Same as library" poster plan for a rule** (`mode: "library"`): the rule matches titles and sets only its other pieces, and never decides the poster.
- **Rules screen shows how rules combine:** a numbered "How rules work together" list, a number on each rule (higher wins a tie), a row of chips under each rule that lights up the pieces it sets and dims the ones it leaves to the library (click one to open Other pieces), and a "Try a title" box: tick the labels or tags a title has and see which rule decides each piece.
- **Plan list in the title window's Poster plan card:** each piece, what it gets, and which rule (or the Library default, or a choice made by hand) decided it, with the rules the title matched. New `piece_plan.title_pieces()`, returned as `pieces_plan` by `GET /api/poster-plan`. It also says when a server-poster show gets no library title cards ("The library's title cards go with a Simposter design poster. A rule can set Title cards to Send them.").

### Upstream [1.9.120](https://github.com/PJGitHub9/Simposter/blob/simposter-v2/CHANGELOG.md)

`simposter-v2` branch (cloud agent).

#### Added
- **Follow again.** A season poster you stopped following shows a "Follow again" button in the title window's Season posters list. It sends that one season's poster from the set it followed (to every copy of the show) and follows it again; the other seasons and pieces are left alone, and the title's poster mode stays as it is. A poster, logo, backdrop, square art or thumb you stopped following, or changed by hand, gets a "Follow <creator> again" link under its tile that does the same for that piece. New `mediux_follow.refollow()` and `POST /api/mediux-follow/refollow`.
- **Title cards say where they came from.** In the title window's Title cards section, a card followed from a MediUX set has a "Set followed" badge on the image, and its line reads "Following <creator>" (hover for the set number). Cards made with a title card preset or the designer read "Made in Simposter", or "Made in Simposter · pending set upgrade" when the show follows a creator's title cards and that creator's set has no card for the episode yet (the new-episode check sends and follows theirs once they add it; not when MediUX first manages the show or the episode's followed card was replaced on purpose), a set card you stopped following reads "<creator>'s, not followed", and the rest read "Server's own". Simposter now records whether each card it sends came from a set or was made here (`title_card_sent.origin`); cards sent before this version count as made here when no set follows them. New `title_cards.card_source()`.

### Upstream [1.9.119](https://github.com/PJGitHub9/Simposter/blob/simposter-v2/CHANGELOG.md)

`simposter-v2` branch (cloud agent). Also lists the fixes pushed earlier today under v1.9.118 (b9ca0a9 to cc4fe88), which had no changelog entry of their own.

#### Changed
- **Notifications name each item's library.** MediUX First, MediUX Following, MediUX boxset, Art Changed Outside Simposter and the Auto-Generate summary list their items under a bold library heading in Discord (one heading per library, so a run that touches Movies and TV Shows shows both), and as "Movies:" lines in plain Apprise. The name is the library group's name (as in History and backups), else the Plex library's name. The Auto-Generate summary drops its single "Library" field, since each title now sits under its own library. Title card notifications get a "Library" field. Lists are cut at whole lines to fit Discord's 1024-character field limit. New `backend/notify_lines.py` (`Line`, a `str` that carries its library, and `library_name()`).
- **MediUX creators show their rank:** "backdrop from Koltom (#3)", where the number is the creator's place in Settings → Sources → creator ranking. A creator who isn't ranked shows the name alone. Used in MediUX First, MediUX Following ("updated in the set by Koltom (#3)", was "in Koltom's set"), set fallbacks and title card notifications. New `mediux_ranking.creator_label()`.

#### Security (b9ca0a9, 2aa4e81, 8ff7b04, 594ce66)
- Backups and cleanup trash refuse ids that leave their folders (path traversal).
- New origin guard refuses writes a browser marks as coming from another website; CORS allows localhost and the new `ALLOWED_ORIGINS` env var only. Local dev origins (127.0.0.1, [::1]) are let through. Database downloads are sent with `Cache-Control: no-store`.
- The unused `/plex/upload-season-poster` endpoint (it fetched any URL) is gone. SSRF checks resolve every IPv4/IPv6 address and block metadata addresses.
- Preset ids are unique across templates (`/presets/save` returns 409 on a clash).
- Discord and Apprise URLs are masked like other secrets, left out of a database download without secrets, and a failed test no longer shows or logs the webhook token.
- The rate limiter reads X-Forwarded-For only from trusted proxies.

#### Fixed (f61b8a9, 78a03f0, 594ce66, 8ff7b04, 2aa4e81, 9063020)
- Failed sends and saves are no longer shown as successful (editors, Save to disk, Settings). A poster one server refused names that server and its reason.
- Scheduler: scheduling the library scan no longer wipes the cleanup schedule; schedules follow Settings → General → Timezone ("UTC", the default, keeps the container's zone); cron weekdays count from Sunday ("0 3 * * 0" ran on Mondays).
- Cleanup no longer flags cached TV show, collection or season posters as orphans, and refuses a history of 0 days or less.
- Batch Stop no longer cancels webhook and auto-generate items running at the same time, and stops overlay-only items.
- A full Settings save no longer erases the log settings, an older open page no longer puts back an older preferred server or collection matches.
- Webhook season posters follow the library's season choice for overlay-only shows.
- Editors: switching season no longer shows the old season's images; an older render can't overwrite a newer preview.
- MediUX follow runs one check at a time; retry rows at the attempt cap are removed; MediUX switched off says so instead of "can't be read"; Settings → Sources has a MediUX "Check now" button.
- Backups: a re-run keeps its manifest; Plex and Jellyfin/Emby/Silo libraries in one group get separate folders; art a server has no slot for is skipped, not failed.
- Saving: an unknown library gets "Unknown library" instead of its id, and "Dig (2026) (2026)" becomes "Dig (2026)". The status badge says Emby for Emby.
- Radarr/Sonarr webhook add (f666138, cc4fe88): uses the `WEBHOOK_SECRET` env var too, logs Radarr/Sonarr's own reason, keeps the message until closed, waits up to 120 s for Radarr's save, and when Radarr's test call can't reach Simposter, says so and names the address to check.
- Logs page: "Today" is centered with the search box. Plain error messages instead of raw exception text in 31 API errors.

#### CI (745c30d)
- CI runs every `tests/test_*.py`, a real `vue-tsc --build` type-check, and `scripts/check_version.py`.

## 1.9.118

### Upstream [1.9.118](https://github.com/PJGitHub9/Simposter/blob/simposter-v2/CHANGELOG.md)

`simposter-v2` branch (cloud agent). Notes: `ai_repo/simposter/v2-notes/poster-plans.md` (v1.9.118).

#### Changed
- **Exported presets:** thumb art, title card and collection art presets no longer carry season settings. None of them use seasons; the settings were leftovers from the poster preset they were started from.
- **Simposter defaults** (simposter-assets, no update needed): **Import Simposter defaults** now also brings two thumb art presets (simposter-thumb, stock-thumb) and three title card presets (stock-titlecard, simposter-titlecard, simposter-logotitlecard). Versions before v1.9.102 skip them.
