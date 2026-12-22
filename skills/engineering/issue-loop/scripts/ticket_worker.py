#!/usr/bin/env python3
"""Single-ticket deterministic state machine, worktree management, and cold two-axis review."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from agent_runner import (
    build_implement_prompt,
    build_review_prompt,
    build_rework_prompt,
    format_handoff_comment,
    invoke_agent,
    parse_review_verdict,
)
from github_dag import (
    IssueNode,
    create_or_update_pr,
    ensure_issue_closed,
    fetch_issue_comments,
    run_cmd,
    squash_merge_pr,
    wait_for_ci,
)

__all__ = ["TicketOutcome", "WorkerConfig", "format_handoff_comment", "process_ticket"]


@dataclass(frozen=True)
class WorkerConfig:
    repo: str
    repo_root: Path
    default_branch: str
    runner: str
    model: str | None
    reviewer_model: str | None
    thinking: str | None
    reviewer_thinking: str | None
    verify_cmd: str | None
    max_rework: int
    max_rebase: int
    no_merge: bool
    ready_label: str
    human_label: str
    state_dir: Path
    run_id: str
    ci_timeout_s: int = 1800
    require_ci: bool = False
    agent_timeout_s: int = 1800


@dataclass
class TicketOutcome:
    issue_number: int
    status: str
    state: str
    branch: str = ""
    head_sha: str = ""
    pr_number: int | None = None
    pr_url: str = ""
    attempts: int = 0
    rebases: int = 0
    summary: str = ""
    blocking_reason: str = ""
    human_questions: list[str] = field(default_factory=list)
    lint_candidates: list[dict[str, str]] = field(default_factory=list)
    parked_at: str = ""


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def slugify(text: str, max_len: int = 36) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return (slug[:max_len].rstrip("-")) or "task"


def discover_repo_context(worktree: Path) -> dict[str, Any]:
    doc_names = (
        "AGENTS.md",
        "CLAUDE.md",
        "GLOSSARY.md",
        "STRATEGY.md",
        "CODING_STANDARDS.md",
        "CONTRIBUTING.md",
    )
    docs = [name for name in doc_names if (worktree / name).is_file()]
    verify_skills: list[str] = []
    for base in (".agents/skills", ".claude/skills", ".cursor/skills"):
        root = worktree / base
        if not root.is_dir():
            continue
        for skill_md in sorted(root.glob("verify-*/SKILL.md")):
            verify_skills.append(str(skill_md.relative_to(worktree)))

    detected_cmd = None
    if (worktree / "justfile").is_file() and shutil.which("just"):
        content = (worktree / "justfile").read_text(encoding="utf-8", errors="ignore")
        if re.search(r"(?m)^test\s*:", content):
            detected_cmd = "just test"
    elif (worktree / "Makefile").is_file():
        content = (worktree / "Makefile").read_text(encoding="utf-8", errors="ignore")
        if re.search(r"(?m)^test\s*:", content):
            detected_cmd = "make test"
    elif (worktree / "pyproject.toml").is_file() and shutil.which("pytest"):
        detected_cmd = "pytest"
    elif (worktree / "package.json").is_file():
        try:
            pkg = json.loads((worktree / "package.json").read_text(encoding="utf-8"))
            if isinstance(pkg.get("scripts"), dict) and "test" in pkg["scripts"]:
                detected_cmd = "npm test"
        except json.JSONDecodeError:
            pass

    return {"docs": docs, "verify_skills": verify_skills, "detected_cmd": detected_cmd}


def git_head_sha(worktree: Path) -> str:
    return run_cmd(["git", "rev-parse", "HEAD"], cwd=worktree).stdout.strip()


def git_commits_ahead(worktree: Path, base: str) -> int:
    proc = run_cmd(["git", "rev-list", "--count", f"origin/{base}..HEAD"], cwd=worktree, check=False)
    return int(proc.stdout.strip()) if proc.returncode == 0 and proc.stdout.strip().isdigit() else 0


def git_has_uncommitted(worktree: Path) -> bool:
    proc = run_cmd(["git", "status", "--porcelain"], cwd=worktree)
    return bool(proc.stdout.strip())


def _ff_from_origin(wt_dir: Path, branch: str) -> None:
    if git_has_uncommitted(wt_dir):
        return
    fetch = run_cmd(
        ["git", "fetch", "origin", f"+refs/heads/{branch}:refs/remotes/origin/{branch}"],
        cwd=wt_dir,
        check=False,
    )
    if fetch.returncode == 0:
        run_cmd(["git", "merge", "--ff-only", f"origin/{branch}"], cwd=wt_dir, check=False)


def push_branch(wt_dir: Path, branch: str) -> subprocess.CompletedProcess[str]:
    # _ff_from_origin refreshes the lease even when it cannot merge, so the lease
    # alone would let this push overwrite commits the branch never contained.
    return run_cmd(
        ["git", "push", "--force-with-lease", "--force-if-includes", "-u", "origin", branch],
        cwd=wt_dir,
        check=False,
    )


def prepare_worktree(cfg: WorkerConfig, issue: IssueNode, checkpoint: dict[str, Any] | None) -> tuple[Path, str, bool]:
    branch = (checkpoint or {}).get("branch") or f"issue-{issue.number}-{slugify(issue.title)}"
    wt_dir = cfg.state_dir / "worktrees" / f"issue-{issue.number}"
    wt_dir.parent.mkdir(parents=True, exist_ok=True)
    run_cmd(["git", "fetch", "origin", cfg.default_branch], cwd=cfg.repo_root, check=False)

    resumed_existing = False
    if wt_dir.is_dir() and (wt_dir / ".git").exists():
        _ff_from_origin(wt_dir, branch)
        resumed_existing = git_commits_ahead(wt_dir, cfg.default_branch) > 0
        return wt_dir, branch, resumed_existing

    branch_exists = (
        run_cmd(["git", "show-ref", "--verify", f"refs/heads/{branch}"], cwd=cfg.repo_root, check=False).returncode
        == 0
    )
    remote_exists = (
        run_cmd(
            ["git", "ls-remote", "--exit-code", "--heads", "origin", branch],
            cwd=cfg.repo_root,
            check=False,
        ).returncode
        == 0
    )
    if branch_exists:
        run_cmd(["git", "worktree", "add", str(wt_dir), branch], cwd=cfg.repo_root)
        _ff_from_origin(wt_dir, branch)
        resumed_existing = git_commits_ahead(wt_dir, cfg.default_branch) > 0
    elif remote_exists:
        run_cmd(["git", "fetch", "origin", f"{branch}:{branch}"], cwd=cfg.repo_root)
        run_cmd(["git", "worktree", "add", str(wt_dir), branch], cwd=cfg.repo_root)
        resumed_existing = git_commits_ahead(wt_dir, cfg.default_branch) > 0
    else:
        run_cmd(
            ["git", "worktree", "add", "-b", branch, str(wt_dir), f"origin/{cfg.default_branch}"],
            cwd=cfg.repo_root,
        )
    return wt_dir, branch, resumed_existing


def cleanup_worktree(cfg: WorkerConfig, wt_dir: Path, branch: str, delete_local_branch: bool) -> None:
    if wt_dir.exists():
        run_cmd(["git", "worktree", "remove", "--force", str(wt_dir)], cwd=cfg.repo_root, check=False)
    if delete_local_branch and branch:
        run_cmd(["git", "branch", "-D", branch], cwd=cfg.repo_root, check=False)


def check_trunk_collision(worktree: Path, base: str) -> tuple[bool, list[str]]:
    run_cmd(["git", "fetch", "origin", base], cwd=worktree)
    mb = run_cmd(["git", "merge-base", "HEAD", f"origin/{base}"], cwd=worktree).stdout.strip()
    trunk_sha = run_cmd(["git", "rev-parse", f"origin/{base}"], cwd=worktree).stdout.strip()
    if mb == trunk_sha:
        return False, []

    trunk_files = set(
        run_cmd(["git", "diff", "--name-only", f"{mb}..origin/{base}"], cwd=worktree).stdout.splitlines()
    )
    branch_files = set(
        run_cmd(["git", "diff", "--name-only", f"{mb}..HEAD"], cwd=worktree).stdout.splitlines()
    )
    reasons: list[str] = []
    overlap = sorted(trunk_files & branch_files)
    if overlap:
        reasons.append(f"overlapping files changed on {base}: {', '.join(overlap[:8])}")

    mt = run_cmd(
        ["git", "merge-tree", "--write-tree", f"origin/{base}", "HEAD"],
        cwd=worktree,
        check=False,
    )
    if mt.returncode == 1:
        reasons.append(f"merge conflict detected against origin/{base}")
    elif mt.returncode != 0:
        legacy = run_cmd(["git", "merge-tree", mb, f"origin/{base}", "HEAD"], cwd=worktree, check=False)
        if "<<<<<<<" in (legacy.stdout or ""):
            reasons.append(f"merge conflict detected against origin/{base}")
    return bool(reasons), reasons


def run_local_checks(worktree: Path, verify_cmd: str | None) -> tuple[bool, str]:
    if not verify_cmd:
        return True, "no deterministic verify command configured"
    proc = run_cmd(["sh", "-c", verify_cmd], cwd=worktree, check=False, timeout=900)
    tail = ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip()[-3000:]
    if proc.returncode == 0:
        return True, f"passed: {verify_cmd}"
    return False, f"failed ({proc.returncode}): {verify_cmd}\n{tail}"


def run_cold_review(
    cfg: WorkerConfig,
    worktree: Path,
    issue: IssueNode,
    repo_ctx: dict[str, Any],
    round_idx: int,
    view: Any = None,
) -> tuple[str, list[dict[str, Any]], list[str], list[dict[str, str]]]:
    std_prompt = build_review_prompt("standards", issue, repo_ctx, cfg.default_branch)
    spec_prompt = build_review_prompt("spec", issue, repo_ctx, cfg.default_branch)
    with ThreadPoolExecutor(max_workers=2) as pool:
        f_std = pool.submit(invoke_agent, cfg, worktree, f"review-standards-r{round_idx}", issue.number, std_prompt, True, view)
        f_spec = pool.submit(invoke_agent, cfg, worktree, f"review-spec-r{round_idx}", issue.number, spec_prompt, True, view)
        std = parse_review_verdict(*f_std.result())
        spec = parse_review_verdict(*f_spec.result())

    findings = [
        {"axis": "standards", **f} for f in std["blocking_findings"] if isinstance(f, dict)
    ] + [
        {"axis": "spec", **f} for f in spec["blocking_findings"] if isinstance(f, dict)
    ]
    questions = list(std["human_questions"]) + list(spec["human_questions"])
    lint_cands = [
        {
            "category": str(c.get("category") or "general"),
            "suggested_rule": str(c.get("suggested_rule") or ""),
            "issue": str(issue.number),
        }
        for c in (std["lint_candidates"] + spec["lint_candidates"])
        if isinstance(c, dict) and c.get("suggested_rule")
    ]
    if std["verdict"] == "NEEDS_HUMAN" or spec["verdict"] == "NEEDS_HUMAN":
        return "NEEDS_HUMAN", findings, questions, lint_cands
    if std["verdict"] == "REWORK" or spec["verdict"] == "REWORK" or findings:
        return "REWORK", findings, questions, lint_cands
    return "PASS", [], [], lint_cands


def _park(
    outcome: TicketOutcome,
    status: str,
    reason: str,
    on_checkpoint: Callable[[TicketOutcome], None],
    view: Any = None,
    questions: list[str] | None = None,
) -> TicketOutcome:
    outcome.status = status
    outcome.parked_at = utc_now()
    outcome.blocking_reason = reason
    if questions:
        outcome.human_questions = questions
    on_checkpoint(outcome)
    if view is not None:
        view.finish(status, reason)
    return outcome


def _run_rework(
    cfg: WorkerConfig,
    wt_dir: Path,
    issue: IssueNode,
    repo_ctx: dict[str, Any],
    outcome: TicketOutcome,
    stage: str,
    phase: str,
    label: str,
    feedback: str,
    attempt: int,
    on_checkpoint: Callable[[TicketOutcome], None],
    view: Any,
) -> TicketOutcome | None:
    before_sha = git_head_sha(wt_dir)
    outcome.state = "REWORK"
    on_checkpoint(outcome)
    if view is not None:
        view.log_phase("REWORK", label)
    prompt = build_rework_prompt(issue, repo_ctx, stage, feedback, attempt)
    rc, out = invoke_agent(cfg, wt_dir, phase, issue.number, prompt, view=view)
    after_sha = git_head_sha(wt_dir)
    if "NEEDS_HUMAN" in out and after_sha == before_sha:
        return _park(outcome, "NEEDS_HUMAN", f"Rework ({stage}) requested human decision.", on_checkpoint, view, [out.strip()[-1200:]])
    if git_has_uncommitted(wt_dir):
        return _park(outcome, "FAILED", f"Rework ({stage}) left uncommitted changes in worktree.", on_checkpoint, view)
    if rc != 0 and after_sha == before_sha:
        return _park(outcome, "FAILED", f"Rework ({stage}) exited {rc} without creating a commit.", on_checkpoint, view)
    outcome.head_sha = after_sha
    return None


def process_ticket(
    issue: IssueNode,
    cfg: WorkerConfig,
    checkpoint: dict[str, Any] | None,
    merge_lock: threading.Lock,
    on_checkpoint: Callable[[TicketOutcome], None],
    view: Any = None,
) -> TicketOutcome:
    active_resume = (checkpoint or {}).get("status") == "RUNNING"
    outcome = TicketOutcome(
        issue_number=issue.number,
        status="RUNNING",
        state="PREPARE_WORKTREE",
        attempts=int((checkpoint or {}).get("attempts") or 0) if active_resume else 0,
        rebases=int((checkpoint or {}).get("rebases") or 0) if active_resume else 0,
        pr_number=(checkpoint or {}).get("pr_number"),
        pr_url=str((checkpoint or {}).get("pr_url") or ""),
    )

    def enter(state: str, detail: str = "") -> None:
        outcome.state = state
        on_checkpoint(outcome)
        if view is not None:
            view.log_phase(state, detail)

    wt_dir, branch, resumed_existing = prepare_worktree(cfg, issue, checkpoint)
    outcome.branch = branch
    outcome.head_sha = git_head_sha(wt_dir)
    on_checkpoint(outcome)
    if view is not None:
        view.open(wt_dir)

    repo_ctx = discover_repo_context(wt_dir)
    verify_cmd = cfg.verify_cmd if cfg.verify_cmd is not None else repo_ctx["detected_cmd"]
    parked_since = str((checkpoint or {}).get("parked_at") or "") or None
    human_comments = fetch_issue_comments(cfg.repo, issue.number, since=parked_since)

    if resumed_existing and human_comments:
        feedback = "\n\n".join(f"@{c['author']}: {c['body']}" for c in human_comments)
        parked = _run_rework(cfg, wt_dir, issue, repo_ctx, outcome, "HUMAN_RESUME", "resume-rework", "resuming with new human comments", feedback, 0, on_checkpoint, view)
        if parked is not None:
            return parked
    elif not resumed_existing:
        enter("IMPLEMENT", f"runner={cfg.runner}")
        rc, out = invoke_agent(cfg, wt_dir, "implement", issue.number, build_implement_prompt(issue, repo_ctx, human_comments), view=view)
        if "NEEDS_HUMAN" in out and git_commits_ahead(wt_dir, cfg.default_branch) == 0:
            return _park(outcome, "NEEDS_HUMAN", "Implementer requested human decision before committing.", on_checkpoint, view, [out.strip()[-1200:]])
        if rc != 0 and git_commits_ahead(wt_dir, cfg.default_branch) == 0:
            return _park(outcome, "FAILED", f"Implementer exited {rc} with no commits.", on_checkpoint, view)

    if git_has_uncommitted(wt_dir) or git_commits_ahead(wt_dir, cfg.default_branch) == 0:
        return _park(outcome, "FAILED", "Worktree has uncommitted files or zero commits ahead of base.", on_checkpoint, view)

    while True:
        outcome.head_sha = git_head_sha(wt_dir)
        enter("LOCAL_CHECKS", verify_cmd or "none")
        ok, check_detail = run_local_checks(wt_dir, verify_cmd)
        if view is not None:
            view.stream_line("checks", check_detail[:500])
        if not ok:
            if outcome.attempts >= cfg.max_rework:
                return _park(outcome, "FAILED", check_detail, on_checkpoint, view)
            outcome.attempts += 1
            parked = _run_rework(cfg, wt_dir, issue, repo_ctx, outcome, "LOCAL_CHECKS", f"rework-checks-{outcome.attempts}", f"checks attempt {outcome.attempts}/{cfg.max_rework}", check_detail, outcome.attempts, on_checkpoint, view)
            if parked is not None:
                return parked
            continue

        enter("COLD_REVIEW", "Standards + Spec parallel")
        verdict, findings, questions, lint_cands = run_cold_review(cfg, wt_dir, issue, repo_ctx, outcome.attempts + 1, view=view)
        outcome.lint_candidates.extend(lint_cands)
        if verdict == "NEEDS_HUMAN":
            return _park(outcome, "NEEDS_HUMAN", "Cold review escalated a human decision.", on_checkpoint, view, questions or [json.dumps(findings, indent=2)])
        if verdict == "REWORK":
            if outcome.attempts >= cfg.max_rework:
                return _park(outcome, "FAILED", f"Review findings unresolved after {cfg.max_rework} attempts:\n{json.dumps(findings, indent=2)}", on_checkpoint, view)
            outcome.attempts += 1
            parked = _run_rework(cfg, wt_dir, issue, repo_ctx, outcome, "COLD_REVIEW", f"rework-review-{outcome.attempts}", f"review attempt {outcome.attempts}/{cfg.max_rework}", json.dumps(findings, indent=2), outcome.attempts, on_checkpoint, view)
            if parked is not None:
                return parked
            continue

        outcome.head_sha = git_head_sha(wt_dir)
        enter("PUSH_AND_PR", branch)
        push = push_branch(wt_dir, branch)
        if push.returncode != 0:
            return _park(outcome, "FAILED", f"git push failed: {(push.stderr or push.stdout).strip()}", on_checkpoint, view)

        pr_body = (
            f"Closes #{issue.number}\n\n"
            f"## Verification\n- Local checks: {check_detail}\n"
            f"- Two-axis cold review (`Standards` + `Spec`): PASS\n"
        )
        pr = create_or_update_pr(cfg.repo, branch, cfg.default_branch, issue.title, pr_body, wt_dir)
        outcome.pr_number = int(pr["number"])
        outcome.pr_url = str(pr["url"])

        enter("WAIT_CI", outcome.pr_url)
        ci_status, ci_detail = wait_for_ci(cfg.repo, outcome.pr_number, outcome.head_sha, timeout_s=cfg.ci_timeout_s, require_ci=cfg.require_ci)
        if ci_status != "GREEN":
            if ci_status == "FAILED" and outcome.attempts < cfg.max_rework:
                outcome.attempts += 1
                parked = _run_rework(cfg, wt_dir, issue, repo_ctx, outcome, "WAIT_CI", f"rework-ci-{outcome.attempts}", f"ci attempt {outcome.attempts}/{cfg.max_rework}", ci_detail, outcome.attempts, on_checkpoint, view)
                if parked is not None:
                    return parked
                continue
            return _park(outcome, "FAILED", ci_detail, on_checkpoint, view)

        with merge_lock:
            enter("REBASE_CHECK", cfg.default_branch)
            needs_rebase, reasons = check_trunk_collision(wt_dir, cfg.default_branch)
            if needs_rebase:
                if outcome.rebases >= cfg.max_rebase:
                    return _park(outcome, "FAILED", f"Rebase limit ({cfg.max_rebase}) exceeded: {'; '.join(reasons)}", on_checkpoint, view)
                outcome.rebases += 1
                enter("REBASE_AND_RETEST", "; ".join(reasons))
                rb = run_cmd(["git", "rebase", f"origin/{cfg.default_branch}"], cwd=wt_dir, check=False)
                if rb.returncode != 0:
                    run_cmd(["git", "rebase", "--abort"], cwd=wt_dir, check=False)
                    return _park(outcome, "FAILED", f"Rebase conflict onto origin/{cfg.default_branch}: {(rb.stderr or rb.stdout).strip()}", on_checkpoint, view)
                continue

            if cfg.no_merge:
                outcome.status, outcome.state = "READY_PR", "CLEANUP"
                outcome.summary = f"PR #{outcome.pr_number} ready for human merge"
                cleanup_worktree(cfg, wt_dir, branch, delete_local_branch=False)
                on_checkpoint(outcome)
                if view is not None:
                    view.finish("READY_PR", outcome.pr_url)
                return outcome

            enter("MERGE", outcome.pr_url)
            merged, merge_detail = squash_merge_pr(cfg.repo, outcome.pr_number, outcome.head_sha, cfg.default_branch)
            if not merged:
                return _park(outcome, "FAILED", merge_detail, on_checkpoint, view)
            close_error = ensure_issue_closed(cfg.repo, issue.number, outcome.pr_url)
            cleanup_worktree(cfg, wt_dir, branch, delete_local_branch=True)
            if close_error:
                return _park(outcome, "FAILED", f"PR merged; close this issue by hand, do not retry: {close_error}", on_checkpoint, view)
            outcome.status, outcome.state, outcome.summary = "MERGED", "CLEANUP", merge_detail
            on_checkpoint(outcome)
            if view is not None:
                view.finish("MERGED", merge_detail)
            return outcome
