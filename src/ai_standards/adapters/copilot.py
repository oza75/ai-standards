from pathlib import Path

from ai_standards.mcp import context7_server, merge_mcp_server

# Pinned from pre-coding gate: GitHub Copilot bare-name tool reference,
# retrieved 2026-06-24 (https://docs.github.com/en/copilot/reference/custom-agents-configuration).
# Authoritative over VS Code namespaced format for .github/agents/*.agent.md files.
REVIEWER_AGENT_TOOLS: list[str] = ["read", "search"]


class CopilotAdapter:
    """Deploys GitHub Copilot's native files.

    `copilot-instructions.md` carries the root universal. Skills deploy under
    `.github/skills/<name>/` with a flat hyphenated workflow name
    (`workflow-b-<name>`), matching the other tools; agents deploy under
    `.github/agents/<rel>` nested by workflow (`workflow-b/<name>`). Base skills
    flat.
    """

    @staticmethod
    def run(
        project_dir: Path,
        layers: dict[str, str],
        skills: dict[str, dict[str, str]],
        agents: dict[str, str] | None = None,
    ) -> list[str]:
        github_dir = project_dir / ".github"

        ci = github_dir / "copilot-instructions.md"
        ci.parent.mkdir(parents=True, exist_ok=True)
        ci.write_text(layers["universal"], encoding="utf-8")
        written: list[str] = [".github/copilot-instructions.md"]

        for deploy_rel, content in (agents or {}).items():
            dest = github_dir / "agents" / deploy_rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")
            written.append(f".github/agents/{deploy_rel}")

        # Copilot supports the cross-tool Agent Skills standard: multi-file
        # SKILL.md skills under .github/skills/<name>/, model-invoked by their
        # description, with supporting files loaded on demand.
        skills_root = github_dir / "skills"
        for name, files in skills.items():
            skill_dir = skills_root / name
            for inner, content in files.items():
                dest = skill_dir / inner
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(content, encoding="utf-8")
                written.append(f".github/skills/{name}/{inner}")

        # VS Code uses the top-level key `servers` (not `mcpServers`) and requires
        # `type` on each entry.
        merge_mcp_server(
            project_dir / ".vscode" / "mcp.json",
            "servers",
            "context7",
            context7_server(include_type=True),
        )
        written.append(".vscode/mcp.json")

        return written
