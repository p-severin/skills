#!/usr/bin/env bash
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
home_dir=${HOME:?HOME is required}

usage() {
  echo "usage: $0 [antigravity|claude|codex|cursor|grok|pi ...]" >&2
}

link_path() {
  local dest_root="$1"
  local src="$2"
  local name="$3"
  local target="$dest_root/$name"
  mkdir -p "$dest_root"
  if [[ -L "$target" || ! -e "$target" ]]; then
    ln -sfn "$src" "$target"
    return
  fi
  echo "refusing to replace non-symlink: $target" >&2
  exit 1
}

targets=()
if [[ "$#" -eq 0 ]]; then
  targets=(antigravity claude codex cursor grok pi)
else
  for arg in "$@"; do
    case "$arg" in
      antigravity|claude|codex|cursor|grok|pi)
        targets+=("$arg")
        ;;
      -h|--help)
        usage
        exit 0
        ;;
      *)
        echo "unknown harness: $arg" >&2
        usage
        exit 1
        ;;
    esac
  done
fi

shopt -s nullglob
found=0
for plugin in "$root"/plugins/*/; do
  if [[ ! -f "${plugin}plugin.json" ]]; then
    continue
  fi
  plugin_dir=${plugin%/}
  name=$(basename "$plugin_dir")
  found=$((found + 1))

  for harness in "${targets[@]}"; do
    case "$harness" in
      antigravity)
        link_path "$home_dir/.gemini/config/plugins" "$plugin_dir" "$name"
        ;;
      claude)
        link_path "$home_dir/.claude/plugins/local" "$plugin_dir" "$name"
        ;;
      codex)
        link_path "$home_dir/.codex/plugins" "$plugin_dir" "$name"
        ;;
      cursor)
        link_path "$home_dir/.cursor/plugins/local" "$plugin_dir" "$name"
        if [[ -f "$plugin_dir/cursor-rules/$name.mdc" ]]; then
          link_path "$home_dir/.cursor/rules" "$plugin_dir/cursor-rules/$name.mdc" "$name.mdc"
        fi
        ;;
      grok)
        link_path "$home_dir/.grok/plugins" "$plugin_dir" "$name"
        ;;
      pi)
        if [[ -d "$plugin_dir/pi" ]]; then
          link_path "$home_dir/.pi/agent/extensions" "$plugin_dir/pi" "$name"
        fi
        ;;
    esac
  done
done

if [[ "$found" -eq 0 ]]; then
  echo "no plugins found under $root/plugins" >&2
  exit 1
fi

echo "linked $found plugin(s) for: ${targets[*]}"
for harness in "${targets[@]}"; do
  case "$harness" in
    claude)
      echo "Claude Code: load with --plugin-dir $home_dir/.claude/plugins/local/<name>"
      ;;
    codex)
      echo "Codex: load with --plugin-dir $home_dir/.codex/plugins/<name> or register in $home_dir/.agents/plugins/marketplace.json"
      ;;
  esac
done
