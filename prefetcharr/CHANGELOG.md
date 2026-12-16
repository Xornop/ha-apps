# Changelog

## 1.7.1

### Upstream [1.7.1](https://github.com/p-hueber/prefetcharr/blob/main/CHANGELOG.md)

#### Changed

- Plex: the notifications WebSocket verifies TLS certificates against the
  system trust store, like all other connections.

#### Security

- Update dependencies to reject distrusted emSign intermediates
  (RUSTSEC-2026-0382, RUSTSEC-2026-0383) and fix unsound `tokio::AsyncFd`
  constructors (RUSTSEC-2026-0386).

### Upstream [1.7.0](https://github.com/p-hueber/prefetcharr/blob/main/CHANGELOG.md)

#### Added

- `apply_tag` option to tag series when episodes are prefetched.
- `prefetch_num` accepts a percentage of the current season (e.g. `"50%"`).

#### Fixed

- Tautulli: playing movies or other non-episode media no longer logs a
  deserialization warning on every poll.

### Upstream [1.6.2](https://github.com/p-hueber/prefetcharr/blob/main/CHANGELOG.md)

#### Changed

- Improve support for unprivileged users in Docker.

### Upstream [1.6.1](https://github.com/p-hueber/prefetcharr/blob/main/CHANGELOG.md)

#### Fixed

- `append_to_queue` no longer appends episodes that are already in the library.
  Re-enqueueing existing files conflicted with clients (e.g. Emby) that resolve
  "next up" locally and could cause out-of-order or duplicate playback.

### Upstream [1.6.0](https://github.com/p-hueber/prefetcharr/blob/main/CHANGELOG.md)

#### Added

- New experimental config option `append_to_queue` (default off). When enabled,
  prefetcharr appends the upcoming episodes to the player's active play queue on
  the media server. Not fully supported by all clients. Not possible with
  Tautulli.

#### Fixed

- `log_level` settings below `Info` (`Debug`, `Trace`) are now honored. The
  `tracing` formatter's built-in `Info` cap was overriding the configured
  level.

### Upstream [1.5.0](https://github.com/p-hueber/prefetcharr/blob/main/CHANGELOG.md)

#### Changed

- Restore the `monitored` state of individual episodes when monitoring the last
  season to catch new announcements.
- When `request_seasons` is enabled, only search for the requested episodes
  individually if their season is still airing instead of searching the full
  season.

#### Fixed

- Specials don't trigger monitoring of future episodes.
- Try all season searches before reporting an error instead of stopping at the
  first failure.
