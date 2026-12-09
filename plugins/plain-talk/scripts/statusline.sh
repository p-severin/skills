#!/usr/bin/env bash
set -euo pipefail

tmp_root="${TMPDIR:-/tmp}"
tmp_root="${tmp_root%/}"
state_dir="${PLAIN_TALK_STATE_DIR:-${tmp_root}/plain-talk-$(id -u)}"

session_id=""
if [[ ! -t 0 ]]; then
  session_id=$(python3 -c '
import json, re, sys
raw = sys.stdin.read().strip()
if not raw:
    sys.exit(0)
try:
    data = json.loads(raw)
except Exception:
    sys.exit(0)
if not isinstance(data, dict):
    sys.exit(0)
sid = data.get("session_id") or data.get("sessionId") or ""
if isinstance(sid, str):
    print(re.sub(r"[^A-Za-z0-9._-]+", "_", sid.strip()).strip("."))
' 2>/dev/null || true)
fi

mode="on"
if [[ -n "$session_id" && -f "${state_dir}/${session_id}" ]]; then
  val=$(tr -d '[:space:]' < "${state_dir}/${session_id}" | tr '[:upper:]' '[:lower:]')
  if [[ "$val" == "off" ]]; then
    mode="off"
  fi
fi

printf 'plain-talk: %s\n' "$mode"
