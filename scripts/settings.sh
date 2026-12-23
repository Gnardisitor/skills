#!/usr/bin/env bash
# Merge global/settings.json into the user's settings, or take back what was merged
# Existing values always win. The record holds only what this script added
# Usage: settings.sh preview | add | remove
set -euo pipefail

wanted="$(cd "$(dirname "$0")/.." && pwd)/global/settings.json"
settings="$HOME/.claude/settings.json"
record="$HOME/.claude/skills-repo.settings.json"

current='{}'
if [[ -s "$settings" ]]; then current="$(jq . "$settings")"; fi

missing() {
  jq --argjson have "$current" '
    (.permissions.deny - ($have.permissions.deny // [])) as $deny
    | with_entries(select(.key as $k | $k != "permissions" and ($have | has($k) | not)))
    | if $deny == [] then . else .permissions = {deny: $deny} end' "$wanted"
}

# Write through the path so a symlinked settings file stays a symlink
save() { printf '%s\n' "$1" > "$settings"; }

case "${1:-}" in
  preview) missing ;;
  add)
    added="$(missing)"
    merged="$(jq --argjson add "$added" '
      ((.permissions.deny // []) + ($add.permissions.deny // [])) as $deny
      | . + ($add | del(.permissions))
      | if $add.permissions then .permissions.deny = $deny else . end' <<< "$current")"
    printf '%s\n' "$added" > "$record"
    save "$merged" ;;
  remove)
    [[ -f "$record" ]] || exit 0
    # A value the user changed since the install is theirs, so it stays
    rest="$(jq --slurpfile r "$record" '
      $r[0] as $add
      | with_entries(select(.key as $k | $k == "permissions" or ($add | has($k) | not) or .value != $add[$k]))
      | if $add.permissions and .permissions.deny then
          .permissions.deny -= $add.permissions.deny
          | if .permissions.deny == [] then del(.permissions.deny) else . end
          | if .permissions == {} then del(.permissions) else . end
        else . end' <<< "$current")"
    save "$rest"
    rm "$record" ;;
  *) echo "usage: settings.sh preview | add | remove" >&2; exit 2 ;;
esac
