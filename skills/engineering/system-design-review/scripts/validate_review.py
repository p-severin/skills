"""Check that review.json is complete and consistent with evidence.json.

Usage:
    python3 validate_review.py --evidence evidence.json --review review.json

Prints one error per line to stderr and exits 1 when the review is
incomplete. Uses only the standard library.
"""

import argparse
import json
import sys
from graphlib import CycleError, TopologicalSorter
from pathlib import Path

KINDS = ("keep", "refine", "restructure", "redesign")
CHECK_STATUSES = ("passed", "failed", "unavailable", "excluded")
DECISION_TEXT = (
    "problem",
    "root_cause",
    "keep_current",
    "alternative",
    "recommendation",
    "tradeoff",
)
PLAIN_TEXT = ("what_happens", "example", "consequence", "worth_fixing")


def text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def objects(value: object, field: str, errors: list[str]) -> list[dict]:
    if not isinstance(value, list):
        errors.append(f"{field}: expected an array")
        return []
    for index, item in enumerate(value):
        if not isinstance(item, dict):
            errors.append(f"{field}[{index}]: expected an object")
    return [item for item in value if isinstance(item, dict)]


def mapping(value: object, field: str, errors: list[str]) -> dict:
    if isinstance(value, dict):
        return value
    errors.append(f"{field}: expected an object")
    return {}


def check_coverage(evidence: dict, coverage: dict, errors: list[str]) -> None:
    expected = set(evidence.get("principles") or [])
    if not expected:
        errors.append("evidence.principles: empty; rerun analyze.py with --skills")
    for name in sorted(expected - set(coverage)):
        errors.append(f"coverage.{name}: missing")
    for name in sorted(set(coverage) - expected):
        errors.append(f"coverage.{name}: not in evidence.principles")
    for name, entry in coverage.items():
        if not isinstance(entry, dict) or entry.get("status") not in (
            "applied",
            "excluded",
        ):
            errors.append(f"coverage.{name}.status: expected applied or excluded")
        elif not text(entry.get("reason")):
            errors.append(f"coverage.{name}.reason: expected text")


def check_limitations(
    evidence: dict, checks: dict, limitations: list, errors: list[str]
) -> None:
    for error in evidence.get("errors") or []:
        if error not in limitations:
            errors.append(f"limitations: missing analyzer error {error!r}")
    for name, check in checks.items():
        if not isinstance(check, dict) or check.get("status") not in CHECK_STATUSES:
            errors.append(
                f"checks.{name}.status: expected one of {', '.join(CHECK_STATUSES)}"
            )
        elif not text(check.get("reason")):
            errors.append(f"checks.{name}.reason: expected text")
        elif check["status"] == "unavailable" and check["reason"] not in limitations:
            errors.append(f"limitations: missing reason for unavailable check {name}")


def check_decision(
    prefix: str, decision: dict, coverage: dict, errors: list[str]
) -> None:
    if decision.get("kind") not in KINDS:
        errors.append(f"{prefix}.kind: expected one of {', '.join(KINDS)}")
    for field in DECISION_TEXT:
        if not text(decision.get(field)):
            errors.append(f"{prefix}.{field}: expected text")
    if decision.get("kind") != "keep":
        plain = mapping(decision.get("plain"), f"{prefix}.plain", errors)
        for field in PLAIN_TEXT:
            if not text(plain.get(field)):
                errors.append(f"{prefix}.plain.{field}: expected text")
    observations = objects(decision.get("evidence"), f"{prefix}.evidence", errors)
    if not observations:
        errors.append(f"{prefix}.evidence: expected at least one observation")
    for item in observations:
        if not (text(item.get("source")) and text(item.get("observation"))):
            errors.append(f"{prefix}.evidence: each item needs source and observation")
    principles = decision.get("principles")
    if not isinstance(principles, list) or not principles:
        errors.append(f"{prefix}.principles: expected a non-empty array")
    else:
        for name in principles:
            entry = coverage.get(name) if isinstance(name, str) else None
            if not isinstance(entry, dict) or entry.get("status") != "applied":
                errors.append(
                    f"{prefix}.principles: {name!r} is not applied in coverage"
                )
    critique = decision.get("critique")
    if not isinstance(critique, dict) or not all(
        text(critique.get(field)) for field in ("reviewer", "objection", "response")
    ):
        errors.append(f"{prefix}.critique: needs reviewer, objection and response")
    success = decision.get("success")
    if not isinstance(success, list) or not success or not all(map(text, success)):
        errors.append(f"{prefix}.success: expected verification criteria")


