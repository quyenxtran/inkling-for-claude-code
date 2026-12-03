# How it is tested

## Unit tests

```bash
python3 -m unittest discover -s tests
```

No dependencies beyond Python 3.9+ and git. They cover:
- bookings: expiry, the agent cap, renewing your own booking (`tests/test_server.py`)
- the Splash command line with and without the persistent cache
- `ink-replace`: swaps and the "matched nowhere" failure (`tests/test_tools.py`)
- `ink-guard`: added-line checks, unreadable untracked files, size limits and `INK_GUARD_SKIP`
- `ink-brief`: text mode lists the asserting tests, the plan and the template test

## Server check (on the Mac)

Installed into a temp prefix on a spare port, reusing local weights:

```bash
INKLING_HOME=/tmp/ih/home INKLING_BIN=/tmp/ih/bin INKLING_PORT=8097 \
  INKLING_MODEL=... INKLING_DRAFT=... server/install-server.sh
B=/tmp/ih/bin/inkling-server
$B book-agent agent-x 120   # started Splash (about 6 s)
$B book-agent agent-y 120   # shared Splash
$B book-agent agent-z 120   # exit 4: cap reached
$B release agent-x; $B release agent-y   # Splash stopped
```

Also checked: the Splash download matched its pinned SHA-256, and a chat request returned an answer.

## End-to-end check (Linux client)

A fixture repo with one function, one Vitest test, ESLint and TypeScript, and an issue asking for a wording change:

```bash
BRIEF_GREP='Old text' ink-brief . issue.txt "Change the message as the issue asks." src/save.ts > brief.txt
claude-inkling -p "$(cat brief.txt)" --output-format stream-json --verbose > run.jsonl
```

Pass means: the run ends in success, the test fails after the test change and passes after the code change, `ink-check` prints `lint=0 guard=0 tests=0 typecheck=0`, only the two files changed, and the Mac shows no bookings and no Splash afterwards. Last result: 4 turns, 11 s.

## Reviewing real runs

For each real fix we also ran the project's full lint and typecheck, ran the touched tests, and stashed the code change to confirm the changed tests fail on the old code. Do the same before you commit anything Inkling writes.
