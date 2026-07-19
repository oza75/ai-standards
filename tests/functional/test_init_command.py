"""Functional tests for the init command."""

import importlib.resources
import json
import tempfile
from pathlib import Path

import pytest
import typer

from ai_standards.commands.init import run

REPO_ROOT = Path(__file__).parent.parent.parent
STORE_DIR = REPO_ROOT
MANIFEST_PATH = REPO_ROOT / "layers" / "manifest.json"

_WORKFLOWS = ("workflow-a", "workflow-b")


def _manifest_files() -> list[str]:
    files = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))["files"]
    return [str(f) for f in files]


def _skill_deploy_map() -> dict[str, list[str]]:
    """{deploy_name: [inner path, ...]} mirroring how the store groups skills.

    Base skills (content/skills/<name>/…) keep their bare name; workflow skills
    (content/<workflow>/skills/<name>/…) are namespaced flat as
    ``<workflow>-<name>`` (hyphen, one level deep so Claude Code discovers them).
    """
    result: dict[str, list[str]] = {}
    for rel in _manifest_files():
        parts = rel.split("/")
        if len(parts) >= 4 and parts[:2] == ["content", "skills"]:
            deploy, inner = parts[2], "/".join(parts[3:])
        elif (
            len(parts) >= 5
            and parts[0] == "content"
            and parts[1] in _WORKFLOWS
            and parts[2] == "skills"
        ):
            deploy, inner = f"{parts[1]}-{parts[3]}", "/".join(parts[4:])
        else:
            continue
        result.setdefault(deploy, []).append(inner)
    return result


# {deploy_name: [inner, ...]} — the exact per-skill file layout to deploy.
_SKILL_DEPLOY = _skill_deploy_map()

# Agents deploy namespaced by workflow: content/<wf>/agents/<tool>/<file>
# → .claude/agents/<wf>/<file> and .github/agents/<wf>/<file>.
_CLAUDE_AGENTS = [".claude/agents/workflow-a/reviewer.md"]
_COPILOT_AGENTS = [".github/agents/workflow-a/reviewer.agent.md"]

# MCP config files (Context7) — one per tool, different paths/keys
_MCP_FILES = [".mcp.json", ".cursor/mcp.json", ".vscode/mcp.json"]

# Per-workflow process docs written under .ai-standards/ by SharedAdapter.
_WORKFLOW_UNIVERSALS = [f".ai-standards/{wf}.md" for wf in _WORKFLOWS]


def _skill_paths(root: str) -> list[str]:
    return [
        f"{root}/{deploy}/{inner}"
        for deploy, inners in _SKILL_DEPLOY.items()
        for inner in inners
    ]


# Files that must exist on disk after init
_EXPECTED_DEPLOYED_FILES = (
    ["AGENTS.md", "CLAUDE.local.md"]
    + _WORKFLOW_UNIVERSALS
    + _CLAUDE_AGENTS
    + _skill_paths(".claude/skills")
    + _skill_paths(".cursor/skills")
    + [".github/copilot-instructions.md"]
    + _COPILOT_AGENTS
    + _skill_paths(".github/skills")
    + _MCP_FILES
)

# init gitignores everything it deploys plus the receipt; assert the deployed set.
_EXPECTED_GITIGNORE_ENTRIES = _EXPECTED_DEPLOYED_FILES


def test_init_creates_all_adapter_files() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)

        run(project_dir, STORE_DIR, MANIFEST_PATH, set())

        for rel in _EXPECTED_DEPLOYED_FILES:
            assert (project_dir / rel).exists(), f"Missing: {rel}"


def test_init_gitignores_all_files() -> None:
    # No .git → falls back to the tracked .gitignore.
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)

        run(project_dir, STORE_DIR, MANIFEST_PATH, set())

        gitignore = (project_dir / ".gitignore").read_text(encoding="utf-8")
        for entry in _EXPECTED_GITIGNORE_ENTRIES:
            assert entry in gitignore, f".gitignore missing: {entry}"


def test_init_uses_git_info_exclude_in_a_repo() -> None:
    # In a git repo the ignore block goes to the local, uncommitted
    # .git/info/exclude and leaves the tracked .gitignore untouched.
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)
        (project_dir / ".git").mkdir()

        run(project_dir, STORE_DIR, MANIFEST_PATH, set())

        exclude = (project_dir / ".git" / "info" / "exclude").read_text(
            encoding="utf-8"
        )
        for entry in _EXPECTED_GITIGNORE_ENTRIES:
            assert entry in exclude, f".git/info/exclude missing: {entry}"
        assert ".ai-standards/deployed.json" in exclude
        assert not (project_dir / ".gitignore").exists()