def check_migration(review: dict, changes: set[str], errors: list[str]) -> None:
    graph: dict[str, list[str]] = {}
    covered = set()
    for index, step in enumerate(objects(review.get("migration"), "migration", errors)):
        prefix = f"migration[{index}]"
        identifier, after = step.get("id"), step.get("after")
        if (
            not isinstance(identifier, str)
            or not text(identifier)
            or identifier in graph
        ):
            errors.append(f"{prefix}.id: expected a unique id")
            continue
        if step.get("decision") in changes:
            covered.add(step["decision"])
        else:
            errors.append(f"{prefix}.decision: expected the id of a non-keep decision")
        for field in ("change", "verify"):
            if not text(step.get(field)):
                errors.append(f"{prefix}.{field}: expected text")
        if not isinstance(after, list) or not all(map(text, after)):
            errors.append(f"{prefix}.after: expected an array of step ids")
            after = []
        graph[identifier] = after
    for identifier, after in graph.items():
        for prerequisite in after:
            if prerequisite not in graph:
                errors.append(
                    f"migration {identifier}: unknown prerequisite {prerequisite}"
                )
    for identifier in sorted(changes - covered):
        errors.append(f"decision {identifier}: no migration step")
    try:
        TopologicalSorter(graph).prepare()
    except CycleError as error:
        errors.append(f"migration: dependency cycle {' -> '.join(error.args[1])}")


def validate(evidence: dict, review: dict) -> list[str]:
    errors: list[str] = []
    if evidence.get("schema_version") != 1 or review.get("schema_version") != 1:
        errors.append("schema_version: expected 1 in both files")
    if not text(review.get("scope")):
        errors.append("scope: expected text")
    if review.get("revision") != evidence.get("revision"):
        errors.append("revision: must match evidence.revision")

    coverage = mapping(review.get("coverage"), "coverage", errors)
    checks = mapping(review.get("checks"), "checks", errors)
    limitations = review.get("limitations")
    if not isinstance(limitations, list):
        errors.append("limitations: expected an array")
        limitations = []
    check_coverage(evidence, coverage, errors)
    check_limitations(evidence, checks, limitations, errors)

    decisions = objects(review.get("decisions"), "decisions", errors)
    if not decisions:
        errors.append("decisions: expected at least one decision")
    seen: set[str] = set()
    changes: set[str] = set()
    for index, decision in enumerate(decisions):
        prefix = f"decisions[{index}]"
        identifier = decision.get("id")
        if (
            not isinstance(identifier, str)
            or not text(identifier)
            or identifier in seen
        ):
            errors.append(f"{prefix}.id: expected a unique id")
            continue
        seen.add(identifier)
        if decision.get("kind") != "keep":
            changes.add(identifier)
        check_decision(prefix, decision, coverage, errors)

    check_migration(review, changes, errors)
    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate a system design review.")
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--review", type=Path, required=True)
    args = parser.parse_args()
    try:
        evidence = json.loads(args.evidence.read_text(encoding="utf-8"))
        review = json.loads(args.review.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    if not isinstance(evidence, dict) or not isinstance(review, dict):
        parser.error("both files must contain a JSON object")
    errors = validate(evidence, review)
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    if errors:
        raise SystemExit(1)
    print("Review is complete and its migration graph has no cycles.")


if __name__ == "__main__":
    main()
