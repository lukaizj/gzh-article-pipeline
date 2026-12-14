#!/usr/bin/env bash
# One-click installer for GZH Article Pipeline (macOS / Linux).
#
#   curl -fsSL https://raw.githubusercontent.com/lukaizj/gzh-article-pipeline/main/install.sh | bash
#
# Options:
#   --agent <all|codex|claude|antigravity>  Which agent(s) to install for (default: all)
#   --target <dir>                          Install the skills into this directory instead
#   --copy                                  Copy skill folders instead of symlinking them
#   --no-deps                               Skip installing Python dependencies
#   -h, --help                              Show this help
set -euo pipefail

REPO_URL="https://github.com/lukaizj/gzh-article-pipeline.git"
TARBALL_URL="https://github.com/lukaizj/gzh-article-pipeline/archive/refs/heads/main.tar.gz"
SKILLS="gzh-article-pipeline wechat-content-analysis aihot last30days"

AGENT="all"
TARGET_DIR=""
MODE="link"
INSTALL_DEPS=1

usage() {
  cat <<'EOF'
Usage: install.sh [--agent <all|codex|claude|antigravity>] [--target <dir>] [--copy] [--no-deps]

Installs the four bundled skills (gzh-article-pipeline, wechat-content-analysis,
aihot, last30days) for Codex, Claude Code and/or Antigravity, then installs the
Python dependencies from requirements.txt.

Examples:
  bash install.sh                      # install for all supported agents
  bash install.sh --agent codex        # install for Codex only
  bash install.sh --target ~/.agents/skills
  bash install.sh --copy --no-deps
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --agent)
      [ $# -ge 2 ] || { echo "error: --agent needs a value" >&2; exit 2; }
      AGENT="$2"; shift 2 ;;
    --target)
      [ $# -ge 2 ] || { echo "error: --target needs a value" >&2; exit 2; }
      TARGET_DIR="$2"; shift 2 ;;
    --copy) MODE="copy"; shift ;;
    --link) MODE="link"; shift ;;
    --no-deps) INSTALL_DEPS=0; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "error: unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
done

case "$AGENT" in
  all|codex|claude|antigravity) ;;
  *) echo "error: --agent must be all, codex, claude or antigravity" >&2; exit 2 ;;
esac

# Expand a leading ~/ in --target (quoted paths do not expand on their own).
case "$TARGET_DIR" in
  "~") TARGET_DIR="$HOME" ;;
  "~/"*) TARGET_DIR="$HOME/${TARGET_DIR#~/}" ;;
esac

# --- Locate or download the source tree -------------------------------------
SOURCE_DIR=""
SCRIPT_PATH="${BASH_SOURCE[0]:-}"
if [ -n "$SCRIPT_PATH" ] && [ -f "$SCRIPT_PATH" ]; then
  CANDIDATE="$(cd "$(dirname "$SCRIPT_PATH")" && pwd)"
  if [ -f "$CANDIDATE/gzh-article-pipeline/SKILL.md" ]; then
    SOURCE_DIR="$CANDIDATE"
  fi
fi

if [ -z "$SOURCE_DIR" ]; then
  CACHE_DIR="${GZH_PIPELINE_HOME:-${XDG_DATA_HOME:-$HOME/.local/share}/gzh-article-pipeline}"
  case "$CACHE_DIR" in
    "~/"*) CACHE_DIR="$HOME/${CACHE_DIR#~/}" ;;
  esac
  if [ -d "$CACHE_DIR/.git" ]; then
    echo "Updating existing checkout in $CACHE_DIR ..."
    git -C "$CACHE_DIR" pull --ff-only || echo "warning: could not update; using the existing checkout" >&2
  elif [ -e "$CACHE_DIR" ] && [ -n "$(ls -A "$CACHE_DIR" 2>/dev/null)" ]; then
    echo "error: $CACHE_DIR already exists and is not a git checkout." >&2
    echo "Move it aside, or set GZH_PIPELINE_HOME to another directory, then retry." >&2
    exit 1
  elif command -v git >/dev/null 2>&1; then
    echo "Downloading GZH Article Pipeline to $CACHE_DIR ..."
    mkdir -p "$(dirname "$CACHE_DIR")"
    git clone --depth 1 "$REPO_URL" "$CACHE_DIR"
  else
    echo "Downloading GZH Article Pipeline to $CACHE_DIR ..."
    TMP_DIR="$(mktemp -d)"
    trap 'rm -rf "$TMP_DIR"' EXIT
    curl -fsSL "$TARBALL_URL" -o "$TMP_DIR/source.tar.gz"
    tar -xzf "$TMP_DIR/source.tar.gz" -C "$TMP_DIR"
    mkdir -p "$(dirname "$CACHE_DIR")"
    mv "$TMP_DIR/gzh-article-pipeline-main" "$CACHE_DIR"
  fi
  SOURCE_DIR="$CACHE_DIR"
