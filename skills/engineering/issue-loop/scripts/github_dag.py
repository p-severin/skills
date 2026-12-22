#!/usr/bin/env python3
"""GitHub issue DAG fetcher, deterministic wave planner, and PR/comment operations."""

from __future__ import annotations

import json
import re
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

BLOCKED_SECTION_RE = re.compile(
    r"(?im)^(?:#{1,6}\s*blocked\s+by\b|\*\*blocked\s+by:?\*\*|blocked\s+by:)(.*?)(?=^#{1,6}\s|\Z)",
    re.DOTALL,
)
ISSUE_REF_RE = re.compile(r"(?:[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)?#(\d+)|/issues/(\d+)\b")
TASK_LIST_REF_RE = re.compile(r"(?m)^\s*-\s*\[[ xX]\]\s+.*?#(\d+)")
NOT_FOUND_RE = re.compile(
    r"\b(?:HTTP\s+(?:404|410)|404\s+Not\s+Found|410\s+Gone)\b|\"status\"\s*:\s*\"?(?:404|410)\b",
    re.IGNORECASE,
)
DEFAULT_EXCLUDE_LABELS = (
    "wayfinder:map",
    "ready-for-human",
    "needs-info",
    "needs-human",
    "wontfix",
)


@dataclass(frozen=True)
class IssueNode:
    number: int
    title: str
    body: str
    state: str
    labels: tuple[str, ...]
    url: str
    updated_at: str
    blockers: tuple[int, ...]


@dataclass(frozen=True)
class WavePlan:
    waves: tuple[tuple[int, ...], ...]
    frontier: tuple[int, ...]
    blocked: dict[int, tuple[int, ...]]
    excluded: dict[int, str]
    cycles: tuple[tuple[int, ...], ...]


def run_cmd(
    cmd: list[str],
    cwd: Path | None = None,
    input_text: str | None = None,
    check: bool = True,
    timeout: int | None = None,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd is not None else None,
        input=input_text,
        text=True,
        capture_output=True,
        check=check,
        timeout=timeout,
    )


def resolve_repo(repo_arg: str | None, cwd: Path) -> str:
    if repo_arg:
        return repo_arg
    proc = run_cmd(
        ["gh", "repo", "view", "--json", "nameWithOwner", "-q", ".nameWithOwner"],
        cwd=cwd,
    )
    repo = proc.stdout.strip()
    if not repo:
        raise RuntimeError("Could not resolve GitHub repository; pass --repo owner/name")
    return repo


def resolve_default_branch(repo: str, cwd: Path) -> str:
    proc = run_cmd(
        ["gh", "repo", "view", repo, "--json", "defaultBranchRef", "-q", ".defaultBranchRef.name"],
        cwd=cwd,
        check=False,
    )
    branch = proc.stdout.strip()
    if proc.returncode == 0 and branch:
        return branch
    ref = run_cmd(
        ["git", "symbolic-ref", "--short", "refs/remotes/origin/HEAD"],
        cwd=cwd,
        check=False,
    )
    if ref.returncode == 0 and "/" in ref.stdout.strip():
        return ref.stdout.strip().split("/", 1)[1]
    return "main"


def parse_blocked_by_text(body: str) -> list[int]:
    if not body:
        return []
    found: list[int] = []
    seen: set[int] = set()
    for match in BLOCKED_SECTION_RE.finditer(body):
        section = match.group(1)
        if re.search(r"\bnone\b", section, re.IGNORECASE) and not ISSUE_REF_RE.search(section):
            continue
        for ref in ISSUE_REF_RE.finditer(section):
            num = int(ref.group(1) or ref.group(2))
            if num not in seen:
                seen.add(num)
                found.append(num)
    return found


def gh_api_json(endpoint: str, paginate: bool = False, allow_not_found: bool = False) -> Any:
    cmd = ["gh", "api", endpoint]
    if paginate:
        cmd.extend(["--paginate", "--slurp"])
    proc = run_cmd(cmd, check=False)
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()
        if allow_not_found and NOT_FOUND_RE.search(detail):
            return None
        raise RuntimeError(f"gh api {endpoint} failed (exit {proc.returncode}): {detail}")
    raw = proc.stdout.strip()
    if not raw:
        return [] if paginate else None
    parsed = json.loads(raw)
    if paginate and isinstance(parsed, list):
        flat: list[Any] = []
        for page in parsed:
            if isinstance(page, list):
                flat.extend(page)
            elif page is not None:
                flat.append(page)
        return flat
    return parsed


