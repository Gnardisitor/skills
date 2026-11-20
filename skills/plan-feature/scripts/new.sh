#!/usr/bin/env bash
# Create a numbered feature folder or decision record from the templates
# Usage: new.sh feature|decision <slug> "<Title>" [roadmap id]
set -euo pipefail

kind="${1:?usage: new.sh feature|decision <slug> \"<Title>\"}"
slug="${2:?missing slug}"
title="${3:-$slug}"
roadmap="${4:-none}"
templates="$(cd "$(dirname "$0")/../templates" && pwd)"
today="$(date +%F)"

[[ -d docs ]] || { echo "docs/ not found. Run /organize-repo first" >&2; exit 1; }
[[ "$slug" =~ ^[a-z0-9-]+$ ]] || { echo "slug must be lowercase letters, digits, and dashes" >&2; exit 1; }

next_id() {
  local last
  last="$(find "$1" -maxdepth 1 -regextype posix-extended -regex '.*/[0-9]{4}-.*' -printf '%f\n' 2>/dev/null \
    | cut -c1-4 | sort -n | tail -1)"
  printf '%04d' "$((10#${last:-0} + 1))"
}

fill() {
  sed -e "s/{{ID}}/$id/g" -e "s/{{SLUG}}/$slug/g" -e "s/{{TITLE}}/$title/g" -e "s/{{DATE}}/$today/g" -e "s/{{ROADMAP}}/$roadmap/g" "$1"
}

case "$kind" in
  feature)
    mkdir -p docs/features
    id="$(next_id docs/features)"
    dir="docs/features/$id-$slug"
    mkdir -p "$dir"
    for name in plan spec todo metrics; do
      fill "$templates/$name.md" > "$dir/$name.md"
    done
    entry="- [$id-$slug](features/$id-$slug/todo.md): $title"
    if [[ -f docs/todo.md ]] && grep -q '^## Active' docs/todo.md; then
      # Append after the last list item of the Active section so entries stay in order
      awk -v entry="$entry" '
        { lines[NR] = $0 }
        /^## / { if (active && !at) at = last ? last : start; active = ($0 == "## Active"); if (active) start = NR }
        active && /^- / { last = NR }
        END {
          if (active && !at) at = last ? last : start
          for (i = 1; i <= NR; i++) {
            print lines[i]
            if (i == at) { if (!last) print ""; print entry }
          }
        }' docs/todo.md > docs/todo.md.tmp
      mv docs/todo.md.tmp docs/todo.md
    else
      printf '\n## Active\n\n%s\n' "$entry" >> docs/todo.md
    fi
    echo "$dir/"
    ;;
  decision)
    mkdir -p docs/decisions
    id="$(next_id docs/decisions)"
    file="docs/decisions/$id-$slug.md"
    fill "$templates/decision.md" > "$file"
    echo "$file"
    ;;
  *)
    echo "unknown kind: $kind" >&2
    exit 1
    ;;
esac
