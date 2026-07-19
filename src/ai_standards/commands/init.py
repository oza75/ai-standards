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

    # Ignore everything the tool deploys, plus its receipt. These are personal
    # standards, not team config, so prefer `.git/info/exclude` — git's local,
    # never-committed ignore file — to keep the shared, tracked `.gitignore`
    # clean. Fall back to `.gitignore` when there's no git repo to hold it.
    paths = written + [receipt.RECEIPT_REL]
    git_dir = project_dir / ".git"
    if git_dir.is_dir():
        target = git_dir / "info" / "exclude"
        target.parent.mkdir(parents=True, exist_ok=True)
        # Sweep away a stale block a pre-exclude version left in the tracked file.
        GitignoreManager.remove_block(project_dir / ".gitignore")
    else:
        target = project_dir / ".gitignore"
    GitignoreManager.add_paths(target, paths)