def fetch_sub_issue_numbers(repo: str, parent: int) -> list[int]:
    data = gh_api_json(
        f"repos/{repo}/issues/{parent}/sub_issues?per_page=100",
        paginate=True,
        allow_not_found=True,
    )
    if isinstance(data, list) and data:
        return [int(item["number"]) for item in data if isinstance(item, dict) and "number" in item]
    parent_issue = gh_api_json(f"repos/{repo}/issues/{parent}", allow_not_found=True)
    if not isinstance(parent_issue, dict):
        return []
    body = parent_issue.get("body") or ""
    return [int(m.group(1)) for m in TASK_LIST_REF_RE.finditer(body)]


def fetch_native_blockers(repo: str, number: int) -> list[int]:
    data = gh_api_json(
        f"repos/{repo}/issues/{number}/dependencies/blocked_by?per_page=100",
        paginate=True,
        allow_not_found=True,
    )
    if not isinstance(data, list):
        return []
    return [int(item["number"]) for item in data if isinstance(item, dict) and "number" in item]


def fetch_issue_dict(repo: str, number: int) -> dict[str, Any] | None:
    data = gh_api_json(f"repos/{repo}/issues/{number}", allow_not_found=True)
    if isinstance(data, dict) and "number" in data and "pull_request" not in data:
        return data
    return None


def fetch_graph(
    repo: str,
    parent: int | None = None,
    issue_numbers: list[int] | None = None,
) -> tuple[dict[int, IssueNode], set[int]]:
    raw_issues: dict[int, dict[str, Any]] = {}
    if issue_numbers:
        scope_nums = list(dict.fromkeys(issue_numbers))
    elif parent is not None:
        scope_nums = fetch_sub_issue_numbers(repo, parent)
    else:
        all_open = gh_api_json(f"repos/{repo}/issues?state=open&per_page=100", paginate=True) or []
        scope_nums = []
        for item in all_open:
            if isinstance(item, dict) and "pull_request" not in item:
                num = int(item["number"])
                raw_issues[num] = item
                scope_nums.append(num)

    for num in scope_nums:
        if num not in raw_issues:
            item = fetch_issue_dict(repo, num)
            if item is not None:
                raw_issues[num] = item

    nodes: dict[int, IssueNode] = {}
    closed_numbers: set[int] = set()
    blocker_refs: set[int] = set()

    for num in scope_nums:
        item = raw_issues.get(num)
        if item is None:
            continue
        state = str(item.get("state", "open")).lower()
        if state == "closed":
            closed_numbers.add(num)
        labels = tuple(
            str(lbl["name"]) for lbl in item.get("labels", []) if isinstance(lbl, dict) and "name" in lbl
        )
        body = str(item.get("body") or "")
        native = fetch_native_blockers(repo, num) if state == "open" else []
        fallback = parse_blocked_by_text(body) if not native and state == "open" else []
        blockers = tuple(dict.fromkeys(b for b in (native or fallback) if b != num))
        blocker_refs.update(blockers)
        nodes[num] = IssueNode(
            number=num,
            title=str(item.get("title") or ""),
            body=body,
            state=state,
            labels=labels,
            url=str(item.get("html_url") or ""),
            updated_at=str(item.get("updated_at") or ""),
            blockers=blockers,
        )

    for ref in sorted(blocker_refs):
        if ref in nodes or ref in closed_numbers:
            continue
        item = fetch_issue_dict(repo, ref)
        if item is not None and str(item.get("state", "open")).lower() == "closed":
            closed_numbers.add(ref)

    return nodes, closed_numbers


def _find_cycles(edges: dict[int, set[int]]) -> list[tuple[int, ...]]:
    state: dict[int, int] = {}
    stack: list[int] = []
    cycles: list[tuple[int, ...]] = []
    seen_sets: set[frozenset[int]] = set()

    def dfs(node: int) -> None:
        state[node] = 1
        stack.append(node)
        for nxt in sorted(edges.get(node, ())):
            if nxt not in edges:
                continue
            st = state.get(nxt, 0)
            if st == 1:
                idx = stack.index(nxt)
                cyc = tuple(stack[idx:])
                key = frozenset(cyc)
                if key not in seen_sets:
                    seen_sets.add(key)
                    cycles.append(cyc)
            elif st == 0:
                dfs(nxt)
        stack.pop()
        state[node] = 2

    for node in sorted(edges):
        if state.get(node, 0) == 0:
            dfs(node)
    return cycles


