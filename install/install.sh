#!/usr/bin/env bash
# video-studio-skill installer for macOS and Linux.
# Usage (from a cloned copy):   bash install/install.sh [claude|codex|agents|gemini|all]
# It copies nothing from the internet except `git clone`/`git pull` of this repository,
# installs NO system packages, and finishes with a health check that lists anything missing.
set -euo pipefail
REPO_URL="https://github.com/Mateus-Nogueira-GT/video-studio-skill.git"
NAME="video-studio-skill"
TARGET="${1:-auto}"
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

dest_for() {
  case "$1" in
    claude) echo "$HOME/.claude/skills/$NAME" ;;
    codex|agents) echo "$HOME/.agents/skills/$NAME" ;;   # Codex, Cursor, Copilot, OpenCode, Goose, Amp, Gemini…
    gemini) echo "$HOME/.gemini/skills/$NAME" ;;
  esac
}

targets=()
if [ "$TARGET" = "auto" ]; then
  [ -d "$HOME/.claude" ] && targets+=(claude)
  { [ -d "$HOME/.codex" ] || [ -d "$HOME/.agents" ] || [ -d "$HOME/.cursor" ] || [ -d "$HOME/.config/opencode" ]; } && targets+=(agents)
  [ -d "$HOME/.gemini" ] && targets+=(gemini)
  [ ${#targets[@]} -eq 0 ] && targets+=(claude agents)
elif [ "$TARGET" = "all" ]; then
  targets=(claude agents gemini)
else
  targets=("$TARGET")
fi

for t in "${targets[@]}"; do
  d="$(dest_for "$t")"
  mkdir -p "$(dirname "$d")"
  if [ "$d" = "$SRC_DIR" ]; then
    echo "• $t: already installed here ($d)"
  elif [ -d "$d/.git" ]; then
    echo "• $t: updating $d"; git -C "$d" pull --ff-only
  elif [ -e "$d" ]; then
    echo "• $t: $d already exists and is not a git clone — leaving it untouched"
  else
    if [ -d "$SRC_DIR/.git" ]; then git clone --quiet "$SRC_DIR" "$d" && git -C "$d" remote set-url origin "$REPO_URL"
    else git clone --quiet "$REPO_URL" "$d"; fi
    echo "• $t: installed to $d"
  fi
done

PY="$(command -v python3 || command -v python || true)"
if [ -z "$PY" ]; then
  echo; echo "Python 3 was not found. Install it (macOS: https://www.python.org/downloads/ or 'brew install python'; Linux: 'sudo apt install python3') and run:"
  echo "  python3 \"$(dest_for "${targets[0]}")/scripts/vstudio.py\" doctor"; exit 0
fi
echo; "$PY" "$(dest_for "${targets[0]}")/scripts/vstudio.py" doctor || true
echo; echo "Done. Restart your agent (or run /reload-skills in Claude Code) and ask, for example:"
echo '  "Adicione legendas dinâmicas no vídeo ~/Desktop/meu-video.mp4"'
