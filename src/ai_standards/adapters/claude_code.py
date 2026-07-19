from pathlib import Path

from ai_standards.mcp import context7_server, merge_mcp_server


class ClaudeCodeAdapter:
    """Deploys Claude Code's native files.

    Claude Code reads `CLAUDE.local.md` (gitignored personal layer), Skills under
    `.claude/skills/<name>/SKILL.md`, and subagents under `.claude/agents/<name>.md`.
    Workflow skills are namespaced with a **flat** hyphenated name — a workflow
    skill lands at `.claude/skills/workflow-b-<name>/` (invoked
    `/workflow-b-<name>`); Claude Code only discovers skills one level deep, so a
    nested group folder would be invisible. Agents, by contrast, are discovered
    recursively, so a workflow agent nests at `.claude/agents/workflow-a/<name>.md`
    (identified by its `name:` frontmatter, not its path). Base skills stay flat.
    Claude Code does not read `AGENTS.md` natively, so the universal layer is
    pulled in via the `@AGENTS.md` import on the first line of CLAUDE.local.md.
    `AGENTS.md` itself is written by SharedAdapter.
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
