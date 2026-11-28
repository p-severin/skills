#!/usr/bin/env bash
set -euo pipefail

state_file="${PLAIN_TALK_STATE_FILE:-$HOME/.config/plain-talk/mode}"
mode="on"
if [[ -f "$state_file" ]]; then
  val=$(tr -d '[:space:]' < "$state_file" | tr '[:upper:]' '[:lower:]')
  if [[ "$val" == "off" ]]; then
    mode="off"
  fi
fi
printf 'plain-talk: %s\n' "$mode"
