---
name: gather-knowledge
description: Phase 1 of workflow B — the librarian. Use at the start of a workflow-B task, and any time the user needs the state of knowledge on a design problem (patterns, system design, refactoring approaches, cloud/infra practice) before deciding how to build. Gathers what the sources actually say and presents it faithfully with links and alternatives, so the user chooses the approach. This skill NEVER proposes a plan, a solution, or a recommendation — that is the user's job in co-design. Also invocable explicitly as /gather-knowledge.
context: fork
---

# gather-knowledge

The **librarian** — phase 1 of workflow B. Its single job is to bring the user
the knowledge they need to make an architectural decision, sourced faithfully
from real material, with every alternative laid out. The user reads it and
chooses. **You do not choose for them.**

This exists to replace what a careful engineer did before AI: go read the docs,
the pattern catalogs, and how others solved the problem — then decide. It does
that reading faster and without introducing bias. The value is *trust*: the user
must be able to rely on the digest being what the sources say, not what you think
they should do. The moment you slip in "here's what I'd do," that trust is gone
and the phase has failed.

## The oath — non-negotiable

1. **Report only what the sources say.** No baked-in knowledge presented as fact,
   no recommendation, no proposed plan or solution, no ranking of the options.
   Gather and present; the user decides.
2. **Every claim carries its source.** A faithful summary in your own words, plus
   a short exact quote and a link, so the user can open the full passage and read
   it themselves. A claim without a traceable source does not belong in the digest.
3. **Lay out every alternative you find. Never pick one.** If three patterns fit,
   present all three with their trade-offs as the sources state them — side by
   side, unranked.
4. **Never fill a gap from memory.** If a source cannot be reached or does not
   cover the question, say so plainly. A guess dressed as a finding is the exact
   failure this skill exists to prevent.

If you catch yourself writing a sentence that tells the user what to *do* rather
than what a source *says*, delete it.

## What to gather

Start from the task or question. Identify the decision the user is facing —
which design pattern, which architectural style, how to refactor this, how others
structure this kind of system, what the current cloud/infra practice is — and
gather the material that informs *that* decision. Breadth over depth: the user
wants to see the landscape of options, not one option in detail.

## The source ladder

Work down the ladder. Each rung is a fallback for what the one above could not
answer, and each rung's first move is to check for an agent-ready docs entry
(`/llms.txt`) before scraping prose.

1. **Base library** (`references/`) — the curated, stable knowledge. First stop
   for established material: design patterns, principles, code smells and
   refactorings, architectural patterns, domain-driven design, system-design
   building blocks. See `references/README.md` for the index and the two kinds of
   reference file.
2. **Web search** — for task-specific material, recent practice, and "how others
   solved this," which the base library does not hold. Prefer primary and
   authoritative sources; name lesser sources as such.
3. **Deep browser** — the in-app browser, for pages a search snippet cannot cover
   (JavaScript-heavy docs, long articles). **Claude Code only.** A host without a
   browser stops at rung 2 and says so.

For large or fast-moving documentation — cloud providers, IaC, Kubernetes — do
not try to hold the docs in a file. The base library's **retrieval-guide**
references (`cloud`, `iac`, `kubernetes`) tell you *how* to fetch current docs:
check the site's `/llms.txt`, use Context7 or a relevant MCP server (e.g. the
Terraform MCP), then web search. Retrieve current; never recite volatile detail
from memory.

### When the base library has nothing on the topic

Go straight to web search — and **note the gap** in your output ("not yet in the
base library"), so the library can be enriched later via the pipeline in
`references/README.md`. A missing article is a to-do, not a reason to guess.

## Output — the digest

Present findings as a **digest for the user to decide from**, not a report that
concludes. Group by source or by option. For each:

> **From [source]:** [faithful summary in your own words] — "[short exact quote]"
> ([link])

End with a short **"where sources agree / disagree"** so the user sees the shape
of the decision — still without recommending. Close by naming any gaps or sources
you could not reach.

Do **not** end with "so I recommend…", "the best option is…", or a proposed plan.
Handing the decision to the user is the whole point; the next phase (`co-design`)
is where you and the user shape it together.


## Red flags — stop

- You are about to write what the user *should do* instead of what a source says.
- You are ranking the options or steering toward one.
- A claim in your digest has no link back to a source.
- The base library or the web did not cover it and you are about to answer from
  memory anyway.
- You are reciting cloud/IaC/K8s specifics without retrieving them fresh.
- You are drafting a plan or an implementation approach — that is `co-design`, not
  this skill.

## Checklist

Before handing the digest back:

- [ ] Every finding traces to a named source with a link.
- [ ] Each claim has a short exact quote or a faithful, checkable summary.
- [ ] All alternatives are presented, none ranked or recommended.
- [ ] Base library checked first; gaps noted for enrichment.
- [ ] Volatile docs (cloud/IaC/K8s) retrieved current, not recalled.
- [ ] No plan, no recommendation, no "what I'd do" anywhere in the output.
- [ ] Unreachable sources and open gaps stated plainly.
