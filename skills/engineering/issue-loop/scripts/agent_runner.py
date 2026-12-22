#!/usr/bin/env python3
"""CLI runner adapters, prompt builders, review JSON parser, and handoff comment formatter."""

from __future__ import annotations

import json
import os
import re
import shlex
import signal
import subprocess
import threading
from pathlib import Path
from typing import Any

from github_dag import IssueNode

JSON_BLOCK_RE = re.compile(r"```json\s*(\{.*?\})\s*```", re.DOTALL)
FOWLER_SMELL_BASELINE = (
    "Mysterious Name, Duplicated Code, Feature Envy, Data Clumps, Primitive Obsession, "
    "Repeated Switches, Shotgun Surgery, Divergent Change, Speculative Generality, "
    "Message Chains, Middle Man, Refused Bequest."
)
MINIMALISM_CONTRACT = (
    "Minimalism and codebase discipline (mandatory):\n"
    "- Implement the smallest clean change that satisfies the ticket; no speculative abstractions.\n"
    "- Eliminate duplicated logic; reuse existing helpers or extract one focused helper.\n"
    "- Keep file and folder boundaries cohesive; place code where similar responsibilities live.\n"
    "- Write behavior tests against observable interfaces; never assert on source text via grep/regex.\n"
    "- Never disable, skip, or weaken lint rules, hooks, or tests to get green.\n"
    "- Do not modify files unrelated to this ticket."
)


def build_runner_cmd(
    runner: str,
    prompt_text: str,
    prompt_file: Path,
    model: str | None,
    thinking: str | None,
    readonly: bool,
) -> tuple[list[str], str | None]:
    if runner == "pi":
        cmd = ["pi", "-p", "--no-session"]
        if model:
            cmd.extend(["--model", model])
        if thinking:
            cmd.extend(["--thinking", thinking])
        if readonly:
            cmd.extend(["--exclude-tools", "edit,write"])
        cmd.extend([f"@{prompt_file}", "Follow every instruction in the attached prompt file."])
        return cmd, None

    if runner == "claude":
        cmd = ["claude", "-p", "--no-session-persistence", "--dangerously-skip-permissions"]
        if model:
            cmd.extend(["--model", model])
        if thinking:
            cmd.extend(["--effort", thinking])
        return cmd, prompt_text

    if runner == "codex":
        cmd = ["codex", "exec", "-s", "read-only" if readonly else "workspace-write"]
        if model:
            cmd.extend(["-m", model])
        cmd.append("-")
        return cmd, prompt_text

    if runner == "opencode":
        cmd = ["opencode", "run"]
        if model:
            cmd.extend(["--model", model])
        cmd.append(prompt_text)
        return cmd, None

    raise ValueError(f"Unsupported runner: {runner} (expected pi, claude, codex, or opencode)")


def invoke_agent(
    cfg: Any,
    worktree: Path,
    phase: str,
    issue_number: int,
    prompt: str,
    readonly: bool = False,
    view: Any = None,
) -> tuple[int, str]:
    log_dir = cfg.state_dir / "runs" / cfg.run_id / f"issue-{issue_number}"
    log_dir.mkdir(parents=True, exist_ok=True)
    prompt_file = log_dir / f"{phase}.prompt.md"
    prompt_file.write_text(prompt, encoding="utf-8")

    model = cfg.reviewer_model or cfg.model if readonly else cfg.model
    thinking = cfg.reviewer_thinking or cfg.thinking if readonly else cfg.thinking
    cmd, stdin_text = build_runner_cmd(cfg.runner, prompt, prompt_file, model, thinking, readonly)

    proc = subprocess.Popen(
        cmd,
        cwd=str(worktree),
        stdin=subprocess.PIPE if stdin_text is not None else subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        start_new_session=True,
    )
    if stdin_text is not None and proc.stdin is not None:
        def _feed_stdin() -> None:
            assert proc.stdin is not None
            try:
                proc.stdin.write(stdin_text)
            except (BrokenPipeError, OSError, ValueError):
                pass
            finally:
                try:
                    proc.stdin.close()
                except OSError:
                    pass

        threading.Thread(target=_feed_stdin, daemon=True).start()

    timed_out = threading.Event()

    def _kill_proc() -> None:
        if hasattr(os, "killpg"):
            try:
                os.killpg(proc.pid, signal.SIGKILL)
                return
            except OSError:
                pass
        try:
            proc.kill()
        except OSError:
            pass

    def _on_timeout() -> None:
        timed_out.set()
        _kill_proc()

    watchdog = threading.Timer(cfg.agent_timeout_s, _on_timeout)
    watchdog.daemon = True
    watchdog.start()

    chunks: list[str] = []
    log_path = log_dir / f"{phase}.log"
    try:
        with log_path.open("w", encoding="utf-8") as log_fh:
            assert proc.stdout is not None
            for line in proc.stdout:
                chunks.append(line)
                log_fh.write(line)
                log_fh.flush()
                if view is not None:
                    view.stream_line(phase, line.rstrip("\n"))
        try:
            rc = proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            timed_out.set()
            _kill_proc()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                pass
            rc = 124
    finally:
        watchdog.cancel()

    if timed_out.is_set():
        msg = f"\n[issue-loop] {phase} timed out after {cfg.agent_timeout_s}s\n"
        chunks.append(msg)
        with log_path.open("a", encoding="utf-8") as log_fh:
            log_fh.write(msg)
        if view is not None:
            view.stream_line(phase, msg.strip())
        return 124, "".join(chunks)
    return rc, "".join(chunks)


