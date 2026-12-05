#!/usr/bin/env bash
set -euo pipefail

# Idempotent deployment script for ~/dev/dotfiles.
#
# Usage:
#   ./bootstrap.sh [options]
#
# Options:
#   --dry-run        Preview all actions without modifying anything
#   --ai-only        Deploy only AI rules & skills (skip home dirs, XDG configs, zsh/git/vim)
#   --offline        Skip network operations (use dereferenced skills from an offline bundle)
#   --update         Pass --update to ai/sync-skills.sh (git pull upstream skill repos)
#   --with-graphify  Install/upgrade graphifyy CLI into ~/dev/tools/graphify-venv
#   -h, --help       Show this help message

DOTFILES_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_HOME="${HOME:?HOME must be set}"
BACKUP_SUFFIX="bak-$(date +%Y%m%d-%H%M%S)"

DRY_RUN=0
AI_ONLY=0
OFFLINE=0
UPDATE_SKILLS=0
WITH_GRAPHIFY=0

usage() {
  sed -n '4,16p' "$0" | sed 's/^# \{0,1\}//'
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run)       DRY_RUN=1 ;;
    --ai-only)       AI_ONLY=1 ;;
    --offline)       OFFLINE=1 ;;
    --update)        UPDATE_SKILLS=1 ;;
    --with-graphify) WITH_GRAPHIFY=1 ;;
    -h|--help)       usage; exit 0 ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
  shift
done

run_cmd() {
  if [[ "$DRY_RUN" -eq 1 ]]; then
    printf '[dry-run]'
    printf ' %q' "$@"
    printf '\n'
  else
    "$@"
  fi
}

ensure_dir() {
  local dir="$1"
  if [[ ! -d "$dir" ]]; then
    run_cmd mkdir -p "$dir"
  fi
}

# Create symlink dst -> src safely.
# - Already points to src (same link target or resolved path): no-op
# - Existing file/dir/other symlink: backup to <dst>.bak-YYYYMMDD-HHMMSS first
link_path() {
  local src="$1"
  local dst="$2"

  if [[ ! -e "$src" && ! -L "$src" ]]; then
    echo "[WARN] Source missing, skipping: $src" >&2
    return 0
  fi

  ensure_dir "$(dirname "$dst")"

  if [[ -L "$dst" ]]; then
    local current_target
    current_target="$(readlink "$dst")"
    if [[ "$current_target" == "$src" ]]; then
      echo "[ok]     $dst -> $src"
      return 0
    fi
  fi

  if [[ -e "$dst" || -L "$dst" ]]; then
    local backup="${dst}.${BACKUP_SUFFIX}"
    echo "[backup] $dst -> $backup"
    run_cmd mv "$dst" "$backup"
  fi

  echo "[link]   $dst -> $src"
  run_cmd ln -s "$src" "$dst"
}

ensure_zshenv_loader() {
  local zshenv="$TARGET_HOME/.zshenv"
  local marker="# dotfiles: XDG env loader"
  local env_file="$TARGET_HOME/.config/zsh/env.zsh"

  if [[ -f "$zshenv" ]] && grep -q "config/zsh/env.zsh" "$zshenv"; then
    echo "[ok]     $zshenv already loads ~/.config/zsh/env.zsh"
    return 0
  fi

  echo "[append] $zshenv <- source ~/.config/zsh/env.zsh"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[dry-run] append XDG env loader block to $zshenv"
    return 0
  fi

  {
    printf '\n%s\n' "$marker"
    printf '[ -f "%s" ] && source "%s"\n' '$HOME/.config/zsh/env.zsh' '$HOME/.config/zsh/env.zsh'
  } >> "$zshenv"
}

echo "=== Dotfiles Bootstrap ==="
echo "Source : $DOTFILES_DIR"
echo "Home   : $TARGET_HOME"
echo "Modes  : dry-run=$DRY_RUN ai-only=$AI_ONLY offline=$OFFLINE with-graphify=$WITH_GRAPHIFY"
echo

# 1. Home & XDG layout + shell/git/vim configs
if [[ "$AI_ONLY" -eq 0 ]]; then
  echo "--- [1/4] Workspace & XDG directories ---"
  for d in \
    "$TARGET_HOME/dev/work" \
    "$TARGET_HOME/dev/lab" \
    "$TARGET_HOME/dev/tools/bin" \
    "$TARGET_HOME/dev/kb" \
    "$TARGET_HOME/heavy" \
    "$TARGET_HOME/.config/zsh" \
    "$TARGET_HOME/.config/git" \
    "$TARGET_HOME/.config/vim" \
    "$TARGET_HOME/.local/bin" \
    "$TARGET_HOME/.local/state/zsh" \
    "$TARGET_HOME/.local/state/vim/undo" \
    "$TARGET_HOME/.local/state/vim/swap" \
    "$TARGET_HOME/.local/state/less" \
    "$TARGET_HOME/.local/state/python" \
    "$TARGET_HOME/.cache/zsh"
  do
    ensure_dir "$d"
  done

  echo "--- [2/4] XDG & tool configs ---"
  link_path "$DOTFILES_DIR/config/zsh/env.zsh"    "$TARGET_HOME/.config/zsh/env.zsh"
  link_path "$DOTFILES_DIR/config/zsh/custom.zsh" "$TARGET_HOME/.config/zsh/custom.zsh"
  link_path "$DOTFILES_DIR/config/git/config"     "$TARGET_HOME/.config/git/config"
  link_path "$DOTFILES_DIR/config/vim/vimrc"      "$TARGET_HOME/.config/vim/vimrc"
  link_path "$DOTFILES_DIR/config/ignore"         "$TARGET_HOME/.ignore"
  ensure_zshenv_loader
