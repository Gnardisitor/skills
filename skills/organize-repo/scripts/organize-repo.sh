#!/usr/bin/env bash
# Create the standard repo layout without overwriting existing files
set -euo pipefail

project="${1:-$(basename "$PWD")}"
templates="$(cd "$(dirname "$0")/../templates" && pwd)"
today="$(date +%F)"

copy() {
  local src="$1" dest="$2"
  if [[ -e "$dest" || -L "$dest" ]]; then
    echo "exists   $dest"
    return
  fi
  mkdir -p "$(dirname "$dest")"
  sed -e "s/{{PROJECT}}/$project/g" -e "s/{{DATE}}/$today/g" "$src" > "$dest"
  echo "created  $dest"
}

copy "$templates/README.md" README.md
copy "$templates/CLAUDE.md" CLAUDE.md

if [[ -e AGENTS.md || -L AGENTS.md ]]; then
  echo "exists   AGENTS.md"
else
  ln -s CLAUDE.md AGENTS.md
  echo "created  AGENTS.md -> CLAUDE.md"
fi

while IFS= read -r -d '' file; do
  copy "$file" "${file#"$templates/"}"
done < <(find "$templates/docs" -type f -print0)

mkdir -p docs/decisions docs/features docs/user
