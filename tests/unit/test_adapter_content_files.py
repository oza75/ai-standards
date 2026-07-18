from pathlib import Path
from typing import Any

import yaml

from ai_standards.adapters.copilot import REVIEWER_AGENT_TOOLS

CONTENT_DIR = Path(__file__).parent.parent.parent / "content"
LAYERS_DIR = Path(__file__).parent.parent.parent / "layers"
MANIFEST_PATH = LAYERS_DIR / "manifest.json"

# Source path of each skill's SKILL.md, keyed by skill name. Base skills live
# flat under content/skills/; workflow skills under content/<workflow>/skills/.
SKILL_SOURCES: dict[str, Path] = {
    # base skills
    "read-docs": CONTENT_DIR / "skills" / "read-docs" / "SKILL.md",
    "test-driven-development": (
        CONTENT_DIR / "skills" / "test-driven-development" / "SKILL.md"
    ),
    "verification-before-completion": (
        CONTENT_DIR / "skills" / "verification-before-completion" / "SKILL.md"
    ),
    "systematic-debugging": (
        CONTENT_DIR / "skills" / "systematic-debugging" / "SKILL.md"
    ),
    # workflow-a skills
    "plan-task": CONTENT_DIR / "workflow-a" / "skills" / "plan-task" / "SKILL.md",
    "implement-story": (
        CONTENT_DIR / "workflow-a" / "skills" / "implement-story" / "SKILL.md"
    ),
    "review": CONTENT_DIR / "workflow-a" / "skills" / "review" / "SKILL.md",
    "reviewer-loop": (
        CONTENT_DIR / "workflow-a" / "skills" / "reviewer-loop" / "SKILL.md"
    ),
    # workflow-b skills
    "gather-knowledge": (
        CONTENT_DIR / "workflow-b" / "skills" / "gather-knowledge" / "SKILL.md"
    ),
    "co-design": CONTENT_DIR / "workflow-b" / "skills" / "co-design" / "SKILL.md",
    "implement-spec": (
        CONTENT_DIR / "workflow-b" / "skills" / "implement-spec" / "SKILL.md"
    ),
}
SKILL_NAMES = list(SKILL_SOURCES)

# Skill names the workflow chooser in universal.md actually names.
WORKFLOW_CHOOSER_SKILLS = [
    "read-docs",
    "test-driven-development",
    "verification-before-completion",
    "systematic-debugging",
    "plan-task",
    "implement-story",
    "gather-knowledge",
    "co-design",
    "implement-spec",
]

CLAUDE_REVIEWER = CONTENT_DIR / "workflow-a" / "agents" / "claude" / "reviewer.md"
COPILOT_REVIEWER = (
    CONTENT_DIR / "workflow-a" / "agents" / "copilot" / "reviewer.agent.md"
)


def _parse_frontmatter(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return {}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}
    return yaml.safe_load(parts[1]) or {}


def _frontmatter_scalar(path: Path, key: str) -> str | None:
    """Read a single top-level scalar (``name``/``description``) from frontmatter.

    Unlike full YAML parsing, this tolerates prose values that contain a colon
    (skill descriptions are freeform text, not YAML-constrained strings).
    """
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return None
    block = text.split("---", 2)[1]
    prefix = f"{key}:"
    for line in block.splitlines():
        if line.startswith(prefix):
            return line[len(prefix) :].strip()
    return None


def test_all_skill_files_exist() -> None:
    for name, path in SKILL_SOURCES.items():
        assert path.exists(), f"Missing SKILL.md for skill {name!r}: {path}"


def test_skill_name_matches_directory() -> None:
    for name, path in SKILL_SOURCES.items():
        actual = _frontmatter_scalar(path, "name")
        assert actual == name, f"{path}: frontmatter name={actual!r}, expected {name!r}"


def test_skill_descriptions_present() -> None:
    for _name, path in SKILL_SOURCES.items():
        assert _frontmatter_scalar(path, "description"), (
            f"{path} missing non-empty description"
        )


def test_workflow_section_references_all_skill_names() -> None:
    universal = (LAYERS_DIR / "universal.md").read_text(encoding="utf-8")
    assert "## Workflow" in universal, "universal.md missing Workflow section"
    for name in WORKFLOW_CHOOSER_SKILLS:
        assert name in universal, (
            f"Workflow section in universal.md does not reference skill {name!r}"
        )


def test_manifest_paths_match_actual_files() -> None:
    import json

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    manifest_skill_paths = {
        p for p in manifest["files"] if p.startswith("content/skills/")
    }
    disk_skill_paths = {
        "content/skills/" + p.relative_to(CONTENT_DIR / "skills").as_posix()
        for p in (CONTENT_DIR / "skills").rglob("*")
        if p.is_file()
    }
    assert manifest_skill_paths == disk_skill_paths, (
        f"Manifest and disk disagree.\n"
        f"  In manifest only: {manifest_skill_paths - disk_skill_paths}\n"
        f"  On disk only: {disk_skill_paths - manifest_skill_paths}"
    )


def test_reviewer_agent_tools_are_verified_list() -> None:
    fm = _parse_frontmatter(COPILOT_REVIEWER)
    assert fm.get("tools") == REVIEWER_AGENT_TOOLS


def test_claude_reviewer_subagent_is_read_only_opus() -> None:
    fm = _parse_frontmatter(CLAUDE_REVIEWER)
    assert fm.get("name") == "reviewer"
    assert fm.get("model") == "claude-opus-4-8"
    tools = str(fm.get("tools", "")).lower()
    assert "write" not in tools and "edit" not in tools, "reviewer must be read-only"


def test_all_skill_files_are_utf8() -> None:
    for path in SKILL_SOURCES.values():
        path.read_text(encoding="utf-8")
    COPILOT_REVIEWER.read_text(encoding="utf-8")
