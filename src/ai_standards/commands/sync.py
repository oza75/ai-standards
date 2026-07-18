from pathlib import Path

import typer

from ai_standards import receipt
from ai_standards.adapters.claude_code import ClaudeCodeAdapter
from ai_standards.adapters.copilot import CopilotAdapter
from ai_standards.adapters.cursor import CursorAdapter
from ai_standards.adapters.shared import SharedAdapter
from ai_standards.detector import detect_languages
from ai_standards.store import CanonicalStore, NotInstalledError


def resolve_languages(project_dir: Path, flags: set[str]) -> set[str]:
    languages = detect_languages(project_dir, flags)
    if "typescript" in languages:
        typer.echo(
            "TypeScript detected; no adapter available yet — deploying universal only"
        )
        languages = languages - {"typescript"}
    return languages


def deploy(project_dir: Path, store: CanonicalStore, languages: set[str]) -> list[str]:
    """Run every adapter, reconcile away stale files, record the receipt.

    Returns the files deployed this run (for the caller to gitignore).
    """
    layers = store.assemble_layers(languages)
    skills = store.get_skills()
    workflow_universals = store.get_workflow_universals()

    written: list[str] = []
    written += SharedAdapter.run(project_dir, layers, workflow_universals)
    written += ClaudeCodeAdapter.run(
        project_dir, layers, skills, store.get_agents("claude")
    )
    written += CursorAdapter.run(project_dir, layers, skills)
    written += CopilotAdapter.run(
        project_dir, layers, skills, store.get_agents("copilot")
    )

    new_files = sorted(set(written))
    previous = receipt.load_deployed(project_dir)
    receipt.reconcile(project_dir, previous, new_files)
    receipt.write_deployed(project_dir, store.version_ref, new_files)
    return new_files


def run(
    project_dir: Path,
    store_dir: Path,
    manifest_path: Path,
) -> None:
    try:
        store = CanonicalStore(store_dir, manifest_path)
    except NotInstalledError:
        typer.echo("Not installed. Run `ai-standards install` first.", err=True)
        raise typer.Exit(1)

    languages = resolve_languages(project_dir, set())
    deploy(project_dir, store, languages)
