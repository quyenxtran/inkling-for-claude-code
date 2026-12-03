#!/usr/bin/env bash
# Sets up the Linux machine where Claude Code runs: links claude-inkling into ~/.local/bin and writes the sandbox
# config (settings.json, CLAUDE.md) into INKLING_CONFIG_DIR (default ~/.config/claude-inkling).
# Existing config files are kept; pass --force to replace them (the old ones are saved as *.bak).
set -euo pipefail

HARNESS=$(cd "$(dirname "$0")/.." && pwd)
CONFIG=${INKLING_CONFIG_DIR:-$HOME/.config/claude-inkling}
BIN=${INKLING_BIN:-$HOME/.local/bin}
FORCE=${1:-}

[[ $(uname -s) == Linux ]] || echo "install-client: warning: only tested on Linux; Claude Code's sandbox works differently elsewhere" >&2
missing=()
for c in claude bwrap socat ssh curl python3 git; do command -v "$c" >/dev/null || missing+=("$c"); done
if [[ ${#missing[@]} -gt 0 ]]; then
  echo "install-client: missing ${missing[*]}. On Debian/Ubuntu: sudo apt install bubblewrap socat; Claude Code: https://docs.anthropic.com/en/docs/claude-code" >&2
  exit 1
fi

mkdir -p "$CONFIG" "$BIN"
put() {
  local src=$1 dest=$2
  if [[ -f $dest && $FORCE != --force ]]; then
    echo "  kept $dest"
    return
  fi
  [[ -f $dest ]] && cp "$dest" "$dest.bak"
  sed -e "s#@CONFIG_DIR@#$CONFIG#g" -e "s#@HARNESS@#$HARNESS#g" "$src" > "$dest"
  echo "  wrote $dest"
}
put "$HARNESS/sandbox/settings.json" "$CONFIG/settings.json"
put "$HARNESS/sandbox/CLAUDE.md" "$CONFIG/CLAUDE.md"
ln -sf "$HARNESS/client/claude-inkling" "$BIN/claude-inkling"
ln -sf "$HARNESS/tools/bin/ink-brief" "$BIN/ink-brief"
echo "  linked $BIN/claude-inkling and $BIN/ink-brief"
cat <<EOF

Next:
  1. Make sure 'ssh <mac-alias> true' works without a password prompt, and set
       export INKLING_SSH_HOST=<mac-alias>
  2. If your app is in a subfolder (for example web/), set INK_APP_DIR=web. Set INK_TYPECHECK if 'npx tsc --noEmit'
     is not your typecheck.
  3. Edit $CONFIG/CLAUDE.md so its repo rules match your repository.
  4. In a fresh worktree: claude-inkling -p "\$(ink-brief . issue.txt 'Fix the issue' src/file.ts)"
EOF
