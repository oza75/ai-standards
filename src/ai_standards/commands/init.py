from pathlib import Path

import typer

from ai_standards import receipt
from ai_standards.commands import sync as sync_cmd
from ai_standards.gitignore import GitignoreManager
from ai_standards.store import CanonicalStore, NotInstalledError


def run(
    project_dir: Path,
    store_dir: Path,
    manifest_path: Path,
    flags: set[str],
) -> None:
    try:
        store = CanonicalStore(store_dir, manifest_path)
    except NotInstalledError:
        typer.echo("Not installed. Run `ai-standards install` first.", err=True)
        raise typer.Exit(1)

    languages = sync_cmd.resolve_languages(project_dir, flags)
    written = sync_cmd.deploy(project_dir, store, languages)

    # Gitignore everything the tool deploys, plus its receipt.
    GitignoreManager.add_paths(
        project_dir / ".gitignore", written + [receipt.RECEIPT_REL]
    )
