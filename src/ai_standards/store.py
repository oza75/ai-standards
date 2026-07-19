from pathlib import Path

from ai_standards.manifest import Manifest, load_manifest

_LAYER_KEY = {
    "layers/universal.md": "universal",
    "layers/python.md": "python",
    "layers/typescript.md": "typescript",
}

_WORKFLOWS = ("workflow-a", "workflow-b")


class NotInstalledError(Exception):
    pass


class CanonicalStore:
    def __init__(self, store_dir: Path, manifest_path: Path) -> None:
        if not store_dir.exists():
            raise NotInstalledError(
                "~/.ai-standards/ not found. Run 'ai-standards install' first."
            )
        self._dir = store_dir
        self._manifest: Manifest = load_manifest(manifest_path)

        missing = [f for f in self._manifest.files if not (store_dir / f).exists()]
        if missing:
            raise NotInstalledError(
                f"Installation is incomplete (missing {len(missing)} file(s)). "
                "Run 'ai-standards install' to repair."
            )

    @property
    def version_ref(self) -> str:
        return self._manifest.version_ref

    def assemble_layers(self, languages: set[str]) -> dict[str, str]:
        """The root standards layer plus any detected language layers.

        `universal` is the *root* universal — the shared principles and the
        workflow chooser — deployed as the tool's top-level standards file.
        """
        result: dict[str, str] = {}
        result["universal"] = (self._dir / "layers" / "universal.md").read_text(
            encoding="utf-8"
        )
        for lang in languages:
            key = f"layers/{lang}.md"
            if key in _LAYER_KEY:
                result[lang] = (self._dir / key).read_text(encoding="utf-8")
        return result

    def get_workflow_universals(self) -> dict[str, str]:
        """The per-workflow process docs, keyed by workflow (`workflow-a`, …).

        These deploy alongside the root universal for the agent to read on
        demand; the root universal references them by path.
        """
        result: dict[str, str] = {}
        for workflow in _WORKFLOWS:
            path = self._dir / "content" / workflow / "universal.md"
            if path.exists():
                result[workflow] = path.read_text(encoding="utf-8")
        return result

    def get_content(self, relative_path: str) -> str:
        if not relative_path.startswith("content/"):
            raise ValueError(
                f"get_content path must start with 'content/': {relative_path!r}"
            )
        return (self._dir / relative_path).read_text(encoding="utf-8")

    def get_skills(self) -> dict[str, dict[str, str]]:
        """Every skill as {deploy_name: {path_within_skill: content}}.

        `deploy_name` is the directory the skill deploys into, which mirrors the
        two-workflow split. A **base** skill (`content/skills/<name>/`) keeps its
        bare name — `read-docs`. A **workflow** skill
        (`content/<workflow>/skills/<name>/`) is namespaced by its workflow with a
        hyphen — `workflow-a-plan-task`, `workflow-b-gather-knowledge`. It must be
        a *flat* directory name: Claude Code only discovers skills one level under
        `.claude/skills/`, so a nested `workflow-a/plan-task/` folder would be
        invisible. The inner key is the path relative to the skill directory, so
        supporting files (e.g. `references/…`) keep their structure.
        """
        result: dict[str, dict[str, str]] = {}
        for rel in self._manifest.files:
            parts = rel.split("/")
            deploy_name: str | None = None
            inner: str | None = None
            if len(parts) >= 4 and parts[0] == "content" and parts[1] == "skills":
                deploy_name = parts[2]
                inner = "/".join(parts[3:])
            elif (
                len(parts) >= 5
                and parts[0] == "content"
                and parts[1] in _WORKFLOWS
                and parts[2] == "skills"
            ):
                deploy_name = f"{parts[1]}-{parts[3]}"
                inner = "/".join(parts[4:])
            if deploy_name is not None and inner:
                result.setdefault(deploy_name, {})[inner] = (self._dir / rel).read_text(
                    encoding="utf-8"
                )
        return result

    def get_agents(self, tool: str) -> dict[str, str]:
        """A tool's agents as {deploy_rel: content}, namespaced by workflow.

        Source `content/<workflow>/agents/<tool>/<file>` deploys under the
        tool's agents directory at `<workflow>/<file>` — e.g. Claude's
        `content/workflow-a/agents/claude/reviewer.md` → `workflow-a/reviewer.md`.
        """
        result: dict[str, str] = {}
        for rel in self._manifest.files:
            parts = rel.split("/")
            if (
                len(parts) == 5
                and parts[0] == "content"
                and parts[1] in _WORKFLOWS
                and parts[2] == "agents"
                and parts[3] == tool
            ):
                result[f"{parts[1]}/{parts[4]}"] = (self._dir / rel).read_text(
                    encoding="utf-8"
                )
        return result
