#!/usr/bin/env bash
set -euo pipefail

# Sync upstream AI skill repositories into ai/vendor/ and create relative
# symlinks for curated skills in ai/skills/.
#
# Usage:
#   ./sync-skills.sh           # clone missing repos and sync symlinks
#   ./sync-skills.sh --update  # git pull existing vendor repos and sync symlinks

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MANIFEST="$SCRIPT_DIR/skills-manifest.tsv"
VENDOR_DIR="$SCRIPT_DIR/vendor"
SKILLS_DIR="$SCRIPT_DIR/skills"

UPDATE=0
if [[ "${1:-}" == "--update" ]]; then
  UPDATE=1
elif [[ -n "${1:-}" ]]; then
  echo "Usage: $0 [--update]" >&2
  exit 1
fi

mkdir -p "$VENDOR_DIR" "$SKILLS_DIR"

declare -A WANTED_SKILLS=()

while IFS=$'\t' read -r kind col1 col2; do
  # Skip empty lines and comments
  [[ -z "${kind:-}" || "$kind" == \#* ]] && continue

  case "$kind" in
    repo)
      repo_dir="$VENDOR_DIR/$col1"
      if [[ ! -d "$repo_dir/.git" ]]; then
        echo "[clone] $col1 <- $col2"
        git clone --depth 1 --quiet "$col2" "$repo_dir"
      elif [[ "$UPDATE" -eq 1 ]]; then
        echo "[pull]  $col1"
        git -C "$repo_dir" pull --ff-only --quiet || echo "  WARN: failed to pull $col1" >&2
      fi
      ;;
    skill)
      WANTED_SKILLS["$col1"]="$col2"
      ;;
    *)
      echo "WARN: unknown manifest entry '$kind'" >&2
      ;;
  esac
done < "$MANIFEST"

# Remove stale vendor symlinks in ai/skills/ (never touch real directories or non-vendor links)
for entry in "$SKILLS_DIR"/*; do
  [[ -L "$entry" ]] || continue
  target="$(readlink "$entry")"
  [[ "$target" == ../vendor/* ]] || continue
  name="$(basename "$entry")"
  if [[ -z "${WANTED_SKILLS[$name]+x}" ]]; then
    echo "[prune] $name (removed from manifest)"
    rm "$entry"
  fi
done

# Create / update relative symlinks for curated skills
missing=0
for name in "${!WANTED_SKILLS[@]}"; do
  rel_target="../vendor/${WANTED_SKILLS[$name]}"
  abs_target="$VENDOR_DIR/${WANTED_SKILLS[$name]}"
  link_path="$SKILLS_DIR/$name"

  if [[ ! -f "$abs_target/SKILL.md" ]]; then
    echo "[ERROR] Missing SKILL.md at $abs_target" >&2
    missing=$((missing + 1))
    continue
  fi

  if [[ -e "$link_path" && ! -L "$link_path" ]]; then
    echo "[SKIP]  $name exists as a real directory (preserving local skill)" >&2
    continue
  fi

  ln -sfn "$rel_target" "$link_path"
done

if [[ "$missing" -gt 0 ]]; then
  echo "Completed with $missing missing skill(s)." >&2
  exit 1
fi

echo "Synced ${#WANTED_SKILLS[@]} vendor skill(s) into $SKILLS_DIR"
