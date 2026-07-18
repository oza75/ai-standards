"""Unit tests for the deploy receipt and stale-file reconciliation."""

import json
import tempfile
from pathlib import Path

from ai_standards import receipt


def test_default_deployed_contains_old_flat_skill_paths() -> None:
    # Projects predating receipts had skills deployed flat, per tool root.
    assert ".claude/skills/plan-task/SKILL.md" in receipt.DEFAULT_DEPLOYED
    assert ".cursor/skills/plan-task/SKILL.md" in receipt.DEFAULT_DEPLOYED
    assert ".github/skills/plan-task/SKILL.md" in receipt.DEFAULT_DEPLOYED
    # And the flat agent + shared entry points.
    assert ".claude/agents/reviewer.md" in receipt.DEFAULT_DEPLOYED
    assert ".github/agents/reviewer.agent.md" in receipt.DEFAULT_DEPLOYED
    assert "AGENTS.md" in receipt.DEFAULT_DEPLOYED


def test_write_load_roundtrip() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)
        files = ["AGENTS.md", ".claude/skills/workflow-a/plan-task/SKILL.md"]

        receipt.write_deployed(project_dir, "abc123", files)

        assert (project_dir / receipt.RECEIPT_REL).exists()
        loaded = receipt.load_deployed(project_dir)
        assert sorted(loaded) == sorted(files)

        # The recorded version is persisted alongside the files.
        data = json.loads(
            (project_dir / receipt.RECEIPT_REL).read_text(encoding="utf-8")
        )
        assert data["version"] == "abc123"


def test_load_falls_back_to_default_without_receipt() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)
        # No receipt on disk → the legacy layout is assumed.
        assert receipt.load_deployed(project_dir) == list(receipt.DEFAULT_DEPLOYED)


def test_load_falls_back_to_default_on_corrupt_receipt() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)
        r = project_dir / receipt.RECEIPT_REL
        r.parent.mkdir(parents=True, exist_ok=True)
        r.write_text("{not json", encoding="utf-8")
        assert receipt.load_deployed(project_dir) == list(receipt.DEFAULT_DEPLOYED)


def test_reconcile_removes_stale_prunes_dir_and_spares_user_file() -> None:
    """The safety-critical path: remove what the tool deployed, touch nothing else."""
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)

        stale = project_dir / ".claude" / "skills" / "plan-task" / "SKILL.md"
        user_own = project_dir / ".claude" / "skills" / "my-own" / "SKILL.md"
        keep = project_dir / "AGENTS.md"
        for f in (stale, user_own, keep):
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text("x", encoding="utf-8")

        previous = [
            ".claude/skills/plan-task/SKILL.md",
            "AGENTS.md",
        ]
        current = [
            "AGENTS.md",
            ".claude/skills/workflow-a/plan-task/SKILL.md",
        ]

        removed = receipt.reconcile(project_dir, previous, current)

        # The stale file (deployed before, gone now) is removed...
        assert ".claude/skills/plan-task/SKILL.md" in removed
        assert not stale.exists()
        # ...and its now-empty directory is pruned.
        assert not stale.parent.exists()

        # A file the tool never recorded is never touched, even under the same root.
        assert user_own.exists()
        assert user_own.parent.exists()

        # A file still in the current set is left alone.
        assert keep.exists()
        assert removed == [".claude/skills/plan-task/SKILL.md"]


def test_reconcile_ignores_stale_entries_not_on_disk() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)
        # previous lists a file that was already deleted by the user.
        removed = receipt.reconcile(project_dir, [".claude/gone.md"], [])
        assert removed == []
