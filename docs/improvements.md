# What we improved, and why

Each change came from reading the agent's run log: where the seconds went, which tool calls failed, and what the model wrote while reasoning. The task stayed the same throughout: one small wording fix (see [benchmarks.md](benchmarks.md)).

| Step | Problem in the log | Change | Result |
|---|---|---|---|
| 0 | 717 of 922 s spent in tools; whole-repo lint and test runs | baseline | 922 s, 35 turns |
| 1 | slow checks; cold Vitest and TypeScript caches | `ink-lint`, `ink-test`, `ink-check` on changed files only; warm-up job fills the caches while the agent reads | 371 s |
| 2 | many turns spent finding code and tests; guard failures found only at review | `ink-brief` inlines start files and the test lines that assert the old text; rules file read on every run; `ink-guard` checks uncommitted lines | 246 s |
| 3 | `cat`/`sed -n` in Bash cost ~3 s each, versus milliseconds for Read | block `cat` and `sed -n` in Bash | 162 s |
| 4 | each Edit needs a Read of the same file first: two turns per file | `ink-replace` swaps text in many files in one call | 17 turns |
| 5 | the agent wrote a new test file that duplicated existing ones | text mode: the existing tests, with their expected text changed, are the failing test | 13 turns |
| 6 | `ink-guard` flagged `// @vitest-environment` as a comment | allow tool directives, matching the repo's real guard | no false alarms |
| 7 | Claude Code 2.1.330 has no Grep tool, and Bash `grep` was blocked | allow `grep` in Bash, limited to source folders by the rules | search works again |
| 8 | `ink-guard` crashed on unreadable sandbox dotfiles listed as untracked | skip non-code and unreadable files | `ink-check` clean in the sandbox |

## What did not help

- **Capping reasoning.** Claude Code's effort setting, `thinking: disabled` and Splash's `--thinking-token-budget` left Inkling's ~3,500-token reasoning bursts unchanged.
- **Other engines.** oMLX was slower and refused long parallel prompts; vllm-mlx and mlx-dspark could not load the model.
- **Swap for KV cache.** Active KV must stay in unified memory. A persistent on-disk cache only saves 4–5 s per cold start.
- **Harder tasks.** Bugs that crossed UI, API and database layers failed even with more time. Keep Inkling on small, single-area fixes.

## Lessons file

When the reviewer corrects the same mistake twice, it becomes one line under "Lessons from review" in the sandbox `CLAUDE.md`. Two we added: say "This change may already be saved" when a save may have landed, and keep one primary button per dialog.
