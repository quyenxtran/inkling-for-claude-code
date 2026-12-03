#!/usr/bin/env bash
# Installs Splash 1.7.5, the Inkling 2 Mini GGUF (16.5 GB) and its DFlash2 draft model (1 GB) on an Apple-silicon Mac,
# then links inkling-server into ~/.local/bin. Every download is checked against a pinned SHA-256.
# Reuse files you already have: INKLING_MODEL=/path/to/Inkling-2-Mini-AD-Q4_K.gguf INKLING_DRAFT=/path/to/draft-dir
# Install somewhere else: INKLING_HOME=/path (default ~/.local/share/inkling).
set -euo pipefail

[[ $(uname -s) == Darwin && $(uname -m) == arm64 ]] || { echo "install-server: needs an Apple-silicon Mac" >&2; exit 1; }

HERE=$(cd "$(dirname "$0")" && pwd)
INKLING_HOME=${INKLING_HOME:-$HOME/.local/share/inkling}
BIN=${INKLING_BIN:-$HOME/.local/bin}
SPLASH_VERSION=1.7.5
SPLASH_TGZ=splash-$SPLASH_VERSION-arm64-macos26.tar.gz
SPLASH_URL=https://github.com/incoai/splash/releases/download/$SPLASH_VERSION/$SPLASH_TGZ
SPLASH_SHA=95afbb8c0cc2b4912a44e4c0c4a59d2174896238f1d063dbbf3383d196ded9f8
MODEL_URL=https://huggingface.co/AtomicChat/Inkling-2-Mini-GGUF/resolve/main/Inkling-2-Mini-AD-Q4_K.gguf
MODEL_SHA=2bfc233e10925297cc79dffce5d9be4f2a2b43e499ea6a1bf03b9242867dce9e
DRAFT_BASE=https://huggingface.co/incoai/Inkling-2-Mini-DFlash2/resolve/main
DRAFT_SHA=217980ab00d116693fa5946df7bbfd967caf5fac1f529afd541fbd470ddb54ee

fetch() {
  local url=$1 out=$2 sha=${3:-}
  if [[ -f $out && -n $sha ]] && echo "$sha  $out" | shasum -a 256 -c --status; then
    echo "  have $(basename "$out")"
    return
  fi
  echo "  downloading $(basename "$out")"
  curl -fL# --retry 3 -C - -o "$out.part" "$url"
  if [[ -n $sha ]]; then
    echo "$sha  $out.part" | shasum -a 256 -c --status || { echo "install-server: checksum mismatch for $url" >&2; exit 1; }
  fi
  mv "$out.part" "$out"
}

mkdir -p "$INKLING_HOME"/{splash,models,downloads,bookings,logs} "$BIN"

echo "Splash $SPLASH_VERSION"
if [[ ! -x $INKLING_HOME/splash/splash-$SPLASH_VERSION-arm64-macos26/python/bin/python3 ]]; then
  fetch "$SPLASH_URL" "$INKLING_HOME/downloads/$SPLASH_TGZ" "$SPLASH_SHA"
  tar -xzf "$INKLING_HOME/downloads/$SPLASH_TGZ" -C "$INKLING_HOME/splash"
fi
SP=$INKLING_HOME/splash/splash-$SPLASH_VERSION-arm64-macos26
printf '#!/bin/sh\nexport PYTHONDONTWRITEBYTECODE=1\nexec "%s/python/bin/python3" -u "%s/install/launcher.py" "$@"\n' "$SP" "$SP" > "$INKLING_HOME/splash/splash"
chmod +x "$INKLING_HOME/splash/splash"
"$INKLING_HOME/splash/splash" --version

echo "Inkling 2 Mini GGUF"
if [[ -n ${INKLING_MODEL:-} ]]; then
  [[ -f $INKLING_MODEL ]] || { echo "install-server: INKLING_MODEL $INKLING_MODEL not found" >&2; exit 1; }
  echo "  using $INKLING_MODEL"
else
  fetch "$MODEL_URL" "$INKLING_HOME/models/Inkling-2-Mini-AD-Q4_K.gguf" "$MODEL_SHA"
fi

echo "DFlash2 draft model"
if [[ -n ${INKLING_DRAFT:-} ]]; then
  [[ -f $INKLING_DRAFT/model.safetensors ]] || { echo "install-server: INKLING_DRAFT $INKLING_DRAFT has no model.safetensors" >&2; exit 1; }
  echo "  using $INKLING_DRAFT"
else
  D=$INKLING_HOME/models/Inkling-2-Mini-DFlash2
  mkdir -p "$D"
  fetch "$DRAFT_BASE/config.json" "$D/config.json"
  fetch "$DRAFT_BASE/model.safetensors" "$D/model.safetensors" "$DRAFT_SHA"
fi

{
  echo '#!/bin/sh'
  echo "export INKLING_HOME='$INKLING_HOME'"
  for v in INKLING_MODEL INKLING_DRAFT INKLING_PORT INKLING_CONTEXT INKLING_CACHE_DIR; do
    [[ -z ${!v:-} ]] || echo "export $v='${!v}'"
  done
  echo "exec /usr/bin/python3 '$HERE/inkling-server' \"\$@\""
} > "$BIN/inkling-server"
chmod +x "$BIN/inkling-server"
echo
echo "Installed $BIN/inkling-server (it remembers INKLING_HOME and any INKLING_* settings you gave)."
echo "Try: $BIN/inkling-server book test 120 && $BIN/inkling-server release test"
echo "On a Linux client, set INKLING_REMOTE_CMD=$BIN/inkling-server"
