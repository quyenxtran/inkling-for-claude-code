# inkling-harness

Run [Claude Code](https://docs.anthropic.com/en/docs/claude-code) on a local model, **Inkling 2 Mini**, served by [Splash](https://github.com/incoai/splash) on an Apple-silicon Mac. The agent works in a sandbox on a Linux machine, and a stronger reviewer (you, or a Claude session) checks every diff.

It is tuned for throughput on small fixes: wording, one-component UI changes, narrow bugs with a clear test. On a 36 GB M5 Max, a small wording fix in a Next.js app went from **15 minutes to about 2.7 minutes** (see [docs/benchmarks.md](docs/benchmarks.md)).

> Unofficial. Not affiliated with Anthropic, Thinking Machines, Inco or the model publishers. Splash and the model weights are downloaded from their own sources under their own licences (Apache-2.0 at the time of writing). Nothing third-party is redistributed here.

## What's in it

| Part | Where it runs | What it does |
|---|---|---|
| `server/install-server.sh` | Mac (Apple silicon) | Downloads Splash 1.7.5, the Inkling 2 Mini GGUF (Q4_K, 16.5 GB) and the DFlash2 draft model (1 GB), each checked against a pinned SHA-256 |
| `server/inkling-server` | Mac | Off by default. Jobs book the Mac; it starts Splash on the first booking and stops it when nothing is booked. Caps coding agents at 2 |
| `client/claude-inkling` | Linux | Wraps `claude`: books the Mac, opens an SSH tunnel, points Claude Code at Splash and runs every shell command in a bubblewrap sandbox |
| `sandbox/settings.json`, `sandbox/CLAUDE.md` | Linux | The sandbox and permission rules, plus the rules Inkling reads on every run |
| `tools/bin/ink-*` | Linux, inside the sandbox | Fast, quiet checks and edits sized for a small model |
| `skills/inkling-delegate` | Your main Claude Code | A skill for the reviewer: pick a task, write the brief, run it, review the diff |

The ink-* tools (`ink-brief`, `ink-replace`, `ink-test`, `ink-lint`, `ink-guard`, `ink-check`, `ink-find`) cut the number of tool calls and the length of their output, because each Bash call costs about 3 seconds in Claude Code and a small model reasons before every step. They assume Node/TypeScript with Vitest and ESLint. See [docs/tools.md](docs/tools.md).

## Requirements

- **Mac:** Apple silicon with at least 32 GB of memory (tested on an M5 Max with 36 GB, macOS 26), about 20 GB of free disk, Remote Login (SSH) on.
- **Linux client:** Claude Code (tested with 2.1.330), `bubblewrap`, `socat`, `ssh`, `curl`, `python3`, `git`, Node.js. Key-based SSH to the Mac.

Running everything on one Mac is not supported yet: the wrapper uses Linux tools (`setsid`, GNU `touch -d`) and Claude Code's Linux sandbox. Pull requests welcome.

## Install

On the Mac:

```bash
git clone https://github.com/quyenxtran/inkling-harness.git
inkling-harness/server/install-server.sh
~/.local/bin/inkling-server book test 120 && ~/.local/bin/inkling-server release test
```

Already have the weights? Pass `INKLING_MODEL=/path/to/Inkling-2-Mini-AD-Q4_K.gguf` and `INKLING_DRAFT=/path/to/Inkling-2-Mini-DFlash2` to skip those downloads.

On the Linux machine:

```bash
git clone https://github.com/quyenxtran/inkling-harness.git
inkling-harness/client/install-client.sh
export INKLING_SSH_HOST=my-mac
```

Then edit `~/.config/claude-inkling/CLAUDE.md` so its repo rules match your project.

## Use

```bash
git worktree add ../fix-title -b fix/title && cd ../fix-title
BRIEF_GREP='Old title' ink-brief . issue.txt "Change the title as the issue asks." src/components/header.tsx > brief.txt
claude-inkling -p "$(cat brief.txt)"
git diff
```

Review the diff, run your real gates and commit it yourself. For the full reviewer workflow, copy `skills/inkling-delegate` to `~/.claude/skills/`.

## Settings

Everything is an environment variable; see [docs/settings.md](docs/settings.md).

## Limits

- **Speed:** about 2.5–3 minutes is the floor for a small fix. Inkling reasons for about 3,500 tokens at each decision point, and neither Claude Code's effort setting nor Splash's thinking budget caps it. For more fixes per hour, run two agents at once.
- **Scope:** keep it to small, single-area fixes. Bugs that cross UI, API and database layers failed in testing even with more time.
- **Review:** the wording Inkling writes is usually right but plain; read every diff.

## Testing and history

- [docs/testing.md](docs/testing.md): unit tests (`python3 -m unittest discover -s tests`), the server check and the end-to-end check.
- [docs/improvements.md](docs/improvements.md): each change from 922 s to about 165 s, the log evidence behind it, and what did not help.

## Security

See [docs/security.md](docs/security.md) for what the sandbox enforces and what it does not.

## Licence

MIT, for the code in this repository. Splash, Inkling 2 Mini and the DFlash2 draft model have their own licences.