def parse_review_verdict(exit_code: int, raw_output: str) -> dict[str, Any]:
    matches = JSON_BLOCK_RE.findall(raw_output)
    candidates = list(reversed(matches))
    stripped = raw_output.strip()
    if stripped.startswith("{") and stripped.endswith("}"):
        candidates.append(stripped)
    for chunk in candidates:
        try:
            data = json.loads(chunk)
        except json.JSONDecodeError:
            continue
        if isinstance(data, dict) and data.get("verdict") in {"PASS", "REWORK", "NEEDS_HUMAN"}:
            if exit_code != 0 and data["verdict"] == "PASS":
                break
            return {
                "verdict": data["verdict"],
                "blocking_findings": list(data.get("blocking_findings") or []),
                "human_questions": list(data.get("human_questions") or []),
                "lint_candidates": list(data.get("lint_candidates") or []),
                "summary": str(data.get("summary") or ""),
            }
    if exit_code != 0:
        rule = "review-incomplete"
        detail = f"Reviewer exited {exit_code} before finishing. This finding needs no code change; the review runs again."
    else:
        rule = "review-format"
        detail = "Reviewer did not return a valid JSON verdict block."
    return {
        "verdict": "REWORK",
        "blocking_findings": [{"file": "", "rule": rule, "detail": detail}],
        "human_questions": [],
        "lint_candidates": [],
        "summary": detail,
    }


def build_implement_prompt(
    issue: IssueNode,
    repo_ctx: dict[str, Any],
    human_comments: list[dict[str, str]],
) -> str:
    docs = ", ".join(repo_ctx["docs"]) or "(none found)"
    skills = ", ".join(repo_ctx["verify_skills"]) or "(none found)"
    comments_block = ""
    if human_comments:
        lines = [f"- @{c['author']} ({c['created_at']}):\n{c['body']}" for c in human_comments]
        comments_block = "\n## Recent human comments\n" + "\n\n".join(lines) + "\n"
    return (
        f"Implement GitHub issue #{issue.number}: {issue.title}\n"
        f"URL: {issue.url}\n\n"
        f"## Mandatory repository context (read first)\n"
        f"- Docs: {docs}\n"
        f"- Project verification skills: {skills}\n\n"
        f"## Ticket body\n{issue.body}\n"
        f"{comments_block}\n"
        f"## Rules\n{MINIMALISM_CONTRACT}\n\n"
        f"## Completion requirements\n"
        f"1. Read the listed repo docs and any matching project verification skill before coding.\n"
        f"2. Implement only what issue #{issue.number} requires. If the contract blocks the goal or a "
        f"product decision is missing, do NOT guess; exit without committing and state NEEDS_HUMAN.\n"
        f"3. Run the repo's verification checks and tests until green.\n"
        f"4. Commit all changes cleanly to the current branch (never push or merge; the orchestrator handles that).\n"
    )


