# Changelog

## 3.6.1

### Upstream [3.6.1](https://github.com/DroppedNeedle/DroppedNeedle/releases/tag/v3.6.1)

#### v3.6.1 (2027-01-01)

A follow-up release (12 commits since `v3.6.0`) adding 1-click and bulk replacement in Audio health, stronger Spotify album matching with manual album overrides, a calmer admin health indicator, and fixes across concerts, Wanted held-copy links, Spotify sync compilations, the player bar, and the edition sheet.

Available on Docker Hub and GHCR as `:latest`, `:beta`, and `:v3.6.1`, plus `.deb`, `.rpm`, Linux server tarballs, and the standalone web UI archive on this GitHub release.

The database upgrades on first start after an automatic verified pre-upgrade backup (Settings > Backups). If you ever need to roll back to `v3.6.0`, restore that backup: this release includes 1 forward-only schema migration (`0251`).

##### New

- **Audio health 1-click and bulk song replacement:** Replace damaged tracks directly from Library Management > **Audio health** (`?tab=audio-health`) with **Find replacement** on individual rows or multi-select bulk replacement (up to 100 tracks via **Select all replaceable**, **Replace N**, and **Group by album**, confirmed on paper). Selected tracks on the same matched album share one pinned album search, rows show live stages (**Queued**, **Searching**, **Needs review**, **Downloading**, **Importing**) with surgical per-track **Cancel**, and unmatched or editionless albums link to **Match album first** / **Choose edition first**. Incoming replacements always run FLAC MD5, fake-lossless transcode, and decode checks even when landing forensics are off, allow equal-tier replacements for targeted tracks without weakening normal quality upgrades, and move old files to the recycle bin while keeping plays, ratings, favourites, and playlists.
- **Spotify manual album overrides and playlist album-match picker:** Playlist owners can match missing songs by hand from **Match album** beside "No album found yet" or **Match album...** / **Change matched album...** in the row menu, searching MusicBrainz albums, browsing an artist's discography, or pasting a MusicBrainz release or release-group URL or MBID. On Spotify-sourced songs, **This Spotify album** applies across the owner's playlists (and saves a per-user override reused by future imports, sync passes, and Saved Albums re-imports for non-compilation albums), while **Only this song** changes just one row and is the default for compilations. Matched rows show "Matched by you", **Clear manual match** resets them to automatic matching, and **Add to MusicBrainz** (Harmony) now appears only while no album is found yet.
- **Calmer admin health indicator:** Opening the top-bar health popover or visiting **Settings > Health** marks current problems seen per admin in that browser and calms the red or amber button into a quiet bell with a severity dot while issues remain open. The popover lists the worst three issues with severity chips, **New** markers, and direct **Fix** links; count changes on already-seen problems stay quiet, info-only notices start quiet, and new or returning broken and warning problems bring the button back. Narrow phones also keep the wide DroppedNeedle wordmark when Jam is absent.

##### Fixed

