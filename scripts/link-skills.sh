#!/usr/bin/env bash
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
home_dir=${HOME:?HOME is required}

prune_stale() {
  local dest_root="$1"
  local link target
  [ -d "$dest_root" ] || return 0
  for link in "$dest_root"/*; do
    if [[ -L "$link" && ! -e "$link" ]]; then
      target=$(readlink "$link")
      if [[ "$target" == "$root/skills/"* ]]; then
        rm "$link"
        pruned=$((pruned + 1))
      fi
    fi
  done
}

link_one() {
  local dest_root="$1"
  local skill_dir="$2"
  local name target
  name=$(basename "$skill_dir")
  target="$dest_root/$name"
  mkdir -p "$dest_root"
  if [[ -L "$target" || ! -e "$target" ]]; then
    ln -sfn "$skill_dir" "$target"
    return
  fi
  echo "refusing to replace non-symlink: $target" >&2
  exit 1
}

shopt -s nullglob
pruned=0
prune_stale "$home_dir/.claude/skills"
prune_stale "$home_dir/.agents/skills"

found=0
for group_dir in "$root"/skills/*/; do
  for skill in "$group_dir"*/; do
    if [[ -f "${skill}SKILL.md" ]]; then
      skill_dir=${skill%/}
      link_one "$home_dir/.claude/skills" "$skill_dir"
      link_one "$home_dir/.agents/skills" "$skill_dir"
      found=$((found + 1))
    fi
  done
done

if [[ "$found" -eq 0 ]]; then
  echo "no skills found under $root" >&2
  exit 1
fi

msg="linked $found skills into $home_dir/.claude/skills and $home_dir/.agents/skills"
if [[ "$pruned" -gt 0 ]]; then
  msg+=" (pruned $pruned stale links)"
fi
echo "$msg"
