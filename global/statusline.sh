#!/usr/bin/env bash
# Print the model, folder, git branch, and context use from the JSON Claude Code sends
input="$(cat)"
IFS=$'\t' read -r model dir used < <(jq -r '[.model.display_name // "?", .workspace.current_dir // .cwd // ".",
  (.context_window.used_percentage // 0 | floor)] | @tsv' <<< "$input")
branch="$(git -C "$dir" branch --show-current 2>/dev/null)"
echo "$model | ${dir##*/}${branch:+ ($branch)} | context $used%"
