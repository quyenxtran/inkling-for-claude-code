# What the sandbox enforces

`claude-inkling` relies on Claude Code's own sandbox (bubblewrap and socat on Linux) and permission rules. Tested with Claude Code 2.1.330 on Ubuntu (arm64). Check these again after a Claude Code upgrade.

## Enforced by the sandbox (every Bash command)

- **Writes:** only inside the worktree the wrapper starts in (added at launch), plus `~/.npm`. The wrapper refuses to start in `$HOME` or `/`.
- **Reads denied:** `~/.ssh`, `~/.gnupg`, `~/.aws`, `~/.config/gh`, `~/.config/gcloud`, `~/.claude`, `~/.claude.json`, `~/.git-credentials`, `~/.netrc`, `~/.npmrc`, `~/.docker`, `~/.kube`, and the Inkling config dir itself.
- **Network:** a strict allowlist of package registries and documentation sites (`sandbox.network.allowedDomains`). GitHub's API, Slack, Stripe, Twilio and Vercel are denied by name as well.
- **Environment:** `GH_TOKEN`, `GITHUB_TOKEN`, `CLAUDE_CODE_OAUTH_TOKEN`, `ANTHROPIC_API_KEY` and `SSH_AUTH_SOCK` are removed from commands.
- **No escape hatch:** `allowUnsandboxedCommands` is false and `failIfUnavailable` is true, so a command that cannot be sandboxed fails instead of running outside.

## Enforced by permission rules (Claude Code's tools)

- Denied commands: `git push`, `git commit`, `git remote`, `git config`, `gh`, `ssh`, `scp`, `rsync`, `sudo`, `npm publish`.
- Denied reads: the secret folders above and any `.env` or `.env.*` file. Edit and add rules for your own secret files.
- Denied edits: your shell profiles and this harness.
- `cat` and `sed -n` in Bash are denied for speed, not safety: the built-in Read tool costs milliseconds, a Bash call about 3 seconds.

## Not enforced

- The agent can read anything else your user can read that is not on the deny lists. Run it as a user without access to production secrets, or add paths to `sandbox.filesystem.denyRead`.
- It can download packages from the allowed registries, and so can a package's install script.
- The model server on the Mac has no authentication. It listens on 127.0.0.1 and is reached only through your SSH tunnel; keep it that way.
- Issue text goes into the prompt as written. Treat issues from outside your team as untrusted, and review every diff before it is committed.
