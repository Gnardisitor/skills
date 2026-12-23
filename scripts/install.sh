#!/usr/bin/env bash
# Link this repo's skills and rules into the home directory, import the global rules, and merge settings
# Usage: install.sh [--dry-run]
set -euo pipefail

repo="$(cd "$(dirname "$0")/.." && pwd)"
import_line="@~/.claude/global.md"
user_md="$HOME/.claude/CLAUDE.md"
manifest="$HOME/.claude/skills-repo.manifest"
dry_run=false
case "${1:-}" in
  "") ;;
  --dry-run) dry_run=true ;;
  *) echo "usage: install.sh [--dry-run]" >&2; exit 2 ;;
esac

# Other agents read ~/.agents/skills. Some setups make it the same folder as ~/.claude/skills
skill_dirs=("$HOME/.claude/skills")
[[ "$HOME/.agents/skills" -ef "$HOME/.claude/skills" ]] || skill_dirs+=("$HOME/.agents/skills")

paths=() targets=()
add() { paths+=("$1"); targets+=("$2"); }
for skill in "$repo"/skills/*/; do
  for dir in "${skill_dirs[@]}"; do
    add "$dir/$(basename "$skill")" "${skill%/}"
  done
done
for rule in "$repo"/global/rules/*.md; do
  add "$HOME/.claude/rules/$(basename "$rule")" "$rule"
done
add "$HOME/.claude/global.md" "$repo/global/global.md"
add "$HOME/.claude/statusline.sh" "$repo/global/statusline.sh"

# Fails here, before any change, when jq is missing or the settings file is not valid JSON
command -v jq >/dev/null || { echo "jq is required" >&2; exit 1; }
new_settings="$(bash "$repo/scripts/settings.sh" preview)"

from_last_install() {
  [[ -L "$1" && -f "$manifest" ]] && grep -qxF "link"$'\t'"$1"$'\t'"$(readlink "$1")" "$manifest"
}

conflicts=()
for path in "${paths[@]}"; do
  if [[ -e "$path" || -L "$path" ]] && ! from_last_install "$path"; then
    conflicts+=("$path")
  fi
done
if ((${#conflicts[@]})); then
  echo "these paths already exist and are not from this repo. Move or delete them, then rerun:" >&2
  printf '  %s\n' "${conflicts[@]}" >&2
  exit 1
fi

if $dry_run; then
  for i in "${!paths[@]}"; do echo "would link ${paths[i]} -> ${targets[i]}"; done
  echo "would import $import_line in $user_md"
  echo "would add these missing settings: $new_settings"
  exit 0
fi

if [[ -f "$manifest" ]]; then bash "$repo/scripts/uninstall.sh" >/dev/null; fi

mkdir -p "$HOME/.claude/rules" "${skill_dirs[@]}"
: > "$manifest"
for i in "${!paths[@]}"; do
  ln -s "${targets[i]}" "${paths[i]}"
  printf 'link\t%s\t%s\n' "${paths[i]}" "${targets[i]}" >> "$manifest"
  echo "linked ${paths[i]}"
done

if ! grep -qxF "$import_line" "$user_md" 2>/dev/null; then
  if [[ -e "$user_md" ]]; then echo import >> "$manifest"; else echo created >> "$manifest"; fi
  # Start on a new line when the file does not end with one
  if [[ -s "$user_md" && -n "$(tail -c 1 "$user_md")" ]]; then echo >> "$user_md"; fi
  echo "$import_line" >> "$user_md"
  echo "imported $import_line in $user_md"
fi

bash "$repo/scripts/settings.sh" add
echo "merged settings into $HOME/.claude/settings.json"
