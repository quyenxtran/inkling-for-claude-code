# The ink-* tools

Each Bash call costs about 3 seconds inside Claude Code, and a small model reasons for a while before each step. The tools cut both: fewer calls, shorter output.

- `ink-brief WORKTREE ISSUE.txt "TASK" FILE...`: writes the first prompt with the start files inlined, the test lines that assert the current text (`BRIEF_GREP`), the test helpers they import, and a short step plan.
- `ink-replace OLD NEW [OLD NEW ...] -- FILE...`: exact text swaps across files in one call, with no Read-before-Edit round trip. Fails loudly when a pair matches nowhere.
- `ink-test [tests]`: Vitest on the given tests, the changed tests and every test that imports a changed file. Prints totals or failures only.
- `ink-lint`: ESLint (cached) on the changed files only.
- `ink-guard`: fast checks on uncommitted added lines: comments, `as` assertions, `any`, `eslint-disable` without a reason, focused tests, machine paths, file-size growth.
- `ink-check`: lint, guard, tests and typecheck, once at the end.
- `ink-find PATTERN [path]`: a bounded search of source files (60 lines at most).

They assume a Node/TypeScript project with Vitest and ESLint. Set `INK_APP_DIR` when the app is in a subfolder and `INK_TYPECHECK` when `npx tsc --noEmit` is not your typecheck. `ink-guard` limits come from `INK_MAX_LINES`, `INK_MAX_BYTES` and `INK_GUARD_SKIP`.
