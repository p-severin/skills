#!/usr/bin/env python3
"""Best-effort Herdr observer for live ticket tabs, agent badges, and notifications."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

HERDR_TIMEOUT_S = 5


def _run_herdr(args: list[str]) -> dict[str, Any] | None:
    try:
        proc = subprocess.run(
            ["herdr", *args],
            text=True,
            capture_output=True,
            check=False,
            timeout=HERDR_TIMEOUT_S,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0 or not proc.stdout.strip():
        return None
    try:
        data = json.loads(proc.stdout)
        return data if isinstance(data, dict) else None
    except json.JSONDecodeError:
        return None


def _extract_tab_and_pane(payload: dict[str, Any] | None) -> tuple[str | None, str | None]:
    if not isinstance(payload, dict):
        return None, None
    result = payload.get("result")
    if not isinstance(result, dict):
        return None, None
    tab = result.get("tab") if isinstance(result.get("tab"), dict) else {}
    pane = result.get("root_pane") if isinstance(result.get("root_pane"), dict) else {}
    tab_id = str(tab.get("tab_id") or "") or None
    pane_id = str(pane.get("pane_id") or "") or None
    return tab_id, pane_id


def _extract_tab_label(payload: dict[str, Any] | None) -> tuple[str, str | None]:
    if not isinstance(payload, dict):
        return "", None
    result = payload.get("result")
    if not isinstance(result, dict):
        return "", None
    tab = result.get("tab") if isinstance(result.get("tab"), dict) else {}
    label = str(tab.get("label") or "").strip()
    ws_id = str(tab.get("workspace_id") or "").strip() or None
    return label, ws_id


def append_live_log(live_log: Path, text: str, lock: threading.Lock) -> None:
    try:
        with lock:
            live_log.parent.mkdir(parents=True, exist_ok=True)
            with live_log.open("a", encoding="utf-8") as fh:
                fh.write(text)
                if not text.endswith("\n"):
                    fh.write("\n")
                fh.flush()
    except OSError:
        pass


class HerdrTicketView:
    """Tracks one ticket's live log stream and optional Herdr observer tab."""

    def __init__(
        self,
        enabled: bool,
        workspace_id: str | None,
        parent_tab_id: str | None,
        parent_tab_label: str,
        issue_number: int,
        title: str,
        live_log: Path,
    ) -> None:
        self.enabled = enabled
        self.workspace_id = workspace_id
        self.parent_tab_id = parent_tab_id
        self.parent_tab_label = parent_tab_label
        self.issue_number = issue_number
        self.title = title
        self.live_log = live_log
        self.log_lock = threading.Lock()
        self.tab_id: str | None = None
        self.pane_id: str | None = None
        self._seq = 0
        self._agent_name = f"issue-{issue_number}"

    def open(self, worktree: Path) -> None:
        stamp = datetime.now(timezone.utc).strftime("%H:%M:%SZ")
        parent_info = f"\nparent_tab: {self.parent_tab_label} ({self.parent_tab_id})" if self.parent_tab_id else ""
        append_live_log(
            self.live_log,
            f"=== [{stamp}] issue-loop #{self.issue_number}: {self.title} ===\nworktree: {worktree}{parent_info}",
            self.log_lock,
        )
        if not self.enabled:
            return
        prefix = f"{self.parent_tab_label}/" if self.parent_tab_label else ""
        short_title = self.title[:18].strip()
        label = f"{prefix}#{self.issue_number} {short_title}".strip()
        args = ["tab", "create", "--no-focus", "--cwd", str(worktree), "--label", label]
        if self.workspace_id:
            args.extend(["--workspace", self.workspace_id])
        if self.parent_tab_id:
            args.extend(["--env", f"ISSUE_LOOP_PARENT_TAB={self.parent_tab_id}"])
        self.tab_id, self.pane_id = _extract_tab_and_pane(_run_herdr(args))
        if not self.pane_id:
            return
        _run_herdr(["pane", "run", self.pane_id, "tail", "-n", "+1", "-f", str(self.live_log)])
        meta_args = ["pane", "report-metadata", "--source", "issue-loop", "--title", label]
        if self.parent_tab_id:
            meta_args.extend(["--token", f"parent_tab={self.parent_tab_id}"])
        meta_args.append(self.pane_id)
        _run_herdr(meta_args)
        self.report_state("working", "PREPARE_WORKTREE")

    def log_phase(self, phase: str, detail: str = "") -> None:
        stamp = datetime.now(timezone.utc).strftime("%H:%M:%SZ")
        suffix = f" ({detail})" if detail else ""
        append_live_log(self.live_log, f"\n--- [{stamp}] {phase}{suffix} ---", self.log_lock)
        self.report_state("working", phase)

    def stream_line(self, prefix: str, line: str) -> None:
        text = f"[{prefix}] {line}" if prefix else line
        append_live_log(self.live_log, text, self.log_lock)

    def report_state(self, state: str, message: str) -> None:
        if not self.enabled or not self.pane_id:
            return
        self._seq += 1
        _run_herdr(
            [
                "pane",
                "report-agent",
                "--source",
                "issue-loop",
                "--agent",
                self._agent_name,
                "--state",
                state,
                "--message",
                message[:120],
                "--seq",
                str(self._seq),
                self.pane_id,
            ]
        )

    def finish(self, status: str, detail: str) -> None:
        stamp = datetime.now(timezone.utc).strftime("%H:%M:%SZ")
        append_live_log(
            self.live_log,
            f"\n=== [{stamp}] FINISHED #{self.issue_number}: {status} ===\n{detail}",
            self.log_lock,
        )
        if not self.enabled:
            return
        if status == "MERGED":
            if self.pane_id:
                _run_herdr(["pane", "release-agent", "--source", "issue-loop", "--agent", self._agent_name, self.pane_id])
            if self.tab_id:
                _run_herdr(["tab", "close", self.tab_id])
            return
        if status == "READY_PR":
            self.report_state("idle", f"READY_PR: {detail[:80]}")
            return
        self.report_state("blocked", f"{status}: {detail[:80]}")
        _run_herdr(
            [
                "notification",
                "show",
                f"issue-loop: #{self.issue_number} {status}",
                "--body",
                (detail or self.title)[:180],
                "--sound",
                "request",
            ]
        )


