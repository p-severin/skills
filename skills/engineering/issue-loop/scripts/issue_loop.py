#!/usr/bin/env python3
"""Deterministic Ralph-loop orchestrator for draining a GitHub issue dependency DAG."""

from __future__ import annotations

import argparse
import json
import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from github_dag import (
    DEFAULT_EXCLUDE_LABELS,
    IssueNode,
    WavePlan,
    build_wave_plan,
    fetch_graph,
    post_parked_handoff,
    resolve_default_branch,
    resolve_repo,
    run_cmd,
)
from herdr_ui import HerdrSession
from ticket_worker import TicketOutcome, WorkerConfig, format_handoff_comment, process_ticket, utc_now


def resolve_git_roots(cwd: Path) -> tuple[Path, Path]:
    top = run_cmd(["git", "rev-parse", "--show-toplevel"], cwd=cwd).stdout.strip()
    common = run_cmd(["git", "rev-parse", "--git-common-dir"], cwd=cwd).stdout.strip()
    common_path = Path(common)
    if not common_path.is_absolute():
        common_path = (cwd / common_path).resolve()
    return Path(top).resolve(), common_path / "issue-loop"


class StateStore:
    def __init__(self, state_dir: Path, repo: str) -> None:
        self.path = state_dir / "state.json"
        self._lock = threading.Lock()
        state_dir.mkdir(parents=True, exist_ok=True)
        if self.path.is_file():
            self.data: dict[str, Any] = json.loads(self.path.read_text(encoding="utf-8"))
        else:
            self.data = {"repo": repo, "updated_at": "", "issues": {}}

    def save(self) -> None:
        self.data["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        tmp = self.path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(self.data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        os.replace(tmp, self.path)

    def get_issue(self, number: int) -> dict[str, Any] | None:
        with self._lock:
            entry = self.data["issues"].get(str(number))
            return dict(entry) if isinstance(entry, dict) else None

    def upsert_outcome(self, outcome: TicketOutcome) -> None:
        with self._lock:
            self.data["issues"][str(outcome.issue_number)] = asdict(outcome)
            self.save()

    def parked_numbers(
        self,
        nodes: dict[int, IssueNode],
        ready_label: str,
        human_label: str,
        retry_nums: set[int],
    ) -> set[int]:
        parked: set[int] = set()
        with self._lock:
            for key, entry in list(self.data["issues"].items()):
                num = int(key)
                if num in retry_nums:
                    continue
                status = entry.get("status")
                if status not in {"FAILED", "NEEDS_HUMAN", "READY_PR"}:
                    continue
                node = nodes.get(num)
                if node is None or node.state == "closed":
                    continue
                if status in {"FAILED", "NEEDS_HUMAN"} and ready_label in node.labels and human_label not in node.labels:
                    continue
                parked.add(num)
        return parked


def render_plan(nodes: dict[int, IssueNode], plan: WavePlan, as_json: bool) -> str:
    if as_json:
        payload = {
            "waves": [list(w) for w in plan.waves],
            "frontier": list(plan.frontier),
            "blocked": {str(k): list(v) for k, v in plan.blocked.items()},
            "excluded": {str(k): v for k, v in plan.excluded.items()},
            "cycles": [list(c) for c in plan.cycles],
        }
        return json.dumps(payload, indent=2)

    lines: list[str] = ["## Execution Wave Plan"]
    if not plan.waves:
        lines.append("\nNo runnable frontier issues found.")
    for idx, wave in enumerate(plan.waves, start=1):
        lines.append(f"\n### Wave {idx} ({len(wave)} parallel)")
        for num in wave:
            node = nodes[num]
            blks = f" (after {', '.join(f'#{b}' for b in node.blockers)})" if node.blockers else ""
            lines.append(f"- #{num}: {node.title}{blks}")
    if plan.blocked:
        lines.append("\n### Blocked (cannot reach frontier)")
        for num, blks in plan.blocked.items():
            lines.append(f"- #{num}: {nodes[num].title} — waiting on {', '.join(f'#{b}' for b in blks)}")
    if plan.excluded:
        lines.append("\n### Excluded from run")
        for num, reason in plan.excluded.items():
            lines.append(f"- #{num}: {nodes[num].title} — {reason}")
    if plan.cycles:
        lines.append("\n### ERROR: Dependency cycles detected")
        for cyc in plan.cycles:
            lines.append("- " + " -> ".join(f"#{n}" for n in cyc) + f" -> #{cyc[0]}")
    return "\n".join(lines)


def render_final_report(store: StateStore, processed: list[TicketOutcome], plan: WavePlan) -> str:
    lines = ["## Issue Loop Report", "", "| Issue | Status | State | PR | Attempts | Note |", "| --- | --- | --- | --- | --- | --- |"]
    for item in processed:
        pr = item.pr_url or "-"
        note = (item.summary or item.blocking_reason).splitlines()[0][:90] if (item.summary or item.blocking_reason) else "-"
        lines.append(
            f"| #{item.issue_number} | {item.status} | {item.state} | {pr} | "
            f"{item.attempts}r/{item.rebases}rb | {note} |"
        )
    if plan.blocked:
        lines.append(f"\nRemaining blocked issues: {', '.join(f'#{n}' for n in plan.blocked)}")

    grouped: dict[tuple[str, str], list[str]] = {}
    for entry in store.data.get("issues", {}).values():
        for cand in entry.get("lint_candidates") or []:
            key = (str(cand.get("category") or "general"), str(cand.get("suggested_rule") or "").strip())
            if key[1]:
                grouped.setdefault(key, []).append(f"#{cand.get('issue', '?')}")
    if grouped:
        lines.extend(["", "## Lint-Rule Candidates (encode in repo checks)", ""])
        for (cat, rule), refs in sorted(grouped.items(), key=lambda kv: (-len(kv[1]), kv[0])):
            uniq = sorted(set(refs))
            lines.append(f"- [{cat}] ({len(uniq)}x: {', '.join(uniq)}): {rule}")
    return "\n".join(lines)


def parse_issue_list(raw: str | None) -> list[int] | None:
    if not raw:
        return None
    nums: list[int] = []
    for part in raw.split(","):
        cleaned = part.strip().lstrip("#")
        if cleaned:
            nums.append(int(cleaned))
    return nums or None


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Drain a GitHub issue dependency DAG with fresh worktrees and CLI sessions.")
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan", action="store_true", help="Validate DAG and print wave execution plan without mutating anything")
    mode.add_argument("--run", action="store_true", help="Run the Ralph-loop until frontier is drained or blocked")
    mode.add_argument("--resume", action="store_true", help="Resume from saved checkpoint state")
    mode.add_argument("--status", action="store_true", help="Show saved checkpoint state")

    p.add_argument("--repo", help="GitHub repository (owner/name); defaults to current repo")
    p.add_argument("--parent", type=int, help="Limit scope to sub-issues of this parent/map issue number")
    p.add_argument("--issues", help="Comma-separated issue numbers to include (e.g. 108,129,130)")
    p.add_argument("--retry", help="Comma-separated parked issue numbers to force-resume")
    p.add_argument("--ready-label", default="ready-for-agent", help="Label required to execute an issue")
    p.add_argument("--human-label", default="needs-human", help="Label added when an issue parks for human input")
    p.add_argument("--runner", default="pi", choices=("pi", "claude", "codex", "opencode"), help="CLI agent runner")
    p.add_argument("--model", help="Model pattern/id for implementer and fixer sessions")
    p.add_argument("--reviewer-model", help="Optional separate model pattern/id for cold review sessions")
    p.add_argument("--thinking", help="Thinking/effort level for implementer sessions")
    p.add_argument("--reviewer-thinking", help="Thinking/effort level for cold review sessions")
    p.add_argument("--verify-cmd", help="Override local verification command (e.g. 'just test')")
    p.add_argument("--max-parallel", type=int, default=3, help="Max parallel workers per wave (default: 3)")
    p.add_argument("--max-rework", type=int, default=2, help="Max rework attempts per ticket (default: 2)")
    p.add_argument("--max-rebase", type=int, default=2, help="Max rebase cycles per ticket (default: 2)")
    p.add_argument("--max-waves", type=int, default=0, help="Stop after N waves (0 = unlimited)")
    p.add_argument("--no-merge", action="store_true", help="Stop at open green PR without merging")
    p.add_argument("--herdr", default="auto", choices=("auto", "on", "off"), help="Herdr live observer tabs/notifications (default: auto when HERDR_ENV=1)")
    p.add_argument("--require-ci", action="store_true", help="Fail if no GitHub CI checks register on PR")
    p.add_argument("--ci-timeout", type=int, default=1800, help="CI wait timeout in seconds (default: 1800)")
    p.add_argument("--json", action="store_true", help="Emit machine-readable JSON in --plan or --status")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    cwd = Path.cwd()
    repo_root, state_dir = resolve_git_roots(cwd)
    repo = resolve_repo(args.repo, repo_root)
    store = StateStore(state_dir, repo)

    if args.status:
        if args.json:
            print(json.dumps(store.data, indent=2))
        else:
            issues = store.data.get("issues") or {}
            if not issues:
                print(f"No checkpoints recorded in {store.path}")
                return 0
            for num, entry in sorted(issues.items(), key=lambda kv: int(kv[0])):
                print(f"#{num}  {entry.get('status'):11s}  state={entry.get('state')}  pr={entry.get('pr_url') or '-'}")
        return 0

    scope_issues = parse_issue_list(args.issues)
    retry_nums = set(parse_issue_list(args.retry) or [])

    if args.plan:
        nodes, closed = fetch_graph(repo, parent=args.parent, issue_numbers=scope_issues)
        parked = store.parked_numbers(nodes, args.ready_label, args.human_label, retry_nums)
        plan = build_wave_plan(nodes, closed, args.ready_label, DEFAULT_EXCLUDE_LABELS, parked, retry_nums)
        print(render_plan(nodes, plan, args.json))
        return 2 if plan.cycles else 0

    default_branch = resolve_default_branch(repo, repo_root)
    run_id = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    cfg = WorkerConfig(
        repo=repo,
        repo_root=repo_root,
        default_branch=default_branch,
        runner=args.runner,
        model=args.model,
        reviewer_model=args.reviewer_model,
        thinking=args.thinking,
        reviewer_thinking=args.reviewer_thinking,
        verify_cmd=args.verify_cmd,
        max_rework=args.max_rework,
        max_rebase=args.max_rebase,
        no_merge=args.no_merge,
        ready_label=args.ready_label,
        human_label=args.human_label,
        state_dir=state_dir,
        run_id=run_id,
        ci_timeout_s=args.ci_timeout,
        require_ci=args.require_ci,
    )

    herdr = HerdrSession(mode=args.herdr)
    merge_lock = threading.Lock()
    processed: list[TicketOutcome] = []
    wave_count = 0
    last_plan = WavePlan((), (), {}, {}, ())

    while True:
        nodes, closed = fetch_graph(repo, parent=args.parent, issue_numbers=scope_issues)
        parked = store.parked_numbers(nodes, args.ready_label, args.human_label, retry_nums)
        plan = build_wave_plan(nodes, closed, args.ready_label, DEFAULT_EXCLUDE_LABELS, parked, retry_nums)
        last_plan = plan
        if plan.cycles:
            print(render_plan(nodes, plan, False), file=sys.stderr)
            return 2
        if not plan.frontier:
            break
        if args.max_waves and wave_count >= args.max_waves:
            break
        wave_count += 1
        batch = list(plan.frontier[: max(1, args.max_parallel)])
        print(f"[wave {wave_count}] dispatching {len(batch)} issue(s): {', '.join(f'#{n}' for n in batch)}", file=sys.stderr)

        views = {
            num: herdr.create_ticket_view(
                num,
                nodes[num].title,
                cfg.state_dir / "runs" / cfg.run_id / f"issue-{num}" / "live.log",
            )
            for num in batch
        }
        with ThreadPoolExecutor(max_workers=len(batch)) as pool:
            futures = {
                pool.submit(
                    process_ticket,
                    nodes[num],
                    cfg,
                    store.get_issue(num),
                    merge_lock,
                    store.upsert_outcome,
                    views[num],
                ): num
                for num in batch
            }
            for fut in as_completed(futures):
                num = futures[fut]
                try:
                    outcome = fut.result()
                except Exception as exc:  # noqa: BLE001
                    prev = store.get_issue(num) or {}
                    reason = f"Unhandled worker error ({type(exc).__name__}): {exc}"
                    outcome = TicketOutcome(
                        issue_number=num,
                        status="FAILED",
                        state=str(prev.get("state") or "PREPARE_WORKTREE"),
                        branch=str(prev.get("branch") or ""),
                        head_sha=str(prev.get("head_sha") or ""),
                        pr_number=prev.get("pr_number"),
                        pr_url=str(prev.get("pr_url") or ""),
                        attempts=int(prev.get("attempts") or 0),
                        rebases=int(prev.get("rebases") or 0),
                        blocking_reason=reason,
                        parked_at=utc_now(),
                    )
                    store.upsert_outcome(outcome)
                    views[num].finish("FAILED", reason)
                processed.append(outcome)
                retry_nums.discard(num)
                if outcome.status in {"FAILED", "NEEDS_HUMAN"}:
                    comment = format_handoff_comment(outcome, cfg)
                    post_parked_handoff(repo, num, comment, cfg.ready_label, cfg.human_label)
                print(
                    f"[issue #{num}] {outcome.status} ({outcome.state}) {outcome.pr_url or outcome.blocking_reason[:80]}",
                    file=sys.stderr,
                )

        if args.no_merge:
            break

    merged_cnt = sum(1 for o in processed if o.status == "MERGED")
    ready_cnt = sum(1 for o in processed if o.status == "READY_PR")
    parked_cnt = sum(1 for o in processed if o.status in {"FAILED", "NEEDS_HUMAN"})
    herdr.notify_run_done(merged_cnt, ready_cnt, parked_cnt)
    print(render_final_report(store, processed, last_plan))
    return 1 if parked_cnt else 0


if __name__ == "__main__":
    sys.exit(main())
