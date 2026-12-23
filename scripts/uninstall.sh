#!/usr/bin/env bash
# Undo install.sh, using the manifest it wrote
# Usage: uninstall.sh [--dry-run]
set -euo pipefail

import_line="@~/.claude/global.md"
user_md="$HOME/.claude/CLAUDE.md"
manifest="$HOME/.claude/skills-repo.manifest"
dry_run=false
case "${1:-}" in
  "") ;;
  --dry-run) dry_run=true ;;
  *) echo "usage: uninstall.sh [--dry-run]" >&2; exit 2 ;;
esac

if [[ ! -f "$manifest" ]]; then
  echo "no manifest at $manifest, nothing to remove"
  exit 0
fi

remove_import() {
  [[ -f "$user_md" ]] || return 0
  if $dry_run; then echo "would remove $import_line from $user_md"; return; fi
  local rest
  rest="$(mktemp "$HOME/.claude/CLAUDE.md.XXXXXX")"
  # grep exits 1 when no other line is left
  grep -vxF "$import_line" "$user_md" > "$rest" || [[ $? -eq 1 ]]
  if [[ "$1" == created && ! -s "$rest" ]]; then
    rm "$user_md"
  else
    # Write through the path so a symlinked CLAUDE.md stays a symlink
    cat "$rest" > "$user_md"
  fi
  rm "$rest"
  echo "removed $import_line from $user_md"
}

while IFS=$'\t' read -r kind path target; do
  case "$kind" in
    link)
      if [[ -L "$path" && "$(readlink "$path")" == "$target" ]]; then
        if $dry_run; then echo "would remove $path"; else rm "$path"; echo "removed $path"; fi
      elif [[ -e "$path" || -L "$path" ]]; then
        echo "kept $path, it is no longer the link this repo made" >&2
      fi ;;
    import | created) remove_import "$kind" ;;
  esac
done < "$manifest"

if $dry_run; then
  echo "would remove the settings install.sh added"
else
  bash "$(dirname "$0")/settings.sh" remove
  rm "$manifest"
fi
