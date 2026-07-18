from pathlib import Path

from ai_standards.mcp import context7_server, merge_mcp_server


class ClaudeCodeAdapter:
    """Deploys Claude Code's native files.

    Claude Code reads `CLAUDE.local.md` (gitignored personal layer), Skills under
    `.claude/skills/<name>/SKILL.md`, and subagents under `.claude/agents/<name>.md`.
    Skills and agents are deployed **namespaced by workflow** — a workflow skill
    lands at `.claude/skills/workflow-b/<name>/` (invoked as
    `/workflow-b:<name>`) and a workflow agent at `.claude/agents/workflow-a/<name>.md`;
    base skills stay flat. Claude Code does not read `AGENTS.md` natively, so the
    universal layer is pulled in via the `@AGENTS.md` import on the first line of
    CLAUDE.local.md. `AGENTS.md` itself is written by SharedAdapter.
    """

    @staticmethod
    def run(
        project_dir: Path,
        layers: dict[str, str],
        skills: dict[str, dict[str, str]],
        agents: dict[str, str] | None = None,
    ) -> list[str]:
        lang_layers = [layers[k] for k in sorted(k for k in layers if k != "universal")]
        parts: list[str] = ["@AGENTS.md"] + [p.rstrip() for p in lang_layers]
        (project_dir / "CLAUDE.local.md").write_text(
            "\n\n".join(parts) + "\n", encoding="utf-8"
        )

        written = ["CLAUDE.local.md"]

        for name, files in skills.items():
            skill_dir = project_dir / ".claude" / "skills" / name
            for inner, content in files.items():
                dest = skill_dir / inner
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(content, encoding="utf-8")
                written.append(f".claude/skills/{name}/{inner}")

        for deploy_rel, content in (agents or {}).items():
            dest = project_dir / ".claude" / "agents" / deploy_rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")
            written.append(f".claude/agents/{deploy_rel}")

        merge_mcp_server(
            project_dir / ".mcp.json",
            "mcpServers",
            "context7",
            context7_server(include_type=True),
        )
        written.append(".mcp.json")

        return written
