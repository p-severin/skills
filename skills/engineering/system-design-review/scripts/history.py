"""Measure churn and co-change of files across Git history."""

import os
import subprocess
from collections import Counter
from itertools import combinations
from pathlib import Path

# Commits touching more files are bulk edits, not evidence of coupling.
LARGE_COMMIT = 50


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"},
        capture_output=True,
        check=True,
        text=True,
    ).stdout


def inspect_history(repo: Path, paths: set[str], limit: int) -> dict:
    """Count touches, line churn and pairs changed together.

    `paths` are relative to the Git top level.
    """
    revisions = git(
        repo, "rev-list", "--no-merges", f"--max-count={limit}", "HEAD"
    ).split()
    touches: Counter[str] = Counter()
    churn: Counter[str] = Counter()
    pairs: Counter[tuple[str, str]] = Counter()
    large = 0
    for revision in revisions:
        output = git(
            repo,
            "diff-tree",
            "--root",
            "--no-commit-id",
            "--no-renames",
            "--numstat",
            "-r",
            "-z",
            revision,
        )
        changed = set()
        for record in output.split("\0"):
            fields = record.split("\t", 2)
            if len(fields) != 3 or fields[2] not in paths:
                continue
            added, removed, path = fields
            changed.add(path)
            if added.isdigit() and removed.isdigit():
                churn[path] += int(added) + int(removed)
        touches.update(changed)
        if len(changed) > LARGE_COMMIT:
            large += 1
            continue
        pairs.update(combinations(sorted(changed), 2))
    return {
        "commits": len(revisions),
        "shallow": git(repo, "rev-parse", "--is-shallow-repository").strip() == "true",
        "touches": dict(sorted(touches.items())),
        "line_churn": dict(sorted(churn.items())),
        "cochange": [
            {
                "files": [left, right],
                "commits": count,
                "left_commits": touches[left],
                "right_commits": touches[right],
            }
            for (left, right), count in sorted(
                pairs.items(), key=lambda item: (-item[1], item[0])
            )
            if count >= 2
        ],
        "large_commits_excluded_from_pairs": large,
    }
