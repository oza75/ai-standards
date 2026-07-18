"""Per-project record of what the tool deployed, used to remove stale files.

Each deploy writes a receipt (`.ai-standards/deployed.json`) listing every file
it placed. The next deploy diffs the new set against the receipt and removes
what is no longer deployed — so relocated or renamed files don't orphan. Only
paths the tool itself recorded are ever removed; a user's own files are never
touched.

Projects deployed before receipts existed have none. For them, `load_deployed`
falls back to `DEFAULT_DEPLOYED` — the exact set the pre-restructure tool
produced — so the first deploy after this change reconciles the old flat layout
away instead of leaving it behind.
"""

import json
from pathlib import Path

RECEIPT_REL = ".ai-standards/deployed.json"

# Skills the pre-restructure tool deployed (flat), with their supporting files.
_OLD_SKILLS: dict[str, list[str]] = {
    "plan-task": ["SKILL.md", "references/story-templates.md"],
    "implement-story": ["SKILL.md"],
    "read-docs": ["SKILL.md"],
    "review": ["SKILL.md"],
    "test-driven-development": ["SKILL.md", "testing-anti-patterns.md"],
    "reviewer-loop": ["SKILL.md"],
    "verification-before-completion": ["SKILL.md"],
    "systematic-debugging": [
        "SKILL.md",
        "root-cause-tracing.md",
        "defense-in-depth.md",
    ],
}
_OLD_SKILL_ROOTS = (".claude/skills", ".cursor/skills", ".github/skills")


def _build_default_deployed() -> list[str]:
    files = [
        "AGENTS.md",
        "CLAUDE.local.md",
        ".mcp.json",
        ".claude/agents/reviewer.md",
        ".cursor/rules/python.mdc",
        ".cursor/mcp.json",
        ".github/copilot-instructions.md",
        ".github/agents/reviewer.agent.md",
        ".vscode/mcp.json",
    ]
    for root in _OLD_SKILL_ROOTS:
        for name, inners in _OLD_SKILLS.items():
            for inner in inners:
                files.append(f"{root}/{name}/{inner}")
    return files


DEFAULT_DEPLOYED: list[str] = _build_default_deployed()


def load_deployed(project_dir: Path) -> list[str]:
    """The set of files the tool last deployed here.

    Falls back to ``DEFAULT_DEPLOYED`` when there is no readable receipt — a
    project from a version predating receipts — so the legacy layout is known
    and can be reconciled away.
    """
    receipt = project_dir / RECEIPT_REL
    if not receipt.exists():
        return list(DEFAULT_DEPLOYED)
    try:
        data = json.loads(receipt.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return list(DEFAULT_DEPLOYED)
    files = data.get("files", [])
    if not isinstance(files, list):
        return list(DEFAULT_DEPLOYED)
    return [f for f in files if isinstance(f, str)]


def write_deployed(project_dir: Path, version: str, files: list[str]) -> None:
    receipt = project_dir / RECEIPT_REL
    receipt.parent.mkdir(parents=True, exist_ok=True)
    payload = {"version": version, "files": sorted(set(files))}
    receipt.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def reconcile(project_dir: Path, previous: list[str], current: list[str]) -> list[str]:
    """Remove files deployed before but no longer deployed; return what was removed.

    Only paths in ``previous`` (the tool's own record) are candidates, so files
    the tool never created are never deleted. Directories left empty by a
    removal are pruned up to — but not including — the project root.
    """
    stale = set(previous) - set(current)
    removed: list[str] = []
    for rel in sorted(stale):
        target = project_dir / rel
        if target.is_file() or target.is_symlink():
            target.unlink()
            removed.append(rel)
            _prune_empty_parents(target.parent, project_dir)
    return removed


def _prune_empty_parents(directory: Path, stop: Path) -> None:
    stop = stop.resolve()
    current = directory.resolve()
    while current != stop and stop in current.parents:
        if any(current.iterdir()):
            return
        parent = current.parent
        try:
            current.rmdir()
        except OSError:
            return
        current = parent
