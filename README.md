# inkling-for-claude-code

Run [Claude Code](https://docs.anthropic.com/en/docs/claude-code) on a local model, **Inkling 2 Mini**, served by [Splash](https://github.com/incoai/splash) on an Apple-silicon Mac. The agent works in a sandbox on a Linux machine, and a stronger reviewer (you, or a Claude session) checks every diff.

It is tuned for throughput on small fixes: wording, one-component UI changes, narrow bugs with a clear test. A small wording fix went from **15 minutes to about 2.7 minutes**; see [Benchmarks](#benchmarks).

> Unofficial. Not affiliated with Anthropic, Thinking Machines, Inco or the model publishers. Splash and the model weights are downloaded from their own sources under their own licences (Apache-2.0 at the time of writing). Nothing third-party is redistributed here.

## What's in it

| Part | Where it runs | What it does |
|---|---|---|
| `server/install-server.sh` | Mac (Apple silicon) | Downloads Splash 1.7.5, the Inkling 2 Mini GGUF (16.5 GB) and DFlash2 draft (1 GB), checked by SHA-256 |
| `server/inkling-server` | Mac | Starts Splash on the first booking, stops it when none are left; at most 2 agents |
| `client/claude-inkling` | Linux | Wraps `claude`: books the Mac, tunnels to Splash, sandboxes every shell command |
| `sandbox/settings.json`, `sandbox/CLAUDE.md` | Linux | Sandbox rules, and the rules Inkling reads every run |
| `tools/bin/ink-*` | Linux, inside the sandbox | Fast, quiet checks and edits sized for a small model |
| `skills/inkling-delegate` | Your main Claude Code | Reviewer skill: pick a task, brief, run, review |

The ink-* tools cut tool calls and output length, because each Bash call costs about 3 s in Claude Code and a small model reasons before every step. They assume Node/TypeScript with Vitest and ESLint ([docs/tools.md](docs/tools.md)).

## Requirements

- **Mac:** Apple silicon with at least 32 GB of memory (tested on an M5 Max with 36 GB, macOS 26), about 20 GB of free disk, Remote Login (SSH) on.
- **Linux client:** Claude Code (tested with 2.1.330), `bubblewrap`, `socat`, `ssh`, `curl`, `python3`, `git`, Node.js. Key-based SSH to the Mac.

Running everything on one Mac is not supported yet: the wrapper uses Linux tools (`setsid`, GNU `touch -d`) and Claude Code's Linux sandbox. Pull requests welcome.

## Install

On the Mac:

```bash
git clone https://github.com/quyenxtran/inkling-for-claude-code.git
inkling-for-claude-code/server/install-server.sh
~/.local/bin/inkling-server book test 120 && ~/.local/bin/inkling-server release test
```

Already have the weights? Pass `INKLING_MODEL=/path/to/Inkling-2-Mini-AD-Q4_K.gguf` and `INKLING_DRAFT=/path/to/Inkling-2-Mini-DFlash2` to skip those downloads.

On the Linux machine:

```bash
git clone https://github.com/quyenxtran/inkling-for-claude-code.git
inkling-for-claude-code/client/install-client.sh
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

## Benchmarks

Mac Studio M5 Max (36 GB), Splash 1.7.5, 128K context. One wording fix in a Next.js + Vitest app: 2 files of code, 15 assertions in 9 test files. Every run passed full lint and the touched tests.

| Version | Turns | Time |
|---|---|---|
| Plain Claude Code | 35 | 922 s |
| + fast checks, cache warm-up | 45 | 371 s |
| + `ink-brief`, rules file, `ink-guard` | – | 246 s |
| + Read instead of `cat` in Bash | 44 | 162 s |
| + `ink-replace` | 17 | 185 s |
| + existing tests as the failing test | **13** | ~165 s |

| Engine | Prompt tok/s, 4K / 128K | Generation tok/s | 3 × 60K prompts at once |
|---|---|---|---|
| Splash 1.7.5 | 3,059 / 1,927 | 115 → 97 | all served |
| oMLX 0.8.4 | 1,465 / refused | 77 → 48 | 2 of 3 refused |

**Limits.** About 2.5–3 minutes is the floor: Inkling reasons ~3,500 tokens at each decision point, and no setting caps it. Run two agents for more fixes per hour. Keep to small, single-area fixes; cross-layer bugs failed in testing. Read every diff.

## Docs

- [benchmarks](docs/benchmarks.md) and [improvements](docs/improvements.md): what each change fixed, and what did not help
- [testing](docs/testing.md): `python3 -m unittest discover -s tests`, server and end-to-end checks
- [settings](docs/settings.md), [tools](docs/tools.md), [security](docs/security.md): what the sandbox enforces and what it does not

## Licence

MIT, for the code in this repository. Splash, Inkling 2 Mini and the DFlash2 draft model have their own licences.
