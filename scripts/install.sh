#!/usr/bin/env bash
# Link this repo's skills, rules, and global CLAUDE.md into ~/.agents and ~/.claude
# Every created link is listed in the manifest so uninstall.sh can remove exactly those
# Usage: install.sh [--dry-run]
set -euo pipefail

repo="$(cd "$(dirname "$0")/.." && pwd)"
manifest="$HOME/.claude/skills-repo.manifest"
dry_run=false
[[ "${1:-}" == "--dry-run" ]] && dry_run=true

# Pairs of link path and target, in creation order
links=()
for skill in "$repo"/skills/*/; do
  name="$(basename "$skill")"
  links+=("$HOME/.agents/skills/$name" "${skill%/}")
  links+=("$HOME/.claude/skills/$name" "$HOME/.agents/skills/$name")
done
for rule in "$repo"/global/rules/*.md; do
  links+=("$HOME/.claude/rules/$(basename "$rule")" "$rule")
done
links+=("$HOME/.claude/CLAUDE.md" "$repo/global/CLAUDE.md")

if [[ -f "$manifest" ]]; then
  echo "manifest found, removing the previous install first"
  if $dry_run; then
    grep -v '^#' "$manifest" | sed 's/^/would remove /'
  else
    bash "$repo/scripts/uninstall.sh"
  fi
fi

# Check every path before touching anything, so a conflict leaves the system unchanged
conflicts=()
for ((i = 0; i < ${#links[@]}; i += 2)); do
  path="${links[i]}"
  if [[ -e "$path" || -L "$path" ]] && ! { $dry_run && [[ -f "$manifest" ]] && grep -qxF "$path" "$manifest"; }; then
    conflicts+=("$path")
  fi
done
if ((${#conflicts[@]})); then
  echo "these paths already exist and are not from this repo. Move or delete them, then rerun:" >&2
  printf '  %s\n' "${conflicts[@]}" >&2
  exit 1
fi

if $dry_run; then
  for ((i = 0; i < ${#links[@]}; i += 2)); do
    echo "would link ${links[i]} -> ${links[i + 1]}"
  done
  exit 0
fi

mkdir -p "$HOME/.agents/skills" "$HOME/.claude/skills" "$HOME/.claude/rules"
echo "# installed from $repo on $(date +%F)" > "$manifest"
for ((i = 0; i < ${#links[@]}; i += 2)); do
  ln -s "${links[i + 1]}" "${links[i]}"
  echo "${links[i]}" >> "$manifest"
  echo "linked ${links[i]}"
done

for tool in uv git; do
  command -v "$tool" >/dev/null || echo "missing $tool, the scripts need it"
done
[[ -e "$HOME/.claude/skills/humanizer" ]] || echo "missing humanizer skill, write-docs uses it"
echo "manifest $manifest"
