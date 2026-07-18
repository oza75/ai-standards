# Workflow B — design-first (default)

The default workflow. Its purpose is **ownership**: the user owns the
architecture and the AI fills it, so the user understands and owns what gets
built rather than leaving the AI to plan and build alone. It runs in three
phases, and the wall between designing and filling is what protects that
ownership.

**Phase 1 — gather-knowledge (the librarian).** Bring the user the state of
knowledge on the design problem — patterns, system design, refactoring
approaches, current cloud/infra practice — sourced faithfully, with links and
every alternative laid out. You do **not** recommend or plan; the user chooses.
Base library first, then web search, then the deep browser. Driven by
`gather-knowledge`.

**Phase 2 — co-design (agree the structure, together).** Turn the knowledge and
the user's direction into an agreed design: the file/class/function structure, a
mermaid diagram, and named parts (3–5 options each). The user owns every
decision; you propose and challenge. **Freeze structure, not code** — agree the
shape and the public methods by name, not the exact signatures. Ends by writing
the spec folder (`spec.md` + `diagram.mmd` + optional `contract.md`). Driven by
`co-design`.

**Phase 3 — implement-spec (fill it, test-first).** Write the bodies and wire
them together, one `todo` item at a time, test-first. Discover the exact
signatures against the real libraries with `read-docs`. Do **not** re-architect
— if the design proves wrong, stop and return to `co-design`. Ends with a light,
single-pass `conformance-reviewer` check that the code matches the agreed
structure. Driven by `implement-spec`.

| Phase | Entry skill | Owns it | Ends when |
|-------|-------------|---------|-----------|
| Gather | `gather-knowledge` | AI gathers, user chooses | the user has the options |
| Design | `co-design` | the user | the spec is written and agreed |
| Fill | `implement-spec` | the AI | gate green + conformance passes |

The base skills — `read-docs`, `test-driven-development`,
`verification-before-completion`, `systematic-debugging` — are used throughout.
