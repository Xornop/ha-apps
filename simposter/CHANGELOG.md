# Changelog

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
