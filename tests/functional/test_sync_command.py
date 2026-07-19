"""Functional tests for the sync command."""

import tempfile
from pathlib import Path

import pytest
import typer

from ai_standards import receipt
from ai_standards.commands.sync import run

REPO_ROOT = Path(__file__).parent.parent.parent
STORE_DIR = REPO_ROOT
MANIFEST_PATH = REPO_ROOT / "layers" / "manifest.json"


def test_sync_restores_mutated_file() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)
        (project_dir / "pyproject.toml").write_text(
            "[project]\nname = 'test'\n", encoding="utf-8"
        )

        run(project_dir, STORE_DIR, MANIFEST_PATH)
        original = (project_dir / "CLAUDE.local.md").read_bytes()

        (project_dir / "CLAUDE.local.md").write_bytes(b"mutated content")

        run(project_dir, STORE_DIR, MANIFEST_PATH)

        assert (project_dir / "CLAUDE.local.md").read_bytes() == original


def test_sync_not_installed_error(capsys: pytest.CaptureFixture[str]) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)
        non_existent = project_dir / ".ai-standards"

        with pytest.raises(typer.Exit) as exc_info:
            run(project_dir, non_existent, MANIFEST_PATH)

        assert exc_info.value.exit_code == 1
        captured = capsys.readouterr()
        assert "ai-standards install" in captured.err


def test_sync_migrates_old_flat_layout_and_writes_receipt() -> None:
    """A pre-receipt project has its old flat skill layout reconciled away."""
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)

        # Simulate an old deployment: a flat skill path (in DEFAULT_DEPLOYED),
        # no receipt on disk.
        old_flat = project_dir / ".claude" / "skills" / "plan-task" / "SKILL.md"
        old_flat.parent.mkdir(parents=True, exist_ok=True)
        old_flat.write_text("stale flat skill", encoding="utf-8")
        assert ".claude/skills/plan-task/SKILL.md" in receipt.DEFAULT_DEPLOYED
        assert not (project_dir / receipt.RECEIPT_REL).exists()

        run(project_dir, STORE_DIR, MANIFEST_PATH)

        # The old flat path is gone; the new flat workflow-namespaced path is
        # deployed (hyphenated, one level deep so Claude Code discovers it).
        assert not old_flat.exists()
        assert (
            project_dir / ".claude" / "skills" / "workflow-a-plan-task" / "SKILL.md"
        ).exists()

        # A receipt now records what was deployed.
        assert (project_dir / receipt.RECEIPT_REL).exists()
        recorded = receipt.load_deployed(project_dir)
        assert ".claude/skills/workflow-a-plan-task/SKILL.md" in recorded
        assert ".claude/skills/plan-task/SKILL.md" not in recorded


def test_sync_does_not_touch_gitignore() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)
        gitignore = project_dir / ".gitignore"
        gitignore.write_text("*.pyc\n", encoding="utf-8")
        before = gitignore.read_bytes()

        run(project_dir, STORE_DIR, MANIFEST_PATH)

        assert gitignore.read_bytes() == before
