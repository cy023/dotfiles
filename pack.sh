#!/usr/bin/env bash
set -euo pipefail

# Package ~/dev/dotfiles into a compact, self-contained offline deployment tarball.
# Dereferences only the curated skills in ai/skills/ (skipping ai/vendor/ and .git/).
#
# Usage:
#   ./pack.sh [options]
#
# Options:
#   --out <path>   Output tarball path (default: ./dist/dotfiles-bundle-YYYYMMDD-HHMMSS.tar.gz)
#   --ai-only      Bundle only bootstrap.sh and ai/ (omit config/)
#   --with-omz     Include ~/.oh-my-zsh (excluding .git, cache, log) for offline Zsh deployment
#   -h, --help     Show this help message

DOTFILES_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STAMP="$(date +%Y%m%d-%H%M%S)"
AI_ONLY=0
WITH_OMZ=0
OUT_PATH=""

usage() {
  sed -n '4,14p' "$0" | sed 's/^# \{0,1\}//'
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --out)
      shift
      OUT_PATH="${1:?--out requires a file path}"
      ;;
    --ai-only)
      AI_ONLY=1
      ;;
    --with-omz)
      WITH_OMZ=1
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
  shift
done

if [[ "$AI_ONLY" -eq 1 && "$WITH_OMZ" -eq 1 ]]; then
  echo "[ERROR] --with-omz cannot be combined with --ai-only" >&2
  exit 1
fi

if [[ -z "$OUT_PATH" ]]; then
  mkdir -p "$DOTFILES_DIR/dist"
  if [[ "$AI_ONLY" -eq 1 ]]; then
    OUT_PATH="$DOTFILES_DIR/dist/dotfiles-ai-bundle-${STAMP}.tar.gz"
  elif [[ "$WITH_OMZ" -eq 1 ]]; then
    OUT_PATH="$DOTFILES_DIR/dist/dotfiles-omz-bundle-${STAMP}.tar.gz"
  else
    OUT_PATH="$DOTFILES_DIR/dist/dotfiles-bundle-${STAMP}.tar.gz"
  fi
fi