def build_wave_plan(
    nodes: dict[int, IssueNode],
    closed_numbers: set[int],
    ready_label: str = "ready-for-agent",
    exclude_labels: tuple[str, ...] = DEFAULT_EXCLUDE_LABELS,
    parked: set[int] | None = None,
    force_include: set[int] | None = None,
) -> WavePlan:
    parked = parked or set()
    forced = force_include or set()
    excluded: dict[int, str] = {}
    eligible: dict[int, set[int]] = {}

    for num in sorted(nodes):
        node = nodes[num]
        if node.state == "closed" or num in closed_numbers:
            continue
        if num not in forced:
            if num in parked:
                excluded[num] = "parked (waiting for human or retry)"
                continue
            hit_excl = [lbl for lbl in exclude_labels if lbl in node.labels]
            if hit_excl:
                excluded[num] = f"excluded label: {', '.join(hit_excl)}"
                continue
            if ready_label and ready_label not in node.labels:
                excluded[num] = f"missing label: {ready_label}"
                continue
        open_blockers = {b for b in node.blockers if b not in closed_numbers}
        eligible[num] = open_blockers

    simulated_closed = set(closed_numbers)
    remaining = {num: set(blks) for num, blks in eligible.items()}
    waves: list[tuple[int, ...]] = []

    while remaining:
        ready = tuple(
            sorted(num for num, blks in remaining.items() if not (blks - simulated_closed))
        )
        if not ready:
            break
        waves.append(ready)
        for num in ready:
            remaining.pop(num)
            simulated_closed.add(num)

    cycles = tuple(_find_cycles({n: (blks & set(remaining)) for n, blks in remaining.items()}))
    cycle_nodes = {n for cyc in cycles for n in cyc}
    blocked = {
        num: tuple(sorted(blks - simulated_closed))
        for num, blks in sorted(remaining.items())
        if num not in cycle_nodes
    }
    frontier = waves[0] if waves else ()
    return WavePlan(
        waves=tuple(waves),
        frontier=frontier,
        blocked=blocked,
        excluded=excluded,
        cycles=cycles,
    )


def fetch_issue_comments(repo: str, number: int, since: str | None = None) -> list[dict[str, str]]:
    endpoint = f"repos/{repo}/issues/{number}/comments?per_page=100"
    if since:
        endpoint += f"&since={since}"
    data = gh_api_json(endpoint, paginate=True) or []
    result: list[dict[str, str]] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        body = str(item.get("body") or "")
        if "<!-- issue-loop:parked -->" in body:
            continue
        user = item.get("user") or {}
        result.append(
            {
                "author": str(user.get("login") or "unknown"),
                "created_at": str(item.get("created_at") or ""),
                "body": body,
            }
        )
    return result