fi

for skill in $SKILLS; do
  if [ ! -f "$SOURCE_DIR/$skill/SKILL.md" ]; then
    echo "error: $SOURCE_DIR/$skill/SKILL.md not found; the download looks incomplete." >&2
    exit 1
  fi
done

# --- Work out install targets ------------------------------------------------
TARGETS=""
if [ -n "$TARGET_DIR" ]; then
  TARGETS="$TARGET_DIR"
else
  if [ "$AGENT" = "all" ] || [ "$AGENT" = "codex" ]; then
    TARGETS="$TARGETS ${CODEX_HOME:-$HOME/.codex}/skills"
  fi
  if [ "$AGENT" = "all" ] || [ "$AGENT" = "claude" ]; then
    TARGETS="$TARGETS ${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills"
  fi
  if [ "$AGENT" = "all" ] || [ "$AGENT" = "antigravity" ]; then
    TARGETS="$TARGETS $HOME/.gemini/config/skills"
  fi
fi

# Files a previous install may have created locally; keep them across --copy
# reinstalls so credentials and account data are never lost.
PRESERVE="config.json references/config.json account_empirical_profile.json references/account_empirical_profile.json"

install_skill() {
  target_root="$1"
  skill="$2"
  src="$SOURCE_DIR/$skill"
  dest="$target_root/$skill"
  mkdir -p "$target_root"

  if [ -L "$dest" ] && [ "$(readlink "$dest")" = "$src" ]; then
    echo "  = $dest (already linked)"
    return
  fi

  backup=""
  if [ -e "$dest" ] || [ -L "$dest" ]; then
    backup="$dest.bak.$(date +%Y%m%d%H%M%S)"
    [ -e "$backup" ] && backup="$backup.$$"
    mv "$dest" "$backup"
    echo "  ! backed up existing $skill to $backup"
  fi

  if [ "$MODE" = "link" ]; then
    ln -s "$src" "$dest"
    echo "  + $dest -> $src"
  else
    cp -R "$src" "$dest"
    echo "  + $dest (copied)"
    if [ -n "$backup" ] && [ -d "$backup" ]; then
      for rel in $PRESERVE; do
        if [ -f "$backup/$rel" ] && [ ! -f "$dest/$rel" ]; then
          mkdir -p "$(dirname "$dest/$rel")"
          cp "$backup/$rel" "$dest/$rel"
          echo "    restored $rel from the previous install"
        fi
      done
    fi
  fi
}

echo "Installing skills from $SOURCE_DIR ($MODE mode) ..."
for target in $TARGETS; do
  echo "$target"
  for skill in $SKILLS; do
    install_skill "$target" "$skill"
  done
done

# --- Python dependencies ------------------------------------------------------
if [ "$INSTALL_DEPS" -eq 1 ]; then
  if command -v python3 >/dev/null 2>&1; then
    if python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 9) else 1)'; then
      echo "Installing Python dependencies ..."
      if ! python3 -m pip install --user -r "$SOURCE_DIR/requirements.txt"; then
        echo "warning: pip could not install the dependencies automatically." >&2
        echo "Install them manually with:" >&2
        echo "  python3 -m pip install -r \"$SOURCE_DIR/requirements.txt\"" >&2
      fi
    else
      echo "warning: Python 3.9+ is required; skipping dependency install." >&2
    fi
  else
    echo "warning: python3 not found; skipping dependency install." >&2
    echo "Install Python 3.9+, then run: python3 -m pip install -r \"$SOURCE_DIR/requirements.txt\"" >&2
  fi
fi

cat <<'EOF'

Done. Restart your agent (Codex / Claude Code / Antigravity), then try:

  今天选个题
  用 gzh-article-pipeline 写这篇：<URL>

Offline QA and topic picking work right away. Pushing drafts to WeChat needs
your Official Account AppID / AppSecret / IP whitelist first — see the
"安装配置" section of the README.

To update later, run this installer again.
EOF