def test_init_sweeps_stale_block_from_tracked_gitignore() -> None:
    # A project deployed by a pre-exclude version has the managed block in its
    # tracked .gitignore; init in a repo moves it to exclude and cleans the old.
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)
        (project_dir / ".git").mkdir()
        (project_dir / ".gitignore").write_text(
            "# BEGIN ai-standards\nCLAUDE.local.md\n# END ai-standards\n*.pyc\n",
            encoding="utf-8",
        )

        run(project_dir, STORE_DIR, MANIFEST_PATH, set())

        gitignore = (project_dir / ".gitignore").read_text(encoding="utf-8")
        assert "# BEGIN ai-standards" not in gitignore
        assert "*.pyc" in gitignore  # unrelated entries are preserved
        exclude = (project_dir / ".git" / "info" / "exclude").read_text(
            encoding="utf-8"
        )
        assert "CLAUDE.local.md" in exclude


def test_init_python_flag_forces_python_layer() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)

        run(project_dir, STORE_DIR, MANIFEST_PATH, {"python"})

        claude_local = (project_dir / "CLAUDE.local.md").read_text(encoding="utf-8")
        assert "## Typing" in claude_local, "CLAUDE.local.md missing Python layer"
        assert (project_dir / ".cursor" / "rules" / "python.mdc").exists()


def test_init_not_installed_error(capsys: pytest.CaptureFixture[str]) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)
        non_existent = project_dir / ".ai-standards"

        with pytest.raises(typer.Exit) as exc_info:
            run(project_dir, non_existent, MANIFEST_PATH, set())

        assert exc_info.value.exit_code == 1
        captured = capsys.readouterr()
        assert "ai-standards install" in captured.err


def test_init_typescript_warning(capsys: pytest.CaptureFixture[str]) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)
        pkg = {
            "name": "test",
            "dependencies": {"typescript": "^5.0.0"},
        }
        (project_dir / "package.json").write_text(json.dumps(pkg), encoding="utf-8")

        run(project_dir, STORE_DIR, MANIFEST_PATH, set())

        captured = capsys.readouterr()
        assert "no adapter" in captured.out
        assert (project_dir / "CLAUDE.local.md").exists()
        assert not (project_dir / ".cursor" / "rules" / "python.mdc").exists()


def test_init_idempotent() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)

        run(project_dir, STORE_DIR, MANIFEST_PATH, {"python"})
        files_first = {
            rel: (project_dir / rel).read_bytes() for rel in _EXPECTED_DEPLOYED_FILES
        }
        gitignore_first = (project_dir / ".gitignore").read_text(encoding="utf-8")

        run(project_dir, STORE_DIR, MANIFEST_PATH, {"python"})
        for rel in _EXPECTED_DEPLOYED_FILES:
            assert (project_dir / rel).read_bytes() == files_first[rel], (
                f"Content changed on re-run: {rel}"
            )
        gitignore_second = (project_dir / ".gitignore").read_text(encoding="utf-8")
        assert gitignore_first == gitignore_second, ".gitignore changed on re-run"


def test_bundled_manifest_matches_source_manifest() -> None:
    ref = importlib.resources.files("ai_standards") / "manifest.json"
    with importlib.resources.as_file(ref) as bundled:
        assert bundled.read_bytes() == MANIFEST_PATH.read_bytes()


def test_init_python_and_typescript_flags_together(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)

        run(project_dir, STORE_DIR, MANIFEST_PATH, {"python", "typescript"})

        captured = capsys.readouterr()
        assert "no adapter" in captured.out
        assert (project_dir / ".cursor" / "rules" / "python.mdc").exists()


def test_init_deploys_skills_to_all_three_tools() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        project_dir = Path(tmp)

        run(project_dir, STORE_DIR, MANIFEST_PATH, set())

        assert (
            project_dir / ".claude" / "skills" / "test-driven-development" / "SKILL.md"
        ).exists()
        assert (
            project_dir / ".cursor" / "skills" / "test-driven-development" / "SKILL.md"
        ).exists()
        assert (
            project_dir / ".github" / "skills" / "test-driven-development" / "SKILL.md"
        ).exists()