def build_review_prompt(
    axis: str,
    issue: IssueNode,
    repo_ctx: dict[str, Any],
    base: str,
) -> str:
    docs = ", ".join(repo_ctx["docs"]) or "(none found)"
    if axis == "standards":
        focus = (
            f"Axis: STANDARDS (read-only cold review).\n"
            f"Read repo docs ({docs}) and inspect `git diff origin/{base}...HEAD`.\n"
            f"Check:\n"
            f"1. Violations of documented repo standards (hard blockers).\n"
            f"2. Minimalism, duplication, and file/folder organization.\n"
            f"3. Fowler smell baseline (repo standards override baseline): {FOWLER_SMELL_BASELINE}\n"
            f"4. Behavior-test discipline (reject tests that only grep/regex implementation source).\n"
            f"Also record any recurring or mechanical rule worth encoding as a deterministic lint/test in `lint_candidates`.\n"
        )
    else:
        focus = (
            f"Axis: SPEC (read-only cold review).\n"
            f"Inspect `git diff origin/{base}...HEAD` and `git log origin/{base}..HEAD --oneline` "
            f"against issue #{issue.number} below.\n"
            f"Check:\n"
            f"1. Every acceptance criterion, interface symbol, and constraint in the ticket is implemented.\n"
            f"2. Zero unrequested scope creep or unrelated file edits.\n"
            f"3. If a requirement contradicts the contract or needs a human product decision, return NEEDS_HUMAN.\n\n"
            f"## Ticket #{issue.number}: {issue.title}\n{issue.body}\n"
        )
    return (
        f"{focus}\n"
        f"Do NOT modify any files. End your response with one fenced ```json block matching:\n"
        f"```json\n"
        f'{{\n'
        f'  "verdict": "PASS" | "REWORK" | "NEEDS_HUMAN",\n'
        f'  "summary": "one-line summary",\n'
        f'  "blocking_findings": [{{"file": "path", "rule": "name", "detail": "exact issue and fix"}}],\n'
        f'  "human_questions": ["exact question if NEEDS_HUMAN"],\n'
        f'  "lint_candidates": [{{"category": "short-slug", "suggested_rule": "deterministic check to add to repo"}}]\n'
        f'}}\n'
        f"```\n"
    )


def build_rework_prompt(
    issue: IssueNode,
    repo_ctx: dict[str, Any],
    failure_kind: str,
    feedback: str,
    attempt: int,
) -> str:
    docs = ", ".join(repo_ctx["docs"]) or "(none found)"
    return (
        f"Fix round #{attempt} for issue #{issue.number}: {issue.title}\n"
        f"Repo docs: {docs}\n"
        f"Failure stage: {failure_kind}\n\n"
        f"## Exact findings / feedback to resolve\n{feedback}\n\n"
        f"## Rules\n{MINIMALISM_CONTRACT}\n\n"
        f"Fix only the listed items (plus any direct fallout), verify locally, and commit on the current branch.\n"
        f"If resolving this requires a human product decision or contract change, do NOT commit and state NEEDS_HUMAN.\n"
    )


def format_handoff_comment(outcome: Any, cfg: Any) -> str:
    loop_script = shlex.quote(str(Path(__file__).resolve().parent / "issue_loop.py"))
    resume_cmd = (
        f"python3 {loop_script} "
        f"--repo {shlex.quote(cfg.repo)} --resume --retry {outcome.issue_number}"
    )
    questions = "\n".join(f"- {q}" for q in outcome.human_questions) or f"- {outcome.blocking_reason}"
    pr_line = outcome.pr_url or "(not opened yet)"
    return (
        "<!-- issue-loop:parked -->\n"
        f"### `issue-loop` paused at `{outcome.state}` (`{outcome.status}`)\n\n"
        f"- **Branch:** `{outcome.branch}`\n"
        f"- **HEAD SHA:** `{outcome.head_sha or 'none'}`\n"
        f"- **PR:** {pr_line}\n"
        f"- **Attempts:** rework={outcome.attempts}/{cfg.max_rework}, rebase={outcome.rebases}/{cfg.max_rebase}\n\n"
        f"#### What needs your decision or fix\n{questions}\n\n"
        f"#### How to resume from this checkpoint\n"
        f"1. Reply in a comment on this issue with your decision (or push a fix commit to `{outcome.branch}`).\n"
        f"2. Swap labels: remove `{cfg.human_label}` and re-add `{cfg.ready_label}`.\n"
        f"3. Resume from checkpoint:\n```bash\n{resume_cmd}\n```\n"
    )