- **Spotify album matching:** Batch-prefetched MusicBrainz Spotify album URL relations (25 uncached albums per lookup, cached 30 days found and 1 day missing) before playlist imports, saved albums, and sync passes. Matched both release and release-group titles across edition notes, subtitles, trailing artist names, `&`/`and`, and apostrophes, added partial-ISRC checks for multi-track listings, allowed single-artist `Album + Compilation` groups when Spotify does not mark them as compilations, and tightened tie-breaking toward Official releases and stronger ISRC proof.
- **Spotify sync compilations:** In **Whole albums** mode, songs left on a compilation (Spotify marks it as one, or MusicBrainz types its release group Compilation or Soundtrack or credits it to Various Artists) are now requested by themselves instead of as the whole compilation (@m18Roboshi, #1253). Classification is cached beside `rg_studio` with a single cached background release-group lookup for uncached groups, keeping proven studio albums whole and moved songs on the artist's own album.
- **Concerts (JamBase, Ticketmaster, Skiddle):** Added a cached JamBase artist name fallback when a MusicBrainz ID lookup returns HTTP 400 `identifier_invalid` (7-day cache for followed artists, 30-day negative cache for library-only artists, rejecting conflicting MBIDs and ambiguous homonyms, handling merged/deleted tombstones and optional TBA start dates). Paced JamBase by actual 2xx billed calls instead of total attempts and seeded the 20-hour window from SQLite on startup so restarts and settings kicks cannot double-spend. Upgraded shared concert name matching across JamBase, Ticketmaster, and Skiddle to preserve Unicode letters, fold diacritics and typographic punctuation, keep symbol-prefixed names like `$NOT` distinct, veto ambiguous Ticketmaster homonyms, cap duplicate Skiddle IDs, and validate `YYYY-MM-DD` dates consistently.
- **Wanted held-copy links:** Still-hunting album rows waiting on held files now show **Held copy waiting** instead of an overdue retry time (@m18Roboshi, #1248). Owners and admins get a **Review held copy** button that opens `/downloads?held=<id>#queue-to-decide` filtered straight to that entry (even past the first page or with no download client configured, with **Show all held files** to clear), while non-admin co-requesters see "waiting on requester's held copy".
- **Player bar meta row:** Prevented the tracking chip and genre pill from overflowing into the track count on tight rows by allowing the queue label to ellipsize, capping or hiding the genre pill to fit, and collapsing the scrobble chip to a clock icon with tooltip and screen-reader label.

… [read the rest](https://github.com/DroppedNeedle/DroppedNeedle/releases/tag/v3.6.1)

## 3.6.0

### Upstream [3.6.0](https://github.com/DroppedNeedle/DroppedNeedle/releases/tag/v3.6.0)

#### v3.6.0 (2026-12-31)

A major feature release (237 commits since `v3.5.0`). Play your library on Sonos rooms, manage individual tracks inside per-user libraries with optional auto-recycle for unheld songs, explore the rebuilt Sound Hub and Mastering Lab with audio forensics, receive outbound notifications over ntfy, Discord, or webhooks, schedule upcoming releases for release day, and work faster across genres, playlists, held imports, and a Cmd+K search slip.

Available on Docker Hub and GHCR as `:latest`, `:beta`, and `:v3.6.0`, plus `.deb`, `.rpm`, Linux server tarballs, and the standalone web UI archive on this GitHub release.

The database upgrades on first start after an automatic verified pre-upgrade backup (Settings > Backups). If you ever need to roll back to `v3.5.0`, restore that backup: this release includes 13 forward-only schema migrations (`0238` through `0250`).

##### New

###### Playback, Sonos, and lyrics
- **Sonos speaker playback:** Play your library in local Sonos rooms over UPnP (Settings > Hardware) with S1 16-bit and S2 24-bit format capping, LAN-scoped guards, a disk-backed speaker audio cache, and Signal Path receipts, plus an optional Sonos Cloud Control driver with OAuth account linking under Profile (@ThomasSteinbach, #1234).
- **Sound Hub, 2D Sound Map, and Queue DJs:** Added the `/sound` hub with an interactive deep-zoom 2D Sound Map (album sleeves, region labels, coordinates, artist evolution threads, and lenses), Sonic Journeys with suggested trips and acoustic-arc previews, a private 24-hour Listening Clock with Time-of-Day mixes and IANA timezone sync, a multi-tag Sound Tags explorer, skip learning across Radio and mixes, curated `sound_tag` smart playlist rules, Similar Albums by Ear, OpenSubsonic moods and Jellyfin tags, 30-second iTunes track previews, and five zero-outbound-HTTP Queue DJ personalities (`bridge`, `freeze`, `deep_cut`, `lineage`, `scout`) with Crate by-ear suggestions.
- **Mastering Lab, Audio Forensics, and audiophile deck:** Added single-pass audio forensics (FLAC MD5 verification, effective bit depth and padded 24-bit detection, EBU R128 LRA, DR14, 4x True Peak, 80-bin waveform peaks, 68-band spectral profiles, on-demand spectrograms, and sparse spectral transcode checks), an Audio Health tab with library badges, loudness-matched A/B and blind ABX comparison, opt-in anti-fake-FLAC, corrupt MD5, and DR upgrade protection with held-file overrides, a Signal Path paper receipt, waveform seekbar, MIT AutoEq profiles, native IIR BS2B crossfeed, multi-rig DSP, and analog VU and phase scope meters.
- **Word-synced sing-along lyrics:** Exposed optional word cues, duet singer alignment, background vocal rows, line end times, and translation/pronunciation layers in the local lyrics API (preserving LRCLIB word-synced end times), with live highlighting, layer toggles, and click/Enter line-to-seek in the desktop and mobile player.
- **Mobile Now Playing sheet and Save Queue as Playlist:** Replaced the cramped phone bar below 768px with a calm 68px mini-bar and swipe-up full-screen Now Playing sheet (`Playing`, `Up Next`, `Lyrics`, `Sound`), and added Save Queue as Playlist from the queue toolbar with shuffle preservation, scope toggle, 200-track batching, and retry support.

###### Libraries, genres, and organisation
- **Per-track user libraries:** Users with their own library can now add, request, or remove individual songs on an album rather than only whole albums, enforced across catalog reads, Subsonic/Jellyfin apps, smart playlists, sound analysis, spectrograms, and single-track lookups (@ThomasSteinbach, #1183).
- **Auto-recycle unheld songs:** Optional maintenance flow (Settings > Retention) that tracks songs explicitly removed by every holder and not kept by playlists, shares, live Jams, open waits, or wanted watches, then moves them to the recycle bin after a configurable grace period, with a live dry-run preview (@ThomasSteinbach, #1184).
- **Genre workbench and assisted album genre editor:** Added a Genres tab in Library Management with distinct genre counts, multi-target collapsing rules, punctuation/spacing folding, opt-in MusicBrainz subgenre hierarchy rollup, casing modes, editable starter packs, JSON/YAML import and export, and an assisted per-album genre editor with cached MusicBrainz/ListenBrainz suggestions and per-album or artist-wide Undo.
- **Mass select and bulk add for library views:** Added server-side bulk add-from-view across In nobody's library and On the server with Select all, Shift+click range selection across Grid and List views, Not in my library and Select mode toggles, and chunked approval writes for cards with over 100 waiting adds.
- **Split preview workbench and curator cover picker:** Added a 1280px 60/40 split preview layout in Library Management with a sticky paper diff slip and `j`/`k`/`Space`/`Enter` keyboard triage (plus an inline diff strip in Tag Editor), and added a Curator Cover Picker that pins local or Cover Art Archive covers or uploaded images in a content-addressed sidecar surviving scans and backups.
- **Genre display, admin paths, and edition undo:** Showed genre in the player, on album pages, and on shares (@m18Roboshi, #1212), added admin-only library-relative folder and file paths on album pages and expandable track details, and surfaced an automatic-edition Undo plate on album pages plus 1-click Undo slips when removing tracks from the queue.

###### Acquisition, notifications, and imports
- **Outbound ntfy, Discord, and webhook notifications:** Added per-user (ntfy, Discord) and admin (ntfy, Discord, signed HMAC-SHA256 webhook) notification targets with a transactional coalescing outbox, SSRF guards, and eight library and request event hooks (@m18Roboshi, #990, rebased as #1170).

… [read the rest](https://github.com/DroppedNeedle/DroppedNeedle/releases/tag/v3.6.0)

## 3.5.0

### Upstream [3.5.0](https://github.com/DroppedNeedle/DroppedNeedle/releases/tag/v3.5.0)

#### v3.5.0 (2026-12-21)

A major release (402 commits since v3.4.0, including everything from `v3.5.0-beta.1`, `v3.5.0-beta.2`, and fixes since). Per-user libraries arrive alongside Jams for shared live listening, a 2D customisable Home board with Card Studio, compound smart playlists and filters, custom ListenBrainz-compatible scrobble servers, shared CSS themes, self-hosted LRCLIB support, a rebuilt acquisition and quality pipeline, and redesigned Settings and Profile pages.

Available on Docker Hub and GHCR as `:latest`, `:beta`, and `:v3.5.0`, plus `.deb`, `.rpm`, Linux server tarballs, and the standalone web UI archive on this GitHub release.

The database upgrades on first start after an automatic verified pre-upgrade backup (Settings > Backups). If you ever need to roll back to v3.4.0, restore that backup: this release includes 35 forward-only schema migrations (`0203` through `0237`).

##### Breaking Changes and Channel Updates

- **Docker `:dev` tag retired; `:latest` and `:beta` channels simplified.** `:latest` tracks the highest stable release only. `:beta` follows the newest release overall (beta or stable) and automatically turns on beta update notifications in-app. If you were tracking `:dev`, switch your image tag to `:latest` or `:beta`.
- **Public Deezer API removed for metadata and previews.** Unauthenticated calls to `api.deezer.com`, `link.deezer.com`, and `cdn-images.dzcdn.net` are removed across previews, artist photos, Deemix barcode lookup, song links, and keyless top songs. Keyless top songs now use iTunes artist lookup (via MusicBrainz Apple Music links, Wikidata, or exact-artist search). Deemix downloads and user `deezer.com` links still work as before.
- **Global identification pause switch removed.** Retired the global identification pause switch (`migration 0228`) in favour of normal background scheduling and backoff.

##### New

###### Libraries, playlists, and sharing
- **Per-user libraries:** Admins can give each account its own library view across Home, Discover, search, charts, lists, Subsonic/Jellyfin apps, and playback. Listeners can add, request, and remove albums the server already holds, with admin approval flows for requests.
- **Jams (shared live listening):** Host a Jam from the web player queue or a Subsonic app, listen in sync with the host, let participants suggest, skip, and reorder tracks, and invite guests with a share link or QR code even without an account (@m18Roboshi).
- **Smart playlists and smart filters:** Build compound smart filter rules across tracks, albums, and artists (rating, favourite, artist, genre, year, play count, last played, date added, album artist, duration, lossless) with an inline searchable genre picker, up to 16 rules across a nested all/any level, and random, play count, rating, or last-played sorts (@phillip9933). Import Navidrome `.nsp` smart playlists into pre-filled drafts, detect smart playlists from Navidrome remotes, sync edits safely with revision checks, and expose saved smart playlists read-only in Subsonic and Jellyfin apps via an account toggle under Profile > Apps and sharing.
- **Duplicate copies, repeated recordings, and shared ratings:** Switch Duplicates between Albums and Repeated recordings to list verified recordings held on two or more release groups (@Meliadolin). Find other copies of a verified recording, flag playlists holding another copy, rate every copy at once, and choose whether to share ratings across copies (@phillip9933).
- **Library tables and server play totals:** Added a sortable album table, configurable track list columns, original release date sorting, and indexed server play totals for artists, albums, and tracks (@phillip9933), plus per-album cover refresh and local folder cover pickup.
- **Shared play queue and share links:** Share one play queue between the web player and connected Subsonic apps, play share links as albums or playlists, and preview link metadata (@m18Roboshi).

###### Home, appearance, and Settings
- **Customisable Home board and Card Studio:** Arrange Home on a 2D board with drag-and-drop placement, build custom cards in the visual Card Studio or sealed code editor, hide empty cards automatically, and connect admin-configured external RSS/JSON feeds or plugin card routes.
- **Personal and shared CSS themes:** Save custom CSS as named themes in the Profile Custom CSS rail with dirty-editor confirmation and 8-second Undo on apply, share themes with other signed-in users to apply or fork, and review, disable, re-enable, or delete shared themes from admin moderation (@Meliadolin).
- **Redesigned Settings and Profile:** Regrouped Settings into six clear groups (Music through Connections), folded Library, Download Client, People, Look, and Server into unified rows with one save bar, moved Discover and Sidebar into Profile with cross-area search, and added single-setting search with direct links.
- **Turntable cover colours and Downloads jump bar:** The Listening Room deck's record tints from the album cover, and the Downloads queue summary counts act as jump links straight to their matching sections (expanding History when jumping to the crate count).

###### Services, acquisition, and apps
- **Custom ListenBrainz-compatible scrobble servers:** Admins can configure up to 10 named ListenBrainz-compatible servers (such as Koito or Maloja) under Settings > Services, and listeners can link a token and toggle scrobbling and Now Playing under Profile > Scrobbling, isolated from official ListenBrainz, MetaBrainz, and Discover.
- **Self-hosted LRCLIB server address:** Configure an optional custom LRCLIB base URL under Settings > Metadata with a built-in Test button, direct local/LAN routing, isolated cache keys, and no 60/hr lookup cap.
- **JamBase live events source:** Added JamBase as a live events source with per-source sweeps, quota protection, and reorderable source priority (@lalpou).

… [read the rest](https://github.com/DroppedNeedle/DroppedNeedle/releases/tag/v3.5.0)

## 3.4.0

### Upstream [3.4.0](https://github.com/DroppedNeedle/DroppedNeedle/releases/tag/v3.4.0)

#### v3.4.0 (2026-12-05)

A packed release. Library Management is rebuilt around Organize, Rules and Activity tabs with live previews and a 5-album Sample Check, album descriptions and top lists now work without Last.fm or an API key, share links and playlist folders arrive alongside private smart playlists, Your year gets the Needle Drop tap-through story, and albums with multiple album artists show under every credited artist.

The database upgrades on first start after an automatic pre-upgrade backup (Settings > Backups). If you ever need to go back to 3.3.0, restore that backup: this release includes schema migrations `0190` through `0202` and updates the Library Management preset catalog from version 2 to 3 (your existing rule sets stay intact).

##### Breaking Changes

- **Last.fm is now scrobbling-only.** Following Last.fm's December 1 API changes that moved metadata and chart reads behind Last.fm Pro, DroppedNeedle now uses Last.fm only for account linking, scrobbling and Now Playing. Existing linked scrobbling accounts keep working without changes. The Music Source settings tab, Last.fm metadata cards, source switchers and Last.fm genre options are removed, and album About cards, artist Top Albums, artist Top Songs and Genre Radio now work without any API key.
- **AcoustID user API key required before 2027-01-01.** Starting January 1, 2027, AcoustID will reject lookups that carry only an application key. Settings > Library now has a separate AcoustID user key field beside the application key; if you use audio fingerprinting, add your user key before the new year. ([#937](https://github.com/DroppedNeedle/DroppedNeedle/pull/937), #854) (@m18Roboshi)

##### New Features

###### Library Management and library browsing
- **Rebuilt Library Management workspace.** Library Management now splits cleanly into Organize, Rules and Activity tabs with four built-in rule sets, a live 9-aspect receipt showing what your rules change, per-folder rule sets, left-alone folders and a 5-album Sample Check sheet before turning on automatic organizing.
- **Path rules, local-tag editing and granular import controls.** Add ordered conditional path rules with Unicode transliteration, opt-in structural tag healing, album grouping locks on the edition sheet, and independent import switches for writing tags, embedding covers, writing external covers and moving sidecars. Unmatched albums can now be edited in the Tag Editor and organized from local tags without creating fake MusicBrainz IDs, and Tag Editor saves apply directly with full undo.
- **Album-grouped previews and live Activity.** Previews group by album with selective apply, inline single-album replanning, Pause and Stop controls, and an Activity feed that folds quiet scans by day.
- **Multi-album-artist ownership.** Albums credited to more than one album artist now appear under every credited artist across the library, playlists, Subsonic and Jellyfin, rather than only the primary artist.
- **Filter albums by missing edition tracks.** Library > Albums adds a Missing Tracks filter (saved in the URL and cleared with other filters) that lists confirmed editions missing audio tracks using cached data with no outside provider calls. Video discs show dimmed and do not count as missing audio. ([#955](https://github.com/DroppedNeedle/DroppedNeedle/pull/955), #780) (@phillip9933)
- **Sortable artist table.** The Artists browser adds a table view beside the artwork grid with sortable columns (including each listener's play count and latest play), column toggles and compact two-line rows on phones. ([#957](https://github.com/DroppedNeedle/DroppedNeedle/pull/957)) (@phillip9933)
- **Unified Favourites page and Latest Releases.** Favourites moves to `/library/favorites` with Albums, Artists and Tracks tabs (opening on the first non-empty tab). Albums adds Release Date sorting, and Home adds a toggleable Latest Releases shelf.
- **Popular track flame badges.** Album tracklists can mark widely played tracks (filled flame) and album standouts (outlined flame) from cached ListenBrainz recording counts, set to Off, Standouts or All flames in Appearance settings. ([#910](https://github.com/DroppedNeedle/DroppedNeedle/pull/910), #792) (@phillip9933)

###### Playlists, share links and Year in Review
- **Public share links.** Admins and trusted users with download permission can create expiring share links for songs, albums and playlists from the web app (managed under Profile > Connect Apps) or from Subsonic apps (`createShare`, `getShares`, `updateShare`, `deleteShare`). Anyone with the link can play the shared tracks on a public page that also links each song to search on Spotify, Apple Music, YouTube Music and Deezer. Off by default until an admin turns share links on. ([#904](https://github.com/DroppedNeedle/DroppedNeedle/pull/904), [#928](https://github.com/DroppedNeedle/DroppedNeedle/pull/928), [#930](https://github.com/DroppedNeedle/DroppedNeedle/pull/930), #803) (@m18Roboshi)
- **Playlist folders.** Group any playlist you can open into nested personal folders on the Playlists page without affecting other users or the playlists themselves, backed by tables aligned with OpenSubsonic's draft `playlistFolders` extension. ([#944](https://github.com/DroppedNeedle/DroppedNeedle/pull/944), #943) (@m18Roboshi)
- **Private smart playlists.** Create, edit and play up to 100 private rating-based smart playlists per account on the Playlists page, paged live against your library with Play and Shuffle buttons. ([#845](https://github.com/DroppedNeedle/DroppedNeedle/pull/845), [#847](https://github.com/DroppedNeedle/DroppedNeedle/pull/847), #838, #839) (@phillip9933)

… [read the rest](https://github.com/DroppedNeedle/DroppedNeedle/releases/tag/v3.4.0)

### Upstream [3.3.0](https://github.com/DroppedNeedle/DroppedNeedle/releases/tag/v3.3.0)

#### v3.3.0 (2026-12-01)

A follow-up release focused on library copies, one-click album organization, reliable download cleanup, and security hardening.

The database upgrades on first start after an automatic pre-upgrade backup (Settings > Backups). If you ever need to go back to 3.2.0, restore that backup.

##### New Features

###### Library copies and organization
- **Organize a single album from its page.** Admins can preview and apply tags, artwork, sidecars and path moves for one album right from the album menu or edition sheet without opening bulk Library Management or typing `CONFIRM`.
- **Switch between album copies and merge them directly.** Matched albums with more than one copy now have an in-place copy switcher (`?copy=<id>`) with readable copy labels across copy cards, the edition sheet and merge dialogs. Admins can merge copies straight from the album page or Duplicates, and the edition sheet and Check albums report when copies join or why they stayed apart.
- **Forget empty albums.** 0-track copies stay out of "Copies in your library" and keep their own page with a link to the live copy. Admins can forget an empty album to remove its catalog and missing-track rows without touching disk or play history, and empty duplicate copies are pruned automatically after a day missing.
- **Clickable dossier headers.** Album titles and artist names in Library Management review dossiers now open their album and artist pages in a new tab.

###### Discover, web UI and accounts
- **Opt-in ListenBrainz history import.** Linking a ListenBrainz account no longer requests a data export by itself, so scrobbling-only users do not get unexpected export emails. A one-click import callout now appears on Discover and Discover > Your taste, alongside an opt-in checkbox and import button under Profile > Scrobbling & Discovery. Existing imported histories keep syncing every six hours.
- **Sound analysis prompt for admins.** While sound analysis is off, admins who keep "By ear" switched on now see a note on Discover with an estimate for the first pass and a link to Settings > Library.
- **Remembered desktop sidebar state.** Expanding or collapsing the desktop sidebar is now saved per account across reloads without leaking between accounts on the same browser.
- **Drag Listening Room albums onto the deck.** Album tiles in Recently Added, Rediscover and open decade shelves now drag onto the turntable to play or onto Up Next to queue.
- **Editable minimum password length.** Admins can set the minimum local password length (4 to 64 characters) under Security settings, and the default drops from 12 to 8. Existing shorter passwords still work on sign-in if the minimum is raised.

##### Fixes

###### Downloads and acquisition
- **Soulseek file cleanup on settle.** Soulseek downloads now remove their downloaded files and empty parent folders when a task settles, fails over, is stopped or expires after 90 days. Cleanup checks file sizes, refuses symlinks and never touches unrelated files or non-empty folders.
- **Usenet job folder cleanup.** Completed SABnzbd and NZBGet job folders (including non-audio leftovers and nested folders) are now removed safely before client history is cleared. If the downloads mount is offline or read-only, history stays intact and cleanup retries later. The 6-hour orphan sweep also handles category subfolders safely.
- **Indexer pacing and grab caps.** Rate-limited NZB grabs now wait out their `Retry-After` backoff instead of retrying right away, and Newznab indexers at their grab cap are skipped so another indexer can take the download.
- **Deezer track-length tolerance.** Deezer matches now allow up to 30 seconds of length difference when an ISRC matches at the same track position, preventing valid albums and song requests from being turned away over MusicBrainz timing differences.

###### Library matching, scans and UI
- **Partial copies stay on one edition and join immediately.** A 2-second mean track-length grace band (3 seconds max per track) stops small CD timing differences from splitting partial copies across regional pressings, and identification prefers a complementary live copy's edition locally without extra MusicBrainz calls. Matching copies now join right away when an edition is chosen, confirmed, remapped or auto-accepted.
- **Cross-album organize collisions.** Library Management previews now catch destination path collisions across albums up front, dropping duplicate covers or lyrics with a warning and blocking conflicting audio or sidecar moves. External cover writes also skip folders shared by other indexed albums, and manual album merges no longer stop future copies from auto-joining.
- **Removed copies stop pinning editions.** An album copy with no indexed files (such as one in the recycle bin) no longer pins new download requests to its old edition or absorbs edition fetches.
- **Large-library scan and retention stability.** Slow scan end passes now read off the write lane and write in shrinking chunks so large libraries do not time out whole. Expired metadata snapshot pruning also moved out of identification writes into chunked daily retention with a new covering index.
- **Your year layout and chart.** Your year now uses wider screens cleanly (up to 1792px), fixes a Firefox screen-reader table overlap on the month chart, evens out top album cover sizes, and adds a chart baseline, upcoming-month stubs and the busiest month's count.
- **Cleaner logs and Recent problems.** Damaged-frame audio decoder warnings no longer fill Recent problems after restarts, and Discover taste builds now log play counts, imported listens, seeds and groups like pool builds do.

##### Performance
- **Faster Docker rebuilds and pulls.** Reordered runtime image layers so backend updates reuse FFmpeg, licence files and the web UI across rebuilds and pulls.

##### Security

… [read the rest](https://github.com/DroppedNeedle/DroppedNeedle/releases/tag/v3.3.0)

### Upstream [3.2.0](https://github.com/DroppedNeedle/DroppedNeedle/releases/tag/v3.2.0)

#### v3.2.0 (2026-11-29)

A big release. Discover is rebuilt around a weekly set of picks with real reasons, sound analysis brings endless radio by sound and smarter Daily Mixes, Deemix joins as a download source, the web player gets gapless playback, crossfade and loudness levelling, Spotify playlists stay in sync, and releases now ship native `.deb` and `.rpm` packages alongside Docker.

The database upgrades on first start after an automatic backup (Settings > Backups). Going back to 3.1.0 needs that pre-upgrade backup: this release bumps the Library Management preset catalog from version 1 to 2 (adding `*.ttml` sidecars), adds new download plan fields for Deezer, and switches backups to `.db.gz` (an older build's backup cleanup only reads `*.db`, so it would prune undo-pool copies referenced only by `.db.gz` backups). Already-organized albums stay organized after the preset update; unorganized albums get one fresh automatic pass, and any ready preview from before the upgrade goes stale.

##### New Features

###### Discover and sound analysis
- **A weekly Discover set.** Discover now opens on up to eight picks each week (delivered on your chosen day, Friday by default), each backed by the artists you actually listen to. Keep, Later and No answer a pick, a listening post plays three sample clips per album (opener, top track and a deep cut) with "Play the week", and Past weeks keeps every previous set with what you kept and played.
- **Shape your recommendations.** A new Your taste page (`/discover/taste`) shows your taste groups with More, Less and That was a phase controls. You can name up to 30 artists you love to seed a first set, set how adventurous picks get (Home ground, Next door or Far out), save albums to a Later pile (`/discover/later`), find albums by band members and side projects, and clear your Discover history under Profile. Typed feedback (Know it already, Not this artist, Not now) is honoured everywhere recommendations appear.
- **New releases and library shelves.** New from your artists lists 90 days of releases from artists you play, own or follow using one install-wide ListenBrainz feed. Gaps in artists you collect and From your shelves replace the old generic Discover sections, and Home now shows your next unanswered pick alongside Milestone Anniversaries.
- **ListenBrainz history import.** Upload a ListenBrainz export ZIP under Profile, or link your ListenBrainz account to import your history and keep it synced every six hours. Imported listens inform Discover without inflating your play counts or scrobbles.
- **Sound analysis, radio by sound and Daily Mixes.** An opt-in background analyser (off by default, under Settings > Library) analyses tracks locally using a bundled `MSD_musicnn` model. Turn it on for endless radio by sound (with a reason on each track and steering controls), the By ear sound bench on Discover, Daily Mixes built from your taste groups and sound similarity, and sound-based similar songs, Instant Mix and OpenSubsonic `sonicSimilarity` in apps once 90% of your library is analysed. You can also opt in to app-only playlists for your weekly set, shelves and Daily Mixes.

###### Player and lyrics
- **Gapless playback, crossfade and smart fades.** The web player now uses two audio decks to join tracks without gaps. An optional 2 to 12 second crossfade (with a toggle for crossfading inside albums) lives on the player drawer's new Sound tab, and Smart fades starts the next track where the current one fades out.
- **Automatic volume levelling.** Background loudness measurement reads library files without modifying them so the web player evens out volume across tracks and albums (on by default).
- **Lock-screen controls and iPhone background audio.** The web player fills Media Session metadata and lock-screen controls (play, pause, next, previous, seek) and keeps audio playing when an iPhone screen locks.
- **Audio quality details.** The playing pill now shows bitrate, sample rate and channels ([#818](https://github.com/DroppedNeedle/DroppedNeedle/pull/818)), and lossy album format badges show average bitrate such as `MP3 320` or `OPUS 128` ([#808](https://github.com/DroppedNeedle/DroppedNeedle/pull/808)). (@Meliadolin)
- **Word-synced lyrics and `.ttml` sidecars.** DroppedNeedle now reads word-level timings from enhanced LRC, `.ttml` sidecar files and LRCLIB, serves them over Subsonic (`songLyrics` v2), and keeps `.ttml` files with their tracks during Library Management moves.

###### Playlists, search and Year in review
- **Spotify Liked Songs and playlist sync.** Import Spotify Liked Songs (reconnect Spotify under Profile for the read permission) and turn on Keep in sync for any Spotify playlist or Liked Songs. Sync checks playlist snapshots, adds new songs without removing or reordering yours, prefers an artist's own album over compilations, and uses per-playlist approval grants for non-admin requests.
- **Keep and request missing playlist songs.** Playlist file imports now keep songs the library lacks so you can request them later (with an option for library-only imports) ([#832](https://github.com/DroppedNeedle/DroppedNeedle/pull/832), #790) (@Meliadolin). "Request missing" asks for a playlist's missing albums in one press with a single approval card and per-song status.
- **Lists on rotation and grouped Playlists page.** Each person gets up to five auto-refreshed lists from their library (Added recently, On repeat, plus three that rotate every Monday; can be turned off under Profile). The Playlists page now groups app-made, personal, shared and private lists cleanly.

… [read the rest](https://github.com/DroppedNeedle/DroppedNeedle/releases/tag/v3.2.0)

### Upstream [3.1.0](https://github.com/DroppedNeedle/DroppedNeedle/releases/tag/v3.1.0)

#### v3.1.0 (2026-11-19)

The first update since 3.0.0. Playlists can be shared with chosen people and moved in and out as files, search finds songs you don't own yet and forgives typos, and NZBGet joins SABnzbd. It also fixes a long list of problems with editions, copies and downloads.

The database is upgraded on first start, after a backup the server takes by itself (Settings > Backups). To go back to 3.0.0, restore that backup.

##### New Features
- **Share a playlist with chosen people.** The Share dialog now offers Only me, Specific people or Everyone. People you share with can play the playlist on the web and in their Subsonic and Jellyfin apps, and you can let some of them add, remove and reorder its songs. The name, cover and who it's shared with stay yours. ([#766](https://github.com/DroppedNeedle/DroppedNeedle/pull/766), [#768](https://github.com/DroppedNeedle/DroppedNeedle/pull/768)) (@m18Roboshi)
- **Only names people chose are listed.** The Share dialog lists people by the display name they saved under Profile, never a login name. After upgrading, most people won't be listed until they open Profile and save their name once (saving it unchanged is fine). Accounts made by Jellyfin, Plex or OIDC sign-in show up after that save too.
- **Export and import playlist files.** A playlist downloads as extended M3U or CSV, with an optional path prefix for a player that keeps music in its own folder. An M3U, M3U8 or CSV file of up to 2 MB imports as a new private playlist and tells you which entries it couldn't match. CSV files from Spotify exporters are read too. ([#747](https://github.com/DroppedNeedle/DroppedNeedle/pull/747)) (@Meliadolin)
- **Playlist entries find your library by themselves.** A song in a playlist links to your library's copy as soon as its album lands, so it plays everywhere, music apps and shared playlists included, without anyone opening the playlist first. Imported songs link the same way. ([#760](https://github.com/DroppedNeedle/DroppedNeedle/pull/760), [#789](https://github.com/DroppedNeedle/DroppedNeedle/pull/789)) (@m18Roboshi) (#759, #788)
- **Search shows songs you don't have.** Songs from MusicBrainz appear beside your own, with a Request button. Songs you own play straight from the results. ([#699](https://github.com/DroppedNeedle/DroppedNeedle/pull/699)) (@m18Roboshi) (#148)
- **Search forgives dashes, typos and run-together words.** "spiderverse" and "beatels" find what you meant, a dash matches any dash, and soundtracks and other secondary types show up when you search for them. ([#701](https://github.com/DroppedNeedle/DroppedNeedle/pull/701)) (@m18Roboshi) (#190)
- **Search ranks what people listen to.** If you use ListenBrainz, albums and songs are ordered by how often they're played, so the album everyone means comes before its covers and tributes. Search never waits on ListenBrainz for this. ([#710](https://github.com/DroppedNeedle/DroppedNeedle/pull/710)) (@m18Roboshi)
- **NZBGet as a Usenet client.** NZBGet joins SABnzbd, with its own settings card and health check. When both are on, new jobs go to SABnzbd, and jobs already sent are followed to the end on the client that took them. ([#740](https://github.com/DroppedNeedle/DroppedNeedle/pull/740)) (@adman234)
- **Turn off password sign-in.** Set `ALLOW_PASSWORD_LOGIN=false` when everyone signs in through Plex, Jellyfin or OIDC. Password login, resets and changes then stop, and first-admin setup still works. ([#739](https://github.com/DroppedNeedle/DroppedNeedle/pull/739)) (@adman234)
- **Duplicate albums in one place.** A new page for curators lists every album you hold more than once, and marks copies that share an edition, name different editions or are missing tracks. ([#737](https://github.com/DroppedNeedle/DroppedNeedle/pull/737)) (@Meliadolin)
- **Uploads that can't be matched still go in.** An upload or import-folder album that identification can't place goes in as a local-only album under its tags' names, as long as its files agree on one album and the library doesn't already have it. The app looks again by itself after 1, 3, 7 and 14 days, then every 30.
- **Downloads accept another edition of the same album.** When nobody picked an edition, the one the album page shows is tried first, and files tagged as another edition of the same album are accepted instead of refused. An edition you picked is still held to exactly.
- **The blocklist says why.** A blocklisted download source now shows which check it failed, in the Quarantine panel and on the download.

##### Fixes
- A requested song is taken from any edition of its album, instead of being refused and its source blocklisted.
- A Wanted retry keeps the edition picked on the request. Requests made on 3.0.0 or a beta stored the edition the album page showed even when nobody picked it, so their retries hold to that edition. ([#757](https://github.com/DroppedNeedle/DroppedNeedle/pull/757)) (@phillip9933)
- Soulseek picks fit the edition better. A title a peer punctuates differently is searched again, a folder whose files are named for other songs ranks below a real match, copies are described by their audio files only, and a pinned edition fetches only its own tracks plus the cover. ([#751](https://github.com/DroppedNeedle/DroppedNeedle/pull/751), [#752](https://github.com/DroppedNeedle/DroppedNeedle/pull/752), [#753](https://github.com/DroppedNeedle/DroppedNeedle/pull/753), [#755](https://github.com/DroppedNeedle/DroppedNeedle/pull/755)) (@phillip9933)
- A whole-album download prefers the folder holding the right edition over one padded with bonus files.
- An album no longer sits in "Awaiting review" for good when every Soulseek folder found holds none of its tracks. ([#736](https://github.com/DroppedNeedle/DroppedNeedle/pull/736)) (@alceasan)
- Failed downloads close as "Already in your library" once the album arrives another way. ([#721](https://github.com/DroppedNeedle/DroppedNeedle/pull/721)) (@alceasan)

… [read the rest](https://github.com/DroppedNeedle/DroppedNeedle/releases/tag/v3.1.0)

### Upstream [3.0.0](https://github.com/DroppedNeedle/DroppedNeedle/releases/tag/v3.0.0)

#### v3.0.0 (2026-11-14)

v3 is DroppedNeedle as you know it, rebuilt from scratch and polished. Requests, downloads through slskd and SABnzbd, your library, discovery, and the Subsonic and Jellyfin APIs for your apps all work the way you expect, only steadier, faster and easier to live with. One Rust server replaces v2's Python backend, with a new database and a new web interface, still in one container.

**It's far more reliable.**
- Every change to your files is written down on disk before it happens. If the server crashes or restarts halfway through, it finishes the change or undoes it on the next start, and nothing is left half done.
- Downloads, imports and background jobs are kept in the database and carry on after a restart instead of being forgotten or run twice.
- Settings you change in the web UI take effect when you save them. No restart needed.
- A busy moment makes work wait and try again. It doesn't fail your download or mark it bad.
- Removing an album never deletes it. The files go to the recycle bin, and Put back brings them home.

**It's more mature and easier to run.**
- It sorts things out by itself and only asks you when a wrong guess could cost you music. A request made before any download source is set up waits and starts once one is.
- Everything waiting on you, from a download it wasn't sure of to a file the import folder couldn't place, is in one Held list.
- Library Management changes, artist joins and automatic edition picks can each be undone.
- Settings that did nothing are gone, so every one left changes something.

**It's lighter and quicker.**
- The image is less than half the size: 117 MB against v2's 265 MB.
- It uses a fraction of the memory. In our measurements v2 idled at about 270 MB and passed 1 GB after working through a 100,000-track library. v3 runs our test server, with a full copy of a real library, in under 100 MB.
- Pages, search and your music apps answer from one compiled process, so they respond quicker and the server stays light on CPU.

Your v2 data comes with you. Start v3 on your v2 folders and it opens an upgrade page that checks everything first, upgrades your data where it sits and keeps v2's files, so you can go back. Your music files are not touched.

Read [What changed in v3](https://github.com/DroppedNeedle/DroppedNeedle/blob/main/docs/v3-changes.md) and [Upgrading from v2](https://github.com/DroppedNeedle/DroppedNeedle/blob/main/docs/upgrading-from-v2.md) before you upgrade.

> **Unraid users with data under `/mnt/user/appdata`: do this first.** Every `/mnt/user` path is a FUSE mount unless the share is set to exclusive access, and v3 refuses to keep its database on FUSE. Before v3 first starts, set the `appdata` share to exclusive access, or stop the container, move the cache folder's contents to a pool path such as `/mnt/cache/appdata/droppedneedle/cache` and point `/app/cache` at it. The upgrade checks this before it moves anything. The same goes for a cache folder on NFS or SMB anywhere else.

##### Moving from v2

- **`:latest` is v3 now.** A v2 install on `:latest`, or one an auto-updater such as Watchtower keeps current, gets v3 on its next pull and waits at the upgrade page until an admin finishes it. To stay on v2 for now, pin `droppedneedle/droppedneedle:v2.15.0`.
- **Change three callback addresses.** The single sign-on (OIDC) and Spotify redirect addresses move from `/api/v1` to `/api/v3`, and a MusicBrainz edit still open in the release editor can't return to v3. The upgrade lists the ones your install uses and waits until you've changed them. Make sure at least one admin can also sign in with a password.
- **Remove `CONFIG_FILE_PATH`** from your compose file if you set it. v3 won't start with it.
- **Check your reverse proxy.** v3 only accepts changes from the address it believes it's served at. List the proxy in `TRUSTED_PROXY_IPS`, send `X-Forwarded-Proto`, and pass the browser's `Host` with its port. If saving in the web UI answers `403 Origin not allowed`, this is why.
- **Dashboards.** v3 refuses to be shown in a frame by default. If you open DroppedNeedle inside Homarr, Organizr or similar, add the dashboard's address under Settings > Security > Content-security policy.
- **Plugins need porting.** v2 plugins don't load. Their settings come across switched off; port each one to plugin API version 2 ([PLUGINS.md](https://github.com/DroppedNeedle/DroppedNeedle/blob/main/PLUGINS.md)) and install it again.
- **Scripts on `/api/v1` stop working.** The v2 API is gone; `/api/v3` has different shapes.
- **Free Music is gone.** Music it downloaded stays in your library. If it was your only source, set up slskd, Usenet or a plugin source.
- **Going back.** While the `v2-backup` folders are there, "Go back to v2" on the upgrade page, or `droppedneedle-tool upgrade --undo` later, puts v2's files back. Then run `droppedneedle/droppedneedle:v2.15.0`, not `:latest`.

##### What comes across

- Accounts and roles, with their passwords (no resets), app passwords for your Subsonic and Jellyfin apps, and linked logins.
- Settings, including saved API keys and secrets.
- Each person's linked Last.fm, ListenBrainz, Spotify, Navidrome, Jellyfin and Plex accounts. Scrobbling and playlist import keep working without linking again.
- Follows, auto-download approvals and the new-release feed.
- Playlists, favorites and play history.
- Requests, finished downloads, wanted watches and blocked sources. A request that was downloading searches again by itself.
- Your library as v2 knew it. Albums and songs keep their ids, and an artist's v2 link still opens it.

##### What stays behind

- Sign-in sessions: everyone signs in again.
- Unfinished downloads. Their requests come across and search again.
- Undo for single Library Management changes made in v2, and v2's job and preview history. Restoring a file's original still works.
- Album art you picked by hand in v2. v3 reads art from your files again.

… [read the rest](https://github.com/DroppedNeedle/DroppedNeedle/releases/tag/v3.0.0)

### Upstream [2.15.0](https://github.com/DroppedNeedle/DroppedNeedle/releases/tag/v2.15.0)

#### v2.15.0 (2026-09-20)

##### New Features
- When DroppedNeedle can't fetch an NZB itself - an indexer only SABnzbd can reach - it now hands SABnzbd the URL instead of failing the download. Definitive indexer errors still fail fast. ([#457](https://github.com/DroppedNeedle/DroppedNeedle/pull/457)) (@daranto)

##### Fixes
- Finamp can stream again: PlaybackInfo responses now carry every source field its parser requires, instead of crashing playback on a missing key. (#438)
- A transient stall mid-scan no longer fails the whole run. The scope is re-walked within the shared restart budget, and only a still-wedged walk fails. (#444)
- "Retry all failed" now retries only the newest failure per album or track instead of re-dispatching every historical failure.
- Library Management previews no longer show a stale banner while still planning, and when inputs do change the preview names the changed files (up to five) plus a count.
- Long planning runs no longer fail with a stale-input error just because unrelated catalog maintenance touched other albums: previews are now sealed against their own selected inputs. ([#475](https://github.com/DroppedNeedle/DroppedNeedle/pull/475)) (@alceasan)
- Files sitting in `.recycle` no longer resurface as separate albums: the default recycle bin directory is now excluded from scans. ([#471](https://github.com/DroppedNeedle/DroppedNeedle/pull/471)) (@andysom25)
- Holding a verified edition-conversion candidate for review no longer crashes; it is held as intended. ([#469](https://github.com/DroppedNeedle/DroppedNeedle/pull/469)) (@andysom25)
- Feishin works with transcoding disabled again: a max bitrate of 0 is treated as unset, per OpenSubsonic. ([#468](https://github.com/DroppedNeedle/DroppedNeedle/pull/468)) (@andysom25)
- AudioDB toggle labels in settings no longer overlap their descriptions. ([#472](https://github.com/DroppedNeedle/DroppedNeedle/pull/472)) (@andysom25)
- Newznab releases whose password status is unknown (negative values from aggregators) are no longer rejected as protected; only a positive flag blocks them. ([#456](https://github.com/DroppedNeedle/DroppedNeedle/pull/456)) (@daranto)
- The cache stats view loads again: the cache service is now built with its response store instead of raising a TypeError. ([#443](https://github.com/DroppedNeedle/DroppedNeedle/pull/443)) (@Barrykilby)

##### Performance
- MusicBrainz lookups now pre-resolve merged-entity redirects from a persisted local map instead of re-issuing the same requests, and upstream rate limits now surface as proper 429 responses with Retry-After.
- Artist discography warming polls stop after about 60 seconds per mount instead of polling forever when the backend is stuck.
- Database reads reuse one SQLite connection per thread instead of re-parsing the schema on every operation. ([#470](https://github.com/DroppedNeedle/DroppedNeedle/pull/470)) (@funkypenguin)

##### Docs & Chores
- Routine dependency bumps across the frontend and backend, including FastAPI 0.118.3 to 0.141.1 (route-allowlist tests now read the flattened OpenAPI surface) and eslint 9 to 10.

### Upstream [2.14.1](https://github.com/DroppedNeedle/DroppedNeedle/releases/tag/v2.14.1)

#### v2.14.1 (2026-09-14)

##### Fixes
- The Library Management automation tab now flags roots whose dry-run activation has gone stale, and offers a fresh dry run to bring them back. Roots where a dry run can't help are marked paused instead of stale.
- Upgrading no longer pauses the organizer when the only thing that changed is a project default you never touched. Activations that reviewed the old defaults now carry forward instead of demanding a fresh dry run.
- Retrying a held download now shows live progress - stage and file counts - as the organizer works through it, and starting a second retry while one is already running is refused instead of doubling up.
- Live updates (following, now playing, sync status, library activity) now share one stream per browser tab instead of four separate connections, and each user gets their own request budget so one busy user can't crowd out the others.

### Upstream [2.14.0](https://github.com/DroppedNeedle/DroppedNeedle/releases/tag/v2.14.0)

#### v2.14.0 (2026-09-13)

##### New Features
- When every embedded release tag in an album's files names the same pressing, album pages now show it as the best-fit edition, with a note saying where the pick came from.
- Uncertain editions moved into their own confirm lane in review. Confirming one only picks which pressing is shown, and your files never change there.
- Albums where only some tracks carry embedded release tags now identify against the agreed release instead of stalling, as long as the untagged rest doesn't contradict it.

##### Fixes
- Settled album identities stay settled: a re-scan that comes back with weaker evidence no longer files them back into review.
- Collaboration albums with full track proof now pass the artist check instead of landing in review.
- Undoing an automatic edition now clears cached views, so the restored identity shows up everywhere instead of lingering stale.
- Edition pins and stored identities now match case-insensitively.
- A download that finds its destination already occupied by a file the catalog can't attribute is now held for review instead of being reported a success. (#418)
- Organizing an album now carries back covers, booklets, and disc artwork along with it by default, so leftover artwork stops stranding the old folder behind. (#401)
- An edition conversion left stranded by a discarded preview can now be applied, cancelled, or re-previewed instead of sitting stuck. (#425)
- Subsonic clients now see the transcoding extension advertised, matching what the server already supports. (#431)
- Matched albums grew a per-track Remove file action, so one track's file can go without touching the rest. ([#417](https://github.com/DroppedNeedle/DroppedNeedle/pull/417)) (@andysom25)
- Stopping a watch while scouting is still running no longer lets the download start afterwards. ([#420](https://github.com/DroppedNeedle/DroppedNeedle/pull/420)) (@SomeVlad)
- Album tracklists now always resolve against the authoritative release, so a partial album can't read as complete and stall Wanted early, and stale aliases that hid the real owner are repaired. ([#419](https://github.com/DroppedNeedle/DroppedNeedle/pull/419)) (@SomeVlad)
- Library Management no longer lets catalog rows whose files are gone reserve destinations and block a surviving edition. ([#416](https://github.com/DroppedNeedle/DroppedNeedle/pull/416)) (@alceasan)
- Merged MusicBrainz entities now resolve through BrainzMash redirects instead of failing permanently. ([#426](https://github.com/DroppedNeedle/DroppedNeedle/pull/426)) (@780Farva)
- Edition conversion previews now pin the live file revisions, so kept previews stop reading as changed and refusing to apply. ([#427](https://github.com/DroppedNeedle/DroppedNeedle/pull/427)) (@780Farva)
- Applying an edition conversion to a source album with no track identities no longer crashes. ([#428](https://github.com/DroppedNeedle/DroppedNeedle/pull/428)) (@780Farva)

##### Performance
- Home and Discover cache warming triggered by demand now yields to interactive traffic instead of competing with it. ([#429](https://github.com/DroppedNeedle/DroppedNeedle/pull/429)) (@andysom25)

##### Docs & Chores
- Routine dependency bumps across the frontend and backend, plus icon and test-helper migrations for the new lucide-svelte.

### Upstream [2.13.0](https://github.com/DroppedNeedle/DroppedNeedle/releases/tag/v2.13.0)

#### v2.13.0 (2026-09-09)

##### New Features
- Plugin API v1 has landed. You can now extend DroppedNeedle with your own download clients, indexers, metadata providers, event hooks, routes, scheduled jobs, streaming sources, and settings UI, with example plugins and a creation guide in the repo.
- Usenet search can now run through Prowlarr as well as Newznab, with a setting that selects which backend to use.
- Album pages grew download buttons: grab the whole album as a ZIP or pull individual tracks, with file sizes shown up front, toast progress, and an admin setting that controls who may download.
- Acquisition scoring now checks grabs against the pinned tracklist and folds wrong-product holds into a single verdict, so a mismatched release is held once with a clear reason instead of scattering holds.
- The Lidarr import moved out of Following into Settings as an admin-only sync card.
- Stuck file-recovery bundles can now be marked as handled after verification, so acknowledged leftovers stop clogging the needs-attention list. (#398)
- Library scanning and organizing run through a reworked pipeline that recovers from stale or interrupted runs and carries on when optional enrichment is unavailable.
- Subsonic clients now see tagged release types on albums.

##### Fixes
- A brief slskd outage (restart, share rescan) no longer fails every polling task. Polling pauses through the outage and resumes after. (#399)
- Soulseek failover no longer verifies a previous peer's same-named files, which used to cascade size mismatches, quarantine innocent peers, and throw away complete deliveries. (#397)
- /health is served without a worker thread, and autoplay is no longer blamed for server stalls. (#396)
- Stored AcoustID recording IDs no longer veto an otherwise complete track map during exact-edition identification. (#392)
- Failed identifications now show up in the review queue instead of going stale silently. (#391)
- Stuck import cleanups no longer block startup. The server boots and escalates them to needs-attention. (#387)
- Per-album maintenance cards are grouped into one summed task instead of lingering as endless "Waiting to start" entries. (#345)
- Soulseek album preflight no longer auto-accepts severely incomplete candidates, and failover skips enqueues with zero files. (#388)
- The app now serves over IPv6 as well as IPv4, falling back to IPv4 where IPv6 cannot bind. ([#393](https://github.com/DroppedNeedle/DroppedNeedle/pull/393)) (@PaarthShah)
- SQLite work runs on a dedicated thread pool instead of the shared executor, which clears up the random multi-second slow-request warnings under background load. ([#404](https://github.com/DroppedNeedle/DroppedNeedle/pull/404)) (@andysom25)
- Long management filenames keep their audio extensions when truncated instead of failing format checks. ([#394](https://github.com/DroppedNeedle/DroppedNeedle/pull/394)) (@alceasan)
- Releases with 130+ performer credits now project instead of failing, with the performer value cap raised to 256. ([#402](https://github.com/DroppedNeedle/DroppedNeedle/pull/402)) (@alceasan)
- Jellyfin honors sort orders and the contributor filter again, the Latest route works, and album runtimes are correct.
- Usenet now reports NZB fetch failures plainly and blocklists releases that return error pages.
- A Newznab transport error with an empty message now shows the error name instead of a blank.
- Logins no longer trip over the startup migration on every boot.
- The slskd settings show where DroppedNeedle looks for files and warn when the subfolder box holds a full path, and the source-cleanup warning is rewritten in plain words.
- The Next button on Discover tiles no longer jumps around as recommendations change. It sits on its own fixed row now. ([#405](https://github.com/DroppedNeedle/DroppedNeedle/pull/405)) (@andysom25)

##### Performance
- Provider traffic is down: fenced caches, on-demand scheduling, and local scaling mean Home and Discover hit MusicBrainz and friends far less.

##### Security
- Last.fm account linking and precache cancel are now permission-gated, a dropped cancel signal is fixed, and background sweeps are hardened.

### Upstream [2.12.0](https://github.com/DroppedNeedle/DroppedNeedle/releases/tag/v2.12.0)

#### v2.12.0 (2026-09-05)

##### New Features
- DroppedNeedle can now export playlists as .m3u8 files into a folder Navidrome scans, so playlists show up in Navidrome. It is off by default. Turn it on under the Navidrome settings, pick the export folder and whether private playlists are included, and exports refresh on a schedule or with Sync Now. Exported files carry an ownership marker, so a playlist file you made by hand is never overwritten or deleted even if a name collides. ([#379](https://github.com/DroppedNeedle/DroppedNeedle/pull/379)) (@fluxopex)
- Starting the server without the migration launcher now logs a warning at boot saying catalog migrations did not run and telling you to restore the image CMD, instead of skipping them silently.

##### Fixes
- Edition pins now work per album instead of per release group, and when several albums share a group a picker dialog asks which one you mean. Deleted albums no longer leave ghosts behind that block pinning, and albums with no owned files stay on the group page instead of dropping off it. (#382)
- Library catalog repairs now queue one job per album while one is already running, so slow metadata responses no longer flood the task list with dozens of maintenance jobs. (#386)
- Spotify album requests that resolve through an ISRC now prefer the requested artist's release instead of landing on a Various Artists compilation that happens to contain the track, which used to fail the tag check after download. (#385)
- Organization previews no longer crash on albums without an exact release MBID. The Cover Art Archive lookup is skipped when there is no MBID to query. (#384)
- Spotify-imported playlist tracks with no playable source now heal themselves once you acquire the missing album, picking the best available source instead of sitting unplayable. (#381)
- Organization previews now say in plain words why each file is blocked or waiting, and show when optional enrichment was deferred and for which source.
- If you close the browser mid-review, reopening the preview re-issues your apply token instead of orphaning the planned work.
- First-run migration skips files the catalog already owns instead of re-staging them, and a failed upgrade now records a safe summary of what went wrong plus the full error in the logs.
- Spotify imports now read a playlist's track count from its items, falling back to the tracks summary when items are absent.
- The player retries a failed track once and tries an alternate source before giving up and skipping ahead.
- Playlist sources backed by a media server you never configured now fail fast with a clear error naming the missing setup, instead of failing obscurely halfway through.
- Jellyfin playlist imports no longer store an unresolvable album GUID as a track's album link, so album links in imported playlists point at real albums.
- The Last.fm and ListenBrainz settings links now point at the profile scrobbling settings, where the options they describe actually live.
- Small screens get an overflow menu holding the destinations that do not fit the bar, so every page stays reachable on a phone.
- The Library item in the nav bar only lights up on Library pages now, instead of staying active elsewhere.

… and 34 older upstream releases. [View all on GitHub](https://github.com/DroppedNeedle/DroppedNeedle/releases)
