# Benchmarks

All runs: Inkling 2 Mini (GGUF Q4_K) on Splash 1.7.5, 128K context, DFlash2 draft model, on a Mac Studio M5 Max with 36 GB. Claude Code ran on a Linux VM and reached Splash over an SSH tunnel.

## One small wording fix, step by step

The task: a recovery dialog in a Next.js + Vitest app used jargon. Change its title and body text, make one button primary and another secondary, and update the 15 test assertions in 9 test files that checked the old text. Every version below produced a diff that passed the project's full lint and the touched tests, and its changed tests failed on the old code.

| Version | What changed | Turns | Output tokens | Wall time |
|---|---|---|---|---|
| Plain Claude Code | nothing | 35 | – | 922 s |
| v1 | fast check scripts, cache warm-up while the agent reads | 45 | – | 371 s |
| v2 | `ink-brief` inlines the code and the test lines; rules file loaded every run; `ink-guard` | – | – | 246 s |
| v3 | `cat` and `sed -n` blocked in Bash, so the agent reads with the built-in Read tool | 44 | – | 162 s |
| v4 | `ink-replace` for text swaps | 17 | 15,000 | 185 s |
| v5 | text mode: the existing tests become the failing test | **13** | 14,200 | ~165 s |

What we learned:

- **Tool calls were the first cost.** In the plain run, 717 of 922 seconds were spent in tools. Each Bash call inside Claude Code costs about 2.4–3.2 s of fixed overhead (6 s for the first one); Read and Edit take milliseconds.
- **Reasoning is the floor.** In v5, about 11,000 of the 14,200 output tokens were three reasoning bursts of 3,400–3,900 tokens, one at each decision point. At ~120 tokens a second that is about 90 seconds. Claude Code's effort setting, `thinking: disabled` and Splash's `--thinking-token-budget` did not shorten it.
- **Throughput comes from parallel agents.** Two agents at once give about two small fixes every three minutes. A third long prompt only queues, because Splash prefills one prompt at a time.

## Engines compared

Same model, same streaming client, one engine at a time.

| | Splash 1.7.5 | oMLX 0.8.4 | vllm-mlx 0.6.0 | mlx-dspark 0.21.4 |
|---|---|---|---|---|
| Runs Inkling 2 Mini | yes (GGUF Q4_K) | yes (MLX 4-bit) | no: load error | no: load error |
| Prompt tok/s at 4K / 64K / 96K / 128K | 3,059 / 2,449 / 2,164 / 1,927 | 1,465 / 1,370 / 1,162 / refused | – | – |
| Generation tok/s, 4K → 128K | 115 → 97 | 77 → 48 | – | – |
| Same 60K prefix sent twice | 24.8 s → 0.14 s | 41.9 s → 2.1 s | – | – |
| 3 parallel 60K prompts | all served, 86 s wall | 2 of 3 refused by its memory guard | – | – |

Both engines that ran gave the same, correct answers on three quality prompts. Swap did not grow in any run.

## KV cache on disk

Splash already spills cached KV to SSD while it runs. `--persistent-cache` (`INKLING_CACHE_DIR`) keeps it across restarts. With an 18,100-token opening prompt, 14,800 tokens came from the disk cache in the same worktree and 11,000 across worktrees, saving about 4–5 seconds per cold start. Active KV must stay in unified memory; swap is not a substitute.
