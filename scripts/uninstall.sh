#!/usr/bin/env bash
# Remove every link listed in the install manifest, then the manifest itself
# Usage: uninstall.sh [--dry-run]
set -euo pipefail

manifest="$HOME/.claude/skills-repo.manifest"
dry_run=false
[[ "${1:-}" == "--dry-run" ]] && dry_run=true

if [[ ! -f "$manifest" ]]; then
  echo "no manifest at $manifest, nothing to remove"
  exit 0
fi

while IFS= read -r path; do
  [[ -z "$path" || "$path" == \#* ]] && continue
  if [[ -L "$path" ]]; then
    if $dry_run; then echo "would remove $path"; else rm "$path" && echo "removed $path"; fi
  elif [[ -e "$path" ]]; then
    echo "kept $path, it is no longer a link from this repo" >&2
  fi
done < "$manifest"

if $dry_run; then echo "would remove $manifest"; else rm "$manifest" && echo "removed $manifest"; fi
