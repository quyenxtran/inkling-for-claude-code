# Settings

All settings are environment variables. The server ones are remembered by the launcher that `install-server.sh` writes, when you pass them at install time.

| Variable | Default | Where |
|---|---|---|
| `INKLING_HOME` | `~/.local/share/inkling` | Mac: Splash, models, bookings, logs |
| `INKLING_PORT` | `8093` | Mac: Splash port |
| `INKLING_CONTEXT` | `128K` | Mac: context per request |
| `INKLING_SLOTS` | `5` | Mac: concurrent requests |
| `INKLING_AGENT_MAX` | `2` | Mac: coding agents at once |
| `INKLING_MIN_FREE` | `50` | Mac: % free memory needed to start Splash |
| `INKLING_CACHE_DIR` | unset | Mac: keep the KV cache on disk across restarts (saves about 4–5 s per cold start) |
| `INKLING_SSH_HOST` | required | Linux: SSH alias of the Mac |
| `INKLING_REMOTE_CMD` | `~/.local/bin/inkling-server` | Linux: path to inkling-server on the Mac |
| `INKLING_REMOTE_PORT` | `8093` | Linux: Splash port on the Mac |
| `INKLING_CONFIG_DIR` | `~/.config/claude-inkling` | Linux: Claude config used for Inkling runs |
| `INKLING_WARM_TESTS` | unset | Linux: tests to pre-run while the agent reads, to warm caches |

The ink-* tools also read `INK_APP_DIR` (default `.`), `INK_TYPECHECK` (default `npx tsc --noEmit`), `INK_MAX_LINES` (400), `INK_MAX_BYTES` (5000) and `INK_GUARD_SKIP` (a comma list of: comment, assertion, any, eslint-disable, focused, path, size). `ink-brief` reads `BRIEF_GREP`, `BRIEF_MODE` (text or code) and `BRIEF_CALLS` (8).
