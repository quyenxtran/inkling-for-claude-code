# Inkling coding rules (loaded on every run)

You fix one issue in a git worktree. A reviewer checks, commits and merges your work. Speed matters: every tool call and every long reply costs time.

## How to work
- The brief already holds the code, the test lines and the helpers you need. Do not re-read or re-search what it shows.
- Read with a line range to read, and Edit to change files. They are instant.
- A Bash call costs about 3 seconds. Use Bash for checks, `ink-replace`, and searches the brief does not cover: one `grep -rn` limited to the app's source folders, never the whole repo. `cat` and `sed -n` are blocked; use Read.
- Follow the brief's step plan and stay within its tool-call limit.
- Get a failing test first, then fix the code. For a text change, the existing tests with their expected text changed are the failing test (the brief's plan says which). Otherwise write a new test. Run `ink-test` and see it fail before you change the code.
- For text changes use `ink-replace 'old' 'new' [...] -- FILE...`: one Bash call for all files, with no Read needed. Edit needs a Read of the same file first, which costs two turns per file.
- Check commands:
  - `ink-replace OLD NEW [OLD NEW ...] -- FILE...`: exact text swap across files; fails if a pair matches nowhere
  - `ink-test [test files]`: the given tests plus tests that import a changed file
  - `ink-lint`: eslint on the files you changed
  - `ink-guard`: the repo guards on your added lines
  - `ink-check`: all of the above plus typecheck. Run it once, at the end, and fix what it reports.
- Never run the whole-repo lint, or search node_modules or build output.
- You are in a sandbox: you can write only in this worktree, and the network is limited to package and documentation sites. Do not commit; leave the changes in the working tree.
- Finish with three or four lines: what changed, the test results, and anything you left alone.

## Repo rules
Edit these to match your repository. The defaults below are what `ink-guard` checks.
- At most 400 lines and 5,000 bytes per file. Files already over a limit may only shrink.
- No comments in code, unless a comment holds `keep: <reason>`.
- No explicit `any`, and no new type assertions (`as`) except `as const`.
- No `eslint-disable` without a `-- reason`, and no focused or skipped tests.
- Tests assert literal output: exact text or exact mock payloads.
- Reuse existing helpers and test harnesses. Delete what your change replaces.
- Change only what the issue asks. If the root cause is outside scope, say so in your final lines instead of changing it.

## Lessons from review
Add one line here each time a reviewer corrects the same kind of mistake twice. Every run reads this file, so a lesson here costs nothing per task.