else
  echo "--- [1-2/4] Skipped home & XDG configs (--ai-only) ---"
fi

# 2. Sync upstream skills (online mode only)
echo "--- [3/4] AI skills sync ---"
if [[ "$OFFLINE" -eq 1 ]]; then
  echo "[skip]   offline mode: using bundled skills in $DOTFILES_DIR/ai/skills"
elif [[ -x "$DOTFILES_DIR/ai/sync-skills.sh" ]]; then
  if [[ "$UPDATE_SKILLS" -eq 1 ]]; then
    run_cmd "$DOTFILES_DIR/ai/sync-skills.sh" --update
  else
    run_cmd "$DOTFILES_DIR/ai/sync-skills.sh"
  fi
else
  echo "[WARN]   sync-skills.sh not found or not executable; skipping" >&2
fi

# 3. Cross-agent AI rules & skills bridges
echo "--- [4/4] Cross-agent AI bridges ---"
link_path "$DOTFILES_DIR/ai/AGENTS.md" "$TARGET_HOME/.config/AGENTS.md"

# Antigravity / Gemini CLI
link_path "$DOTFILES_DIR/ai/GEMINI.md" "$TARGET_HOME/.gemini/GEMINI.md"
link_path "$DOTFILES_DIR/ai/AGENTS.md" "$TARGET_HOME/.gemini/AGENTS.md"
link_path "$DOTFILES_DIR/ai/skills"    "$TARGET_HOME/.gemini/skills"

# Claude Code
link_path "$DOTFILES_DIR/ai/CLAUDE.md" "$TARGET_HOME/.claude/CLAUDE.md"
link_path "$DOTFILES_DIR/ai/AGENTS.md" "$TARGET_HOME/.claude/AGENTS.md"
link_path "$DOTFILES_DIR/ai/skills"    "$TARGET_HOME/.claude/skills"

# GitHub Copilot CLI / shared agents standard
link_path "$DOTFILES_DIR/ai/AGENTS.md" "$TARGET_HOME/.copilot/AGENTS.md"
link_path "$DOTFILES_DIR/ai/skills"    "$TARGET_HOME/.copilot/skills"
link_path "$DOTFILES_DIR/ai/AGENTS.md" "$TARGET_HOME/.agents/AGENTS.md"
link_path "$DOTFILES_DIR/ai/skills"    "$TARGET_HOME/.agents/skills"

# 4. Optional graphify CLI install
if [[ "$WITH_GRAPHIFY" -eq 1 ]]; then
  echo "--- [opt] Graphify CLI ---"
  if [[ "$OFFLINE" -eq 1 ]]; then
    echo "[WARN]   --with-graphify ignored in --offline mode (requires PyPI)" >&2
  elif ! command -v python3 >/dev/null 2>&1; then
    echo "[WARN]   python3 not found; skipping graphify install" >&2
  else
    venv_dir="$TARGET_HOME/dev/tools/graphify-venv"
    bin_dir="$TARGET_HOME/dev/tools/bin"
    ensure_dir "$bin_dir"
    if [[ ! -d "$venv_dir" ]]; then
      run_cmd python3 -m venv "$venv_dir"
    fi
    run_cmd "$venv_dir/bin/pip" install --upgrade --quiet pip graphifyy
    echo "[link]   $bin_dir/graphify -> ../graphify-venv/bin/graphify"
    run_cmd ln -sfn "../graphify-venv/bin/graphify" "$bin_dir/graphify"
  fi
fi

# 5. Runtime advisory checks (non-fatal)
echo
echo "=== Verification & Runtime Notes ==="
if [[ "$DRY_RUN" -eq 0 ]]; then
  skill_count="$(find -L "$DOTFILES_DIR/ai/skills" -mindepth 2 -maxdepth 2 -name SKILL.md 2>/dev/null | wc -l | tr -d ' ')"
  echo "[info]   Available skills in ai/skills/: $skill_count"
fi
if ! command -v node >/dev/null 2>&1; then
  echo "[note]   'node' (>=18) not found in PATH — required when running archify diagram renderer."
fi
if ! command -v graphify >/dev/null 2>&1 && [[ ! -x "$TARGET_HOME/dev/tools/bin/graphify" ]]; then
  echo "[note]   'graphify' CLI not installed — re-run with --with-graphify if needed."
fi
echo "Done."
