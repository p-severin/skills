"""List the skills and plugins in the catalog, in README order."""

from check_scraping import SCRAPING_SKILLS

PRINCIPLES = (
    "api-design", "authorization", "boundaries", "control-flow", "data-contracts",
    "deep-modules", "dependency-management", "domain-modeling", "error-handling",
    "functional-core", "idempotency", "module-encapsulation", "naming", "simplicity",
    "type-safety",
)
GROUPS = {
    "scraping": SCRAPING_SKILLS,
    "engineering": (
        "clarify-requirements",
        "hook-setup",
        "issue-loop",
        "refine-md",
        *(f"severin-principle-{name}" for name in PRINCIPLES),
        "show-change",
        "system-design-review",
        "to-contract-tickets",
        "write-pr",
        "write-ticket",
    ),
    "learning": (
        "anki-flashcards",
        "create-flashcards",
        "draw-diagram",
        "explain",
        "kolbs-reflection",
    ),
    "productivity": (
        "decision-review",
        "elon-algorithm",
        "lavish-check",
        "obsidian-notes",
        "show-value",
        "skill-create",
        "skill-refine",
        "step-by-step",
    ),
}
GROUP_OF = {name: group for group, names in GROUPS.items() for name in names}
EXPECTED = list(GROUP_OF)
PLUGINS = ("plain-talk",)
