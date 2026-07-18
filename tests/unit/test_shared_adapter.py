import tempfile
from pathlib import Path

from ai_standards.adapters.shared import SharedAdapter

_UNIVERSAL = "# Universal\n\nUniversal coding standards."
_PYTHON = "# Python\n\nPython-specific standards."
_WORKFLOW_UNIVERSALS = {
    "workflow-a": "# Workflow A\n\nStory-driven process.",
    "workflow-b": "# Workflow B\n\nDesign-first process.",
}


def test_writes_agents_md() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)

        SharedAdapter.run(project_dir, {"universal": _UNIVERSAL}, {})

        assert (project_dir / "AGENTS.md").exists()


def test_agents_md_has_universal_content() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)

        SharedAdapter.run(project_dir, {"universal": _UNIVERSAL}, {})

        content = (project_dir / "AGENTS.md").read_text(encoding="utf-8")
        assert _UNIVERSAL in content


def test_agents_md_excludes_language_layers() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)

        SharedAdapter.run(project_dir, {"universal": _UNIVERSAL, "python": _PYTHON}, {})

        content = (project_dir / "AGENTS.md").read_text(encoding="utf-8")
        assert _PYTHON not in content


def test_writes_workflow_universals_under_ai_standards() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)

        SharedAdapter.run(project_dir, {"universal": _UNIVERSAL}, _WORKFLOW_UNIVERSALS)

        for workflow, content in _WORKFLOW_UNIVERSALS.items():
            dest = project_dir / ".ai-standards" / f"{workflow}.md"
            assert dest.exists(), f"missing {dest}"
            assert dest.read_text(encoding="utf-8") == content


def test_returns_all_written_paths() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)

        result = SharedAdapter.run(
            project_dir, {"universal": _UNIVERSAL}, _WORKFLOW_UNIVERSALS
        )

        assert "AGENTS.md" in result
        assert ".ai-standards/workflow-a.md" in result
        assert ".ai-standards/workflow-b.md" in result


def test_returns_only_agents_md_when_no_workflow_universals() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)

        result = SharedAdapter.run(project_dir, {"universal": _UNIVERSAL}, {})

        assert result == ["AGENTS.md"]
        assert not (project_dir / ".ai-standards").exists()


def test_gitignore_not_touched() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)

        SharedAdapter.run(project_dir, {"universal": _UNIVERSAL}, _WORKFLOW_UNIVERSALS)

        assert not (project_dir / ".gitignore").exists()


def test_rerun_overwrites_cleanly() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)

        SharedAdapter.run(project_dir, {"universal": _UNIVERSAL}, _WORKFLOW_UNIVERSALS)
        first = (project_dir / "AGENTS.md").read_bytes()
        SharedAdapter.run(project_dir, {"universal": _UNIVERSAL}, _WORKFLOW_UNIVERSALS)
        second = (project_dir / "AGENTS.md").read_bytes()

        assert first == second
