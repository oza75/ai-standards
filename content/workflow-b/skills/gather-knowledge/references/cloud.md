# Cloud architecture — retrieval guide

Cloud docs are enormous and change constantly — SKUs, quotas, limits,
pricing, and CLI flags shift week to week. This file is **not** an article.
It tells an agent **how to fetch current cloud-architecture knowledge**, plus
a stable orientation map (the well-architected pillars and the design-pattern
catalog) that changes slowly enough to hold here.

Rule of thumb: use this file to know *what exists and where to look*, then go
fetch the specifics live. Never quote a volatile number from this file or from
memory.

## 1. Canonical sources

The three official doc homes. Each cloud publishes a "well-architected"
framework plus a broader architecture center.

| Cloud | Well-Architected framework | Architecture center |
|-------|----------------------------|---------------------|
| Azure | Azure Well-Architected Framework — `https://learn.microsoft.com/azure/well-architected/` | Azure Architecture Center — `https://learn.microsoft.com/azure/architecture/` |
| AWS   | AWS Well-Architected — `https://aws.amazon.com/architecture/well-architected/` | AWS Architecture Center — `https://aws.amazon.com/architecture/` |
| Google | Google Cloud Well-Architected Framework — `https://docs.cloud.google.com/architecture/framework` | Google Cloud Architecture Center — `https://docs.cloud.google.com/architecture` |

Two more Azure homes worth knowing:

- **Cloud design patterns catalog** —
  `https://learn.microsoft.com/azure/architecture/patterns/` (the source of
  the orientation map in section 3; technology-agnostic, applies to any cloud).
- **Well-Architected pillars** —
  `https://learn.microsoft.com/azure/well-architected/pillars`.

Note: `cloud.google.com/architecture` now 301-redirects to
`docs.cloud.google.com/architecture` — use the `docs.` host directly.

**`/llms.txt` availability (checked at authoring time):** none of the three
sites exposed one. Tried `learn.microsoft.com/llms.txt`,
`learn.microsoft.com/azure/architecture/llms.txt`, `aws.amazon.com/llms.txt`,
`cloud.google.com/llms.txt`, and `docs.cloud.google.com/llms.txt` — all
returned 404. Re-check on each use; they may appear later.

## 2. How to retrieve

Follow this order. Stop at the first tier that answers the question.

1. **`/llms.txt` first.** Fetch the site root's `/llms.txt` (and any
   section-scoped variant). If present it is a curated, agent-friendly index
   into the current docs — the cheapest way to land on the right live page.
   None existed at authoring time, so expect to fall through.
2. **Context7 or a relevant MCP server.** Use the project's `read-docs` skill
   → Context7 to pull version-correct docs for a specific service or SDK. If a
   cloud-specific MCP server is available (e.g. an Azure or AWS docs MCP), use
   it — it beats a raw web search for precise, current API and CLI detail.
3. **Web search** the canonical source, then fetch the specific doc page.
   Prefer the official domains in section 1 over blogs and mirrors.

**Never recite volatile cloud specifics from memory or from this file** —
SKUs, instance types, service quotas and limits, pricing, region lists, exact
CLI/SDK syntax, and default values all drift. Fetch the current page every
time. This file's job ends at "here is what exists and where it lives."

## 3. Orientation map (the stable part)

### Well-Architected pillars

All three clouds converge on the same core set. Names differ slightly; the
substance aligns. Azure's core framework has five pillars and treats
sustainability as separate cross-cutting guidance; AWS and Google carry
Sustainability as a sixth pillar.

| Pillar (common name) | Azure | AWS | Google | Covers |
|----------------------|-------|-----|--------|--------|
| Operational Excellence | ✓ | ✓ | ✓ | Run, monitor, and continually improve systems, processes, and deployment. |
| Security | ✓ | ✓ | ✓ (security, privacy & compliance) | Protect data and systems; design for privacy and regulatory alignment. |
| Reliability | ✓ | ✓ | ✓ | Perform the intended function and recover quickly from failure. |
| Performance Efficiency | ✓ | ✓ | ✓ (performance optimization) | Use compute and resources efficiently as demand and tech change. |
| Cost Optimization | ✓ | ✓ | ✓ | Avoid unnecessary cost; maximize business value of spend. |
| Sustainability | cross-cutting | ✓ | ✓ | Minimize the environmental impact of running workloads. |

