"""Enforce ownership of scraping recipes and settings."""

import re
from pathlib import Path

SCRAPING_SKILLS = (
    "web-scraping-scout",
    "web-scraping-build",
    "web-scraping-deploy",
    "web-scraping-ops",
    "web-scraping-references",
)
WORKFLOW_SECTIONS = (
    "Goal",
    "When to use",
    "Inputs",
    "Workflow",
    "Outputs",
    "Done when",
    "Boundaries",
    "Gotchas",
    "References",
)
SCRAPING_RULES = (
    (
        re.compile(r"\bcrawlee\b", re.I | re.M),
        {"web-scraping-references/references/lifecycle.md"},
        "route unsupported interactions to the user",
    ),
    (
        re.compile(
            r"\b(?:pydantic|ItemLoader|MapCompose)\b|Scenario Validation", re.I | re.M
        ),
        set(),
        "use the shared quality gates and attrs schema",
    ),
    (
        re.compile(r"\b(?:start_requests|WebFetch)\b", re.I | re.M),
        set(),
        "use async start and verified clients",
    ),
    (
        re.compile(r"\bTWISTED_REACTOR\b", re.I | re.M),
        {"web-scraping-build/references/existing-projects.md"},
        "use the Scrapy 2.20 default reactor",
    ),
    (
        re.compile(
            r"^(?:#+\s+|[-*] )?(?:ask before\b|(?:proceed |allowed .*?)?without extra approval\b)",
            re.I | re.M,
        ),
        {"web-scraping-references/references/legal-ethics.md"},
        "link the shared approval rules",
    ),
    (
        re.compile(r"\bselenium\b", re.I | re.M),
        {
            "web-scraping-references/references/toolbox.md",
            "web-scraping-build/references/existing-projects.md",
        },
        "migration only",
    ),
    (
        re.compile(
            r"\b(?:pydoll|nodriver|zendriver|hrequests|scraply|rnet|fake[_-]useragent|http\.client)\b|impersonate\s*=\s*null|83%",
            re.I | re.M,
        ),
        set(),
        "use the verified tool registry",
    ),
    (
        re.compile(
            r"(?-i:\bBLOCK_MARKERS\b)|__cf_bm|cf_clearance|_abck|bm_sz|reese84|incap_ses_|_px3|_pxhd|aws-waf-token|[\x22\x27]datadome[\x22\x27]",
            re.I | re.M,
        ),
        {
            "web-scraping-references/scripts/block_markers.py",
            "web-scraping-references/references/anti-bot.md",
        },
        "reuse shared vendor markers",
    ),
    (
        re.compile(r"never register both\s+handlers", re.I | re.M),
        set(),
        "use the named browser handler",
    ),
    (
        re.compile(r"plain Scrapy downloader", re.I | re.M),
        {"web-scraping-build/SKILL.md"},
        "keep the downloader prohibition in build hard rules",
    ),
    (
        re.compile(r"HTTP11DownloadHandler|[\x22\x27]plain[\x22\x27]", re.I | re.M),
        set(),
        "use the client handler for both schemes",
    ),
    (
        re.compile(
            r"^\s*(?:class\s+\w*Pipeline\b|(?:async\s+)?def\s+process_item\b)",
            re.I | re.M,
        ),
        {
            "web-scraping-build/references/production.md",
            "web-scraping-build/assets/quality.py",
        },
        "keep item pipelines in web-scraping-build",
    ),
    (
        re.compile(r"^\s*class\s+ClientDownloadHandler\b", re.MULTILINE),
        {"web-scraping-build/assets/client_handler.py"},
        "reuse the client handler from web-scraping-build/assets",
    ),
)


def check_scraping(root: Path, errors: list[str]) -> None:
    root = root / "skills/scraping"
    for path in root.rglob("*"):
        if not path.is_file() or path.name == "CHANGELOG.md":
            continue
        rel = path.relative_to(root).as_posix()
        text = path.read_text()
        if path.name == "SKILL.md" and path.parent.name != "web-scraping-references":
            prose = re.sub(r"(?ms)^```.*?^```", "", text)
            sections = tuple(re.findall(r"^## (.+)$", prose, re.MULTILINE))
            if sections != WORKFLOW_SECTIONS:
                errors.append(f"{rel}: expected workflow sections {WORKFLOW_SECTIONS}")
            if "../web-scraping-references/references/toolbox.md" not in text:
                errors.append(f"{rel}: missing tool registry pointer")
        if rel.startswith(
            ("web-scraping-build/", "web-scraping-deploy/", "web-scraping-ops/")
        ):
            if "probe_clients.py" in text:
                errors.append(f"{rel}: keep transport discovery in Scout")
        if rel.startswith("web-scraping-scout/") and re.search(
            r"\b(?:(?:from|import)\s+scrapy|scrapy\.Request)\b", text
        ):
            errors.append(f"{rel}: keep Scrapy code in build")
        for pattern, owners, reason in SCRAPING_RULES:
            if rel not in owners and pattern.search(text):
                errors.append(f"{path.relative_to(root.parent.parent)}: {reason}")
