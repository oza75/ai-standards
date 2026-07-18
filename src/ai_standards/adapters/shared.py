from pathlib import Path


class SharedAdapter:
    """Writes the cross-tool standards files every AI tool reads.

    `AGENTS.md` is the shared entry point (the *root* universal — principles plus
    the workflow chooser): Cursor and GitHub Copilot read it natively, and Claude
    Code imports it via `@AGENTS.md`. The per-workflow process docs deploy under
    `.ai-standards/` — the root universal references them by path so the agent
    reads the active workflow's process on demand. Owned here, not by any single
    tool's adapter, so their creation is explicit rather than a side effect.
    """

    @staticmethod
    def run(
        project_dir: Path,
        layers: dict[str, str],
        workflow_universals: dict[str, str],
    ) -> list[str]:
        (project_dir / "AGENTS.md").write_text(
            layers.get("universal", ""), encoding="utf-8"
        )
        written = ["AGENTS.md"]

        std_dir = project_dir / ".ai-standards"
        for workflow, content in workflow_universals.items():
            std_dir.mkdir(parents=True, exist_ok=True)
            (std_dir / f"{workflow}.md").write_text(content, encoding="utf-8")
            written.append(f".ai-standards/{workflow}.md")

        return written