### Cloud design patterns catalog

Technology-agnostic patterns from the Azure catalog (applies to any
distributed system, any cloud). Grouped here by function for orientation; the
live catalog presents them in one flat table tagged by which pillars each
serves. 43 patterns. Fetch the individual page for problem statement,
trade-offs, and examples before applying one.

**Reliability & resiliency**

- **Bulkhead** — isolate elements into pools so one failure doesn't sink the
  rest.
- **Circuit Breaker** — stop calling a failing dependency until it recovers,
  instead of retrying into the ground.
- **Compensating Transaction** — undo a multi-step eventually-consistent
  operation when part of it fails.
- **Deployment Stamps** — deploy multiple independent copies (stamps) of the
  app and its data stores.
- **Geode** — run back-end services across geographically distributed nodes,
  each serving any region.
- **Health Endpoint Monitoring** — expose functional-check endpoints that
  external tools poll at intervals.
- **Leader Election** — elect one instance to coordinate actions across a set
  of collaborating instances.
- **Rate Limiting** — control resource consumption to avoid or minimize
  throttling errors.
- **Retry** — retry anticipated transient failures (pair with Circuit
  Breaker).
- **Scheduler Agent Supervisor** — coordinate a set of actions across
  distributed services and resources.
- **Throttling** — cap resource consumption by an app, tenant, or service to
  protect the system.

**Messaging**

- **Asynchronous Request-Reply** — decouple back-end processing from a front
  end that still needs a timely response.
- **Choreography** — let services decide when/how to act on events instead of
  a central orchestrator.
- **Claim Check** — split a large message into a claim check plus a payload to
  spare the message bus.
- **Competing Consumers** — let multiple consumers process messages from the
  same channel concurrently.
- **Messaging Bridge** — intermediary that connects otherwise-incompatible
  messaging systems.
- **Pipes and Filters** — break complex processing into a chain of reusable,
  composable elements.
- **Priority Queue** — process higher-priority requests ahead of lower ones.
- **Publisher-Subscriber** — announce events to many consumers asynchronously
  without coupling sender to receivers.
- **Queue-Based Load Leveling** — buffer with a queue to smooth intermittent
  heavy load on a service.
- **Saga** — manage data consistency across microservices in distributed
  transactions.
- **Sequential Convoy** — process related messages in order without blocking
  other message groups.

**Data management**

- **Cache-Aside** — load data into a cache on demand from the backing store.
- **CQRS** — separate read and write operations behind distinct models /
  interfaces.
- **Event Sourcing** — record a full append-only log of events describing
  actions on the data.
- **Index Table** — build indexes over fields that queries frequently filter
  on.
- **Materialized View** — precompute views over data that is awkwardly shaped
  for the queries you need.
- **Sharding** — divide a data store into horizontal partitions (shards).
- **Static Content Hosting** — serve static assets from cloud storage /
  CDN directly to clients.
- **Valet Key** — hand clients a scoped token for restricted, direct access to
  a specific resource.

**Design & implementation**

- **Ambassador** — helper service that sends network requests on behalf of a
  consumer service.
- **Anti-Corruption Layer** — façade/adapter that isolates a modern app from a
  legacy system's model.
- **Backends for Frontends** — a separate tailored back end per frontend
  (mobile, web, etc.).
- **Compute Resource Consolidation** — pack multiple tasks into a single
  compute unit for better utilization.
- **External Configuration Store** — move config out of the deployment package
  into a central store.
- **Gateway Aggregation** — combine multiple back-end requests behind one
  gateway call.
- **Gateway Offloading** — push shared/specialized concerns (TLS, auth) into a
  gateway proxy.
- **Gateway Routing** — route to multiple services behind a single endpoint.
- **Sidecar** — deploy supporting components in a separate process/container
  alongside the app.
- **Strangler Fig** — incrementally replace a legacy system by routing pieces
  to new services over time.

**Security & governance**

- **Federated Identity** — delegate authentication to an external identity
  provider.
- **Gatekeeper** — a dedicated host that validates and sanitizes requests
  before they reach private back ends.
- **Quarantine** — hold external assets until they meet an agreed quality bar
  before the workload consumes them.

Verify the catalog live before relying on membership — Microsoft adds and
retires patterns (a growing set of AI-agent orchestration patterns now lives
adjacent to this catalog). Fetch `.../patterns/` for the current list.
