import tempfile
from pathlib import Path

import pytest

from ai_standards.store import CanonicalStore, NotInstalledError

MANIFEST_PATH = Path(__file__).parent.parent.parent / "layers" / "manifest.json"


def _make_store(files: dict[str, str]) -> tuple[CanonicalStore, Path]:
    """Build a fake ~/.ai-standards/ dir with given relative-path→content mapping."""
    tmp = Path(tempfile.mkdtemp())
    for rel, content in files.items():
        dest = tmp / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8")
    return CanonicalStore(tmp, MANIFEST_PATH), tmp


def _full_store_files() -> dict[str, str]:
    import json as _json

    manifest = _json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    return {f: f"content of {f}" for f in manifest["files"]}


def test_raises_not_installed_when_absent() -> None:
    missing = Path(tempfile.mkdtemp()) / "nonexistent"
    with pytest.raises(NotInstalledError, match="ai-standards install"):
        CanonicalStore(missing, MANIFEST_PATH)


def test_raises_on_incomplete_install() -> None:
    tmp = Path(tempfile.mkdtemp())
    tmp.mkdir(parents=True, exist_ok=True)
    # Only create one file instead of the full set
    (tmp / "layers").mkdir()
    (tmp / "layers" / "universal.md").write_text("x", encoding="utf-8")
    with pytest.raises(NotInstalledError, match="ai-standards install"):
        CanonicalStore(tmp, MANIFEST_PATH)


def test_assembles_universal_always() -> None:
    store, _ = _make_store(_full_store_files())
    layers = store.assemble_layers(set())
    assert "universal" in layers
    assert layers["universal"] == "content of layers/universal.md"


def test_assembles_python_layer() -> None:
    store, _ = _make_store(_full_store_files())
    layers = store.assemble_layers({"python"})
    assert "universal" in layers
    assert "python" in layers
    assert layers["python"] == "content of layers/python.md"


def test_get_content_returns_file_text() -> None:
    store, _ = _make_store(_full_store_files())
    text = store.get_content("content/skills/read-docs/SKILL.md")
    assert text == "content of content/skills/read-docs/SKILL.md"


def test_content_not_in_layer_dict() -> None:
    store, _ = _make_store(_full_store_files())
    layers = store.assemble_layers({"python", "typescript"})
    assert not any(k.startswith("content/") for k in layers)


def test_get_skills_returns_all_skills() -> None:
    store, _ = _make_store(_full_store_files())
    skills = store.get_skills()
    expected = {
        # base skills — bare names
        "read-docs",
        "test-driven-development",
        "verification-before-completion",
        "systematic-debugging",
        # workflow-a skills — namespaced flat (hyphen, not nested)
        "workflow-a-plan-task",
        "workflow-a-implement-story",
        "workflow-a-review",
        "workflow-a-reviewer-loop",
        # workflow-b skills — namespaced flat
        "workflow-b-gather-knowledge",
        "workflow-b-co-design",
        "workflow-b-implement-spec",
    }
    assert set(skills.keys()) == expected


def test_get_skills_groups_base_flat_and_workflow_namespaced() -> None:
    store, _ = _make_store(_full_store_files())
    skills = store.get_skills()

    # A base skill deploys under its bare name, no workflow prefix.
    assert "read-docs" in skills
    assert "SKILL.md" in skills["read-docs"]

    # A workflow skill is namespaced flat (hyphen) so it stays one level deep.
    assert "workflow-a-plan-task" in skills
    assert "plan-task" not in skills
    # Its supporting files keep their relative structure under the skill dir.
    assert "references/story-templates.md" in skills["workflow-a-plan-task"]

    assert "workflow-b-gather-knowledge" in skills
    assert "references/design-patterns.md" in skills["workflow-b-gather-knowledge"]


def test_get_agents_namespaces_by_workflow() -> None:
    store, _ = _make_store(_full_store_files())

    claude = store.get_agents("claude")
    assert set(claude.keys()) == {
        "workflow-a/reviewer.md",
        "workflow-b/conformance-reviewer.md",
    }
    assert claude["workflow-a/reviewer.md"] == (
        "content of content/workflow-a/agents/claude/reviewer.md"
    )

    copilot = store.get_agents("copilot")
    assert set(copilot.keys()) == {
        "workflow-a/reviewer.agent.md",
        "workflow-b/conformance-reviewer.agent.md",
    }
    assert copilot["workflow-a/reviewer.agent.md"] == (
        "content of content/workflow-a/agents/copilot/reviewer.agent.md"
    )


def test_get_workflow_universals_returns_both() -> None:
    store, _ = _make_store(_full_store_files())
    universals = store.get_workflow_universals()
    assert set(universals.keys()) == {"workflow-a", "workflow-b"}
    assert universals["workflow-a"] == "content of content/workflow-a/universal.md"
    assert universals["workflow-b"] == "content of content/workflow-b/universal.md"


def test_get_skills_each_skill_has_skill_md() -> None:
    store, _ = _make_store(_full_store_files())
    skills = store.get_skills()
    for name, files in skills.items():
        assert "SKILL.md" in files, f"skill {name!r} missing SKILL.md"
        for inner, content in files.items():
            assert isinstance(content, str) and content, (
                f"skill {name!r} file {inner!r} has empty or non-string content"
            )


def test_get_skills_includes_supporting_files() -> None:
    store, _ = _make_store(_full_store_files())
    skills = store.get_skills()
    assert "testing-anti-patterns.md" in skills["test-driven-development"]
    assert "root-cause-tracing.md" in skills["systematic-debugging"]
    assert "defense-in-depth.md" in skills["systematic-debugging"]
