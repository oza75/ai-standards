# Base library — index and how it is built

The base library is the librarian's first stop: curated, stable knowledge it
reads before reaching for the web. There are **two kinds** of reference file, and
they are authored differently. Do not confuse them.

## The two kinds

### Article reference — for stable knowledge

A **full article**: the complete knowledge on a topic, authored to Claude
skill-reference conventions. It is the raw material the librarian reads and then
*digests from* — it is **not** itself a digest. Do not compress an article into an
answer; that shrinks the knowledge the librarian needs.

Article references (stable, established material):

| File | Covers | Authoritative origin → reachable source |
|------|--------|------------------------------------------|
| `design-patterns.md` | GoF creational / structural / behavioral | Gang of Four → refactoring.guru |
| `design-principles.md` | SOLID, DRY, KISS, YAGNI, Law of Demeter, composition-over-inheritance | Uncle Bob, Fowler → refactoring.guru, martinfowler.com |
| `code-smells-and-refactorings.md` | Fowler's smells + refactoring catalog | Fowler → refactoring.guru, martinfowler.com |
| `architectural-patterns.md` | layered, hexagonal, clean, MVC/MVVM, event-driven, CQRS, event sourcing, repository | Fowler, Uncle Bob → martinfowler.com |
| `domain-driven-design.md` | entities, value objects, aggregates, bounded contexts | Eric Evans → martinfowler.com |
| `system-design.md` | caching, load balancing, replication, sharding, CAP, queues, rate limiting, idempotency, indexing, estimation | Kleppmann (DDIA) → System Design Primer |
| `patterns-dev.md` | web / app patterns (rendering, performance, React) | patterns.dev |

### Retrieval-guide reference — for large / fast-moving docs

Cloud, IaC, and Kubernetes docs are too large and change too fast to hold in a
file. These references do **not** contain the docs — they tell the agent **how to
fetch the current ones**. Structure each as:

1. **Canonical sources** — the official doc homes (with any `/llms.txt`).
2. **How to retrieve** — check `/llms.txt` first → Context7 or a relevant MCP
   server → web search. Never recite volatile detail from memory.
3. **Orientation map** — the stable list of subtopics to look for, so the agent
   knows what to fetch without the file going stale on specifics.

Retrieval-guide references:

| File | Covers | Canonical sources |
|------|--------|-------------------|
| `cloud.md` | cloud architecture, well-architected pillars | Azure Architecture Center, AWS Well-Architected, Google Cloud Architecture |
| `iac.md` | Terraform / Pulumi / OpenTofu | HashiCorp docs (+ Terraform MCP), Pulumi docs |
| `kubernetes.md` | production Kubernetes | kubernetes.io, CNCF resources |

## How article references are built (the pipeline)

Run once per topic, with subagents, and commit the result as content:

1. **Fetch the real source** (web fetch / browser) — the canonical free rendering
   for that origin (e.g. refactoring.guru for GoF patterns). Never author from
   model memory; the whole point is that the content is grounded in the source.
2. **Author the full article.** Where the source is openly licensed, lift it into
   the reference and tune it to skill conventions. Where it is not, author the
   complete article in our own words — still full-length and faithful, **not** a
   summary. Keep the source link.
3. **Follow Claude skill-reference conventions** — a real article a reader learns
   from, organized for the librarian to read and cite.

## How retrieval-guides are built

No fetching of volatile content — author the three sections above (canonical
sources, how-to-retrieve, orientation map) from the stable shape of the domain,
and point every specific lookup at live retrieval (`/llms.txt`, Context7, MCP,
web search).

## Scope note

Building all of this is a large, ongoing content effort — it is **phased**, not
stubbed. Seed the highest-value article references first (`design-patterns`,
`design-principles`, `code-smells-and-refactorings` — the pre-AI research core),
and grow the rest over time. Seeded substantively; never a placeholder.