# Verify all curated skills resolve cleanly before packing
skill_count=0
for entry in "$DOTFILES_DIR/ai/skills"/*; do
  [[ -e "$entry" || -L "$entry" ]] || continue
  if [[ ! -f "$entry/SKILL.md" ]]; then
    echo "[ERROR] Broken or invalid skill (missing SKILL.md): $entry" >&2
    exit 1
  fi
  skill_count=$((skill_count + 1))
done

STAGE_DIR="$(mktemp -d)"
trap 'rm -rf "$STAGE_DIR"' EXIT

BUNDLE_ROOT="$STAGE_DIR/dotfiles"
mkdir -p "$BUNDLE_ROOT/ai/skills"

# Copy core scripts and metadata
cp -a "$DOTFILES_DIR/bootstrap.sh" "$BUNDLE_ROOT/"
cp -a "$DOTFILES_DIR/.gitignore"   "$BUNDLE_ROOT/"
cp -a "$DOTFILES_DIR/ai/AGENTS.md" "$BUNDLE_ROOT/ai/"
cp -a "$DOTFILES_DIR/ai/CLAUDE.md" "$BUNDLE_ROOT/ai/"
cp -a "$DOTFILES_DIR/ai/GEMINI.md" "$BUNDLE_ROOT/ai/"
cp -a "$DOTFILES_DIR/ai/skills-manifest.tsv" "$BUNDLE_ROOT/ai/"
cp -a "$DOTFILES_DIR/ai/sync-skills.sh"      "$BUNDLE_ROOT/ai/"

if [[ "$AI_ONLY" -eq 0 && -d "$DOTFILES_DIR/config" ]]; then
  cp -a "$DOTFILES_DIR/config" "$BUNDLE_ROOT/"
fi

OMZ_SOURCE="${ZSH:-$HOME/.oh-my-zsh}"
if [[ "$WITH_OMZ" -eq 1 ]]; then
  if [[ ! -d "$OMZ_SOURCE" || ! -f "$OMZ_SOURCE/oh-my-zsh.sh" ]]; then
    echo "[ERROR] Oh My Zsh not found at $OMZ_SOURCE" >&2
    exit 1
  fi
  mkdir -p "$BUNDLE_ROOT/vendor/oh-my-zsh"
  tar -C "$OMZ_SOURCE" \
    --exclude='.git' \
    --exclude='./cache/*' \
    --exclude='./log/*' \
    -cf - . | tar -C "$BUNDLE_ROOT/vendor/oh-my-zsh" -xf -
fi

# Dereference curated skills so the bundle works 100% offline without ai/vendor/
for entry in "$DOTFILES_DIR/ai/skills"/*; do
  [[ -e "$entry" ]] || continue
  name="$(basename "$entry")"
  cp -RL "$entry" "$BUNDLE_ROOT/ai/skills/$name"
done

# Strip any nested .git metadata if an upstream skill happened to include it
find "$BUNDLE_ROOT/ai/skills" -name ".git" -exec rm -rf {} + 2>/dev/null || true

# Record provenance & deploy instructions inside the bundle
{
  echo "Dotfiles Offline Bundle"
  echo "======================="
  echo "Created : $(date -Iseconds)"
  echo "Mode    : $([[ "$AI_ONLY" -eq 1 ]] && echo "ai-only" || ([[ "$WITH_OMZ" -eq 1 ]] && echo "full+omz" || echo "full"))"
  echo "Skills  : $skill_count"
  echo "OMZ     : $([[ "$WITH_OMZ" -eq 1 ]] && echo "bundled" || echo "online (via bootstrap.sh)")"
  echo
  echo "Deploy on target machine:"
  echo "  mkdir -p ~/dev"
  echo "  tar xzf $(basename "$OUT_PATH") -C ~/dev/"
  if [[ "$AI_ONLY" -eq 1 ]]; then
    echo "  ~/dev/dotfiles/bootstrap.sh --offline --ai-only --dry-run"
    echo "  ~/dev/dotfiles/bootstrap.sh --offline --ai-only"
  else
    echo "  ~/dev/dotfiles/bootstrap.sh --offline --dry-run"
    echo "  ~/dev/dotfiles/bootstrap.sh --offline"
  fi
  echo
  echo "Vendor Repo Revisions:"
  if [[ -d "$DOTFILES_DIR/ai/vendor" ]]; then
    for r in "$DOTFILES_DIR/ai/vendor"/*; do
      [[ -d "$r/.git" ]] || continue
      rname="$(basename "$r")"
      sha="$(git -C "$r" rev-parse --short HEAD 2>/dev/null || echo "unknown")"
      url="$(git -C "$r" remote get-url origin 2>/dev/null || echo "unknown")"
      printf '  %-24s %s  %s\n' "$rname" "$sha" "$url"
    done
  fi
  echo
  echo "Included Skills:"
  for entry in "$BUNDLE_ROOT/ai/skills"/*; do
    [[ -d "$entry" ]] || continue
    printf '  - %s\n' "$(basename "$entry")"
  done | sort
  if [[ "$WITH_OMZ" -eq 1 ]]; then
    echo
    echo "Oh My Zsh Revisions:"
    omz_sha="$(git -C "$OMZ_SOURCE" rev-parse --short HEAD 2>/dev/null || echo "unknown")"
    printf '  %-24s %s\n' "oh-my-zsh" "$omz_sha"
    for kind in themes plugins; do
      [[ -d "$OMZ_SOURCE/custom/$kind" ]] || continue
      for entry in "$OMZ_SOURCE/custom/$kind"/*; do
        [[ -d "$entry/.git" ]] || continue
        ename="$(basename "$entry")"
        esha="$(git -C "$entry" rev-parse --short HEAD 2>/dev/null || echo "unknown")"
        eurl="$(git -C "$entry" remote get-url origin 2>/dev/null || echo "unknown")"
        printf '  %-24s %s  %s\n' "$kind/$ename" "$esha" "$eurl"
      done
    done
  fi
} > "$BUNDLE_ROOT/BUNDLE_INFO.txt"

mkdir -p "$(dirname "$OUT_PATH")"
tar -czf "$OUT_PATH" -C "$STAGE_DIR" dotfiles

size="$(du -sh "$OUT_PATH" | awk '{print $1}')"
echo "Packed $skill_count skills -> $OUT_PATH ($size)"