def find_open_pr(repo: str, branch: str) -> dict[str, Any] | None:
    proc = run_cmd(
        [
            "gh",
            "pr",
            "list",
            "--repo",
            repo,
            "--head",
            branch,
            "--state",
            "open",
            "--json",
            "number,url,headRefOid,baseRefName",
        ],
        check=False,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        return None
    items = json.loads(proc.stdout)
    return items[0] if items else None


def create_or_update_pr(
    repo: str,
    branch: str,
    base: str,
    title: str,
    body: str,
    cwd: Path,
) -> dict[str, Any]:
    existing = find_open_pr(repo, branch)
    if existing:
        run_cmd(
            ["gh", "pr", "edit", str(existing["number"]), "--repo", repo, "--title", title, "--body", body],
            cwd=cwd,
        )
        return existing
    proc = run_cmd(
        [
            "gh",
            "pr",
            "create",
            "--repo",
            repo,
            "--base",
            base,
            "--head",
            branch,
            "--title",
            title,
            "--body",
            body,
        ],
        cwd=cwd,
    )
    pr = find_open_pr(repo, branch)
    if pr is None:
        raise RuntimeError(f"PR created ({proc.stdout.strip()}) but could not be read back")
    return pr


def _pr_field(repo: str, pr_number: int, field: str) -> str:
    proc = run_cmd(["gh", "pr", "view", str(pr_number), "--repo", repo, "--json", field], check=False)
    if proc.returncode != 0 or not proc.stdout.strip():
        raise RuntimeError((proc.stderr or proc.stdout or f"gh pr view exit {proc.returncode}").strip())
    return str(json.loads(proc.stdout).get(field) or "")


def _commit_checks(repo: str, head_sha: str) -> list[tuple[str, str]]:
    runs_raw = gh_api_json(f"repos/{repo}/commits/{head_sha}/check-runs?per_page=100", paginate=True)
    pages = runs_raw if isinstance(runs_raw, list) else ([runs_raw] if isinstance(runs_raw, dict) else [])
    entries: list[tuple[str, str]] = []
    for page in pages:
        for cr in (page.get("check_runs") or []) if isinstance(page, dict) else []:
            st, conc = str(cr.get("status") or "").lower(), str(cr.get("conclusion") or "").lower()
            bucket = "pending" if st != "completed" else ("pass" if conc in {"success", "neutral", "skipped"} else "fail")
            entries.append((str(cr.get("name") or "check"), bucket))
    status_raw = gh_api_json(f"repos/{repo}/commits/{head_sha}/status")
    for st in (status_raw.get("statuses") or []) if isinstance(status_raw, dict) else []:
        val = str(st.get("state") or "").lower()
        entries.append((str(st.get("context") or "status"), "pass" if val == "success" else ("pending" if val == "pending" else "fail")))
    return entries


def wait_for_ci(
    repo: str,
    pr_number: int,
    head_sha: str,
    timeout_s: int = 1800,
    poll_s: int = 15,
    require_ci: bool = False,
    grace_s: int = 25,
) -> tuple[str, str]:
    now = time.monotonic()
    deadline = now + timeout_s
    grace_deadline = min(deadline, now + grace_s)
    seen_checks = False

    def wait_step(limit: float, cap: int = 5) -> None:
        time.sleep(max(0.0, min(poll_s, cap, limit - time.monotonic())))

    while True:
        try:
            live_sha = _pr_field(repo, pr_number, "headRefOid")
            if live_sha != head_sha:
                if time.monotonic() < grace_deadline:
                    wait_step(grace_deadline)
                    continue
                return ("FAILED", f"PR #{pr_number} headRefOid={live_sha[:8] or 'none'}, expected {head_sha[:8]}")
            checks = _commit_checks(repo, head_sha)
        except (RuntimeError, ValueError) as exc:
            if time.monotonic() >= deadline:
                return ("FAILED", f"CI check error: {exc}")
            wait_step(deadline)
            continue

        if not checks:
            if time.monotonic() < grace_deadline:
                wait_step(grace_deadline)
                continue
            if require_ci and not seen_checks:
                return ("FAILED", f"No CI checks registered for PR #{pr_number} ({head_sha[:8]})")
            return ("GREEN", "no CI checks configured")

        seen_checks = True
        failed = [name for name, b in checks if b == "fail"]
        if failed:
            return ("FAILED", f"CI failed: {', '.join(failed)}")
        pending = [name for name, b in checks if b == "pending"]
        if not pending:
            return ("GREEN", f"{len(checks)} check(s) passed")
        if time.monotonic() >= deadline:
            return ("TIMEOUT", f"CI timed out waiting for: {', '.join(pending)}")
        wait_step(deadline, poll_s)


def squash_merge_pr(repo: str, pr_number: int, expected_sha: str, base: str) -> tuple[bool, str]:
    # A reused PR keeps the base it was opened with, and a merge cannot be undone.
    try:
        actual_base = _pr_field(repo, pr_number, "baseRefName")
    except RuntimeError as exc:
        return (False, f"PR #{pr_number} not merged, base branch unknown: {exc}")
    if actual_base != base:
        return (False, f"PR #{pr_number} targets {actual_base}, expected {base}; not merged")
    proc = run_cmd(
        [
            "gh",
            "pr",
            "merge",
            str(pr_number),
            "--repo",
            repo,
            "--squash",
            "--delete-branch",
            "--match-head-commit",
            expected_sha,
        ],
        check=False,
    )
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()
        return (False, f"gh pr merge failed: {detail}")
    verify = run_cmd(
        ["gh", "pr", "view", str(pr_number), "--repo", repo, "--json", "state,mergedAt,baseRefName"],
        check=False,
    )
    if verify.returncode != 0:
        return (False, "could not verify PR merge state")
    info = json.loads(verify.stdout)
    if info.get("state") != "MERGED" or not info.get("mergedAt"):
        return (False, f"PR #{pr_number} is not MERGED (state={info.get('state')})")
    if info.get("baseRefName") != base:
        return (False, f"PR #{pr_number} merged into {info.get('baseRefName')}, expected {base}")
    return (True, f"merged at {info.get('mergedAt')}")


def ensure_issue_closed(repo: str, number: int, pr_url: str) -> str:
    """Return the last error if the issue stays open."""
    close = ["gh", "issue", "close", str(number), "--repo", repo, "--comment", f"Merged in {pr_url}"]
    for delay in (0, 2, 4):
        time.sleep(delay)
        # Also succeeds when the merge already closed it.
        proc = run_cmd(close, check=False)
        if proc.returncode == 0:
            return ""
    return proc.stderr or "failed"


def post_parked_handoff(
    repo: str,
    number: int,
    comment_body: str,
    ready_label: str,
    human_label: str,
) -> None:
    run_cmd(
        ["gh", "issue", "comment", str(number), "--repo", repo, "--body", comment_body],
        check=False,
    )
    if human_label:
        run_cmd(
            [
                "gh",
                "label",
                "create",
                human_label,
                "--repo",
                repo,
                "--color",
                "D93F0B",
                "--description",
                "Paused by issue-loop; waiting for human decision or fix",
            ],
            check=False,
        )
        run_cmd(
            ["gh", "issue", "edit", str(number), "--repo", repo, "--add-label", human_label],
            check=False,
        )
    if ready_label:
        run_cmd(
            ["gh", "issue", "edit", str(number), "--repo", repo, "--remove-label", ready_label],
            check=False,
        )