class HerdrSession:
    """Resolves whether Herdr observer mode is active and creates per-ticket views."""

    def __init__(self, mode: str = "auto") -> None:
        has_bin = shutil.which("herdr") is not None
        in_herdr = os.environ.get("HERDR_ENV") == "1"
        self.workspace_id = os.environ.get("HERDR_WORKSPACE_ID") or None
        self.parent_tab_id = os.environ.get("HERDR_TAB_ID") or None
        self.parent_tab_label = ""
        if mode == "off":
            self.enabled = False
        elif mode == "on":
            self.enabled = has_bin
        else:
            self.enabled = has_bin and in_herdr
        if self.enabled and self.parent_tab_id:
            label, ws_id = _extract_tab_label(_run_herdr(["tab", "get", self.parent_tab_id]))
            self.parent_tab_label = label
            if not self.workspace_id and ws_id:
                self.workspace_id = ws_id

    def create_ticket_view(self, issue_number: int, title: str, live_log: Path) -> HerdrTicketView:
        return HerdrTicketView(
            self.enabled,
            self.workspace_id,
            self.parent_tab_id,
            self.parent_tab_label,
            issue_number,
            title,
            live_log,
        )

    def notify_run_done(self, merged: int, ready_pr: int, parked: int) -> None:
        if not self.enabled:
            return
        title = "issue-loop: finished" if parked == 0 else f"issue-loop: {parked} ticket(s) parked"
        body = f"merged={merged}, ready_pr={ready_pr}, parked={parked}"
        sound = "done" if parked == 0 else "request"
        _run_herdr(["notification", "show", title, "--body", body, "--sound", sound])
