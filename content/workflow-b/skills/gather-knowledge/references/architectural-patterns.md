# Architectural Patterns

Where design patterns (GoF) shape classes and objects, **architectural
patterns** shape whole systems: how an application is sliced into parts, which
part is allowed to depend on which, and how the parts talk. This file is a
learning reference. Each entry is grounded in a named source and written in our
own words, following one structure throughout:

- **What it is** — a one- or two-sentence definition.
- **Problem it solves** — the situation that makes the pattern worth reaching
  for.
- **How it works** — the structure, with a diagram where it clarifies.
- **When to use** — the conditions that fit.
- **Trade-offs** — what it costs, and when to walk away.
- **Source** — the canonical origin, linked at the end of the entry.

The patterns fall into four loose families, and the file follows that order:

1. **Structuring the code** — Layered/N-tier, Hexagonal, Clean/Onion. How to
   arrange the inside of one application so business logic stays independent of
   frameworks, UI, and the database.
2. **Structuring the presentation** — MVC, MVP, MVVM. Three ways to split the
   user interface from the logic behind it.
3. **Structuring the flow of events** — Event-Driven Architecture,
   Publish/Subscribe. How components react to change without calling each other
   directly.
4. **Structuring data and services** — CQRS, Event Sourcing, Repository & Unit
   of Work, Microservices vs Monolith, Saga, Strangler Fig, Backend-for-Frontend.
   How to model reads and writes, persist history, decompose (or not) into
   services, and evolve a system over time.

A running theme connects almost every entry: **push volatile, replaceable
details (UI, database, frameworks, other services) to the edges, and protect the
stable core (business rules) from them.** Layered, Hexagonal, and Clean are three
answers to that one question, so read them together.

---

## Layered / N-tier architecture

### What it is

An application split into horizontal **layers**, each with one responsibility,
stacked so that a layer talks only to the layer directly beneath it. The classic
form has three: **presentation**, **business/application logic**, and **data**.

### Problem it solves

Mixing UI code, business rules, and database access in the same place makes a
system impossible to change safely — a tweak to the screen risks breaking a
calculation, and swapping the database means rewriting everything. Layering
groups related concerns so each can be understood, changed, and tested with
limited knowledge of the others.

### How it works

Each layer offers a service to the layer above and consumes the one below.

```mermaid
flowchart TD
    P[Presentation — UI, controllers, views]
    B[Business / application logic — rules, workflows]
    D[Data — persistence, database, files]
    P --> B --> D
```

A key distinction is **layer vs tier**. A *layer* is a logical grouping of code;
a *tier* is a physical machine. Three logical layers can run on one tier (a
desktop app hitting a local database) or spread across three tiers (browser →
app server → database server). Layering is about dependency direction;
tiering is about deployment.

Two disciplines exist. **Strict layering** allows a layer to call only the one
immediately below it. **Relaxed layering** lets a layer call any layer below it,
which is more convenient but adds coupling.

### When to use

- Small-to-medium applications where the three-way split matches how the team
  thinks. Wikipedia notes it is "commonly used for small and simple applications
  because of its simplicity and low cost."
- As the default starting structure before a system's real complexity is known.
- When independent replacement of a tier (swap the database, change the UI
  framework) is a foreseeable need.

### Trade-offs

- **Performance overhead** — each hop between layers/tiers costs something, and
  distributing tiers across machines adds network latency.
- **The sinkhole anti-pattern** — requests that pass straight through a layer
  that adds no value (a data-access call the business layer merely forwards),
  paying the cost of the layer for none of its benefit.
- **Rigidity** — the dependency always points down toward the database, so the
  business rules end up depending on the data layer. Hexagonal and Clean
  architectures exist specifically to invert that.

Source: <https://en.wikipedia.org/wiki/Multitier_architecture>

---

## Hexagonal architecture (Ports and Adapters)

### What it is

Alistair Cockburn's pattern that puts the application at the centre and lets it
communicate with the outside world only through **ports** (defined interfaces),
each served by interchangeable **adapters**. Its stated goal is to "allow an
application to equally be driven by users, programs, automated test or batch
scripts, and to be developed and tested in isolation from its eventual run-time
devices and databases."

### Problem it solves

Business logic tends to get entangled with the UI and the database. When it does,
three failures follow: automated testing becomes impossible because the logic
needs a real screen or database to run; switching from interactive to batch use
means rewriting the core; and exposing the same logic to another program means
duplicating it. Cockburn's sharp observation is that merely *drawing* layers does
not prevent this — teams leak business logic into the presentation and data
layers anyway, with no mechanism to detect it.

### How it works

Think **inside vs outside**, not top vs bottom. The application core sits inside.
Every conversation with the outside crosses a **port** — an API the core defines
on its own terms. For each port there can be many **adapters**, one per
technology, swapped without touching the core.

```mermaid
flowchart LR
    subgraph Driving[Driving side - primary]
      UI[GUI adapter]
      TEST[Test-script adapter]
      BATCH[Batch adapter]
    end
    subgraph Core[Application core]
      APP[Business logic behind ports]
    end
    subgraph Driven[Driven side - secondary]
      DB[SQL adapter]
      MOCK[In-memory mock]
      FILE[Flat-file adapter]
    end
    UI --> APP
    TEST --> APP
    BATCH --> APP
    APP --> DB
    APP --> MOCK
    APP --> FILE
```

The hexagon has two sides. **Primary (driving) ports** are driven by outside
actors — a user, a test harness, a batch script. **Secondary (driven) ports**
are things the application drives — a database, another service. This mirrors
use-case terminology (primary vs secondary actors) and hands you a natural
testing strategy: drive the primary side with a test fixture, and substitute a
mock for the secondary side. The hexagon shape itself carries no meaning — it
just leaves room to draw several ports without implying a rigid top-to-bottom
stack.

### When to use

- Logic you want to test with no UI and no database attached.
- Applications that must be driven multiple ways — interactively *and* by batch
  *and* by an API — from the same core.
- Systems where the database or UI technology is expected to change, or where UI
  and backend teams need to work in parallel against an agreed port.

### Trade-offs

- More indirection up front: every external dependency needs a port interface
  and at least one adapter, which is overhead for a small app that will only ever
  have one UI and one database.
- The discipline is cultural, not enforced by the compiler — nothing stops a
  developer from bypassing a port, so the boundary must be maintained
  deliberately.

Source: <https://alistair.cockburn.us/hexagonal-architecture/>

---

## Clean Architecture / Onion (the Dependency Rule)

### What it is

Robert C. Martin's synthesis of Hexagonal, Onion, and several similar patterns
into concentric circles governed by one rule. From the innermost out: **Entities**
(enterprise business rules), **Use Cases** (application business rules),
**Interface Adapters**, and **Frameworks & Drivers**.

### Problem it solves

The same problem Hexagonal attacks — business rules getting welded to
frameworks, the UI, and the database — restated as a single, testable
constraint that any layered scheme can be checked against.

### How it works

The whole architecture reduces to **the Dependency Rule**: "source code
dependencies can only point inwards. Nothing in an inner circle can know anything
at all about something in an outer circle."

```mermaid
flowchart TD
    subgraph Outer[Frameworks & Drivers - web, DB, devices]
      subgraph IA[Interface Adapters - controllers, presenters, gateways]
        subgraph UC[Use Cases - application-specific rules]
          E[Entities - enterprise-wide rules]
        end
      end
    end
    Outer -.depends on.-> IA -.depends on.-> UC -.depends on.-> E
```

- **Entities** hold the most general, most stable rules — the ones true across
  the whole enterprise, independent of any application.
- **Use Cases** orchestrate entities to carry out one application's operations.
- **Interface Adapters** convert between the shapes the use cases want and the
  shapes the outside world uses — this is where MVC controllers, presenters, and
  database mappers live.
- **Frameworks & Drivers** are the volatile outer ring: the web framework, the
  database, the UI toolkit.

The subtlety is that **control flow** often runs outward (a use case needs to
save to the database, which is further out) while **source dependencies** must
still point inward. The **Dependency Inversion Principle** resolves this: the use
case defines an interface (a port), and the outer database layer implements it.
The call goes outward at runtime; the dependency arrow points inward at compile
time. Only **simple data structures** cross a boundary — never an entity or a
database row — so the inner circle stays ignorant of outer shapes.

### When to use

- Long-lived systems where the business rules must outlast the frameworks,
  databases, and UIs that come and go around them.
- Codebases where testability of the core logic in isolation is a priority.

### Trade-offs

- Significant ceremony: interfaces, boundary data structures, and mapping code
  that a small CRUD app does not need.
- Easy to over-apply — the number of layers and DTOs can dwarf the actual
  business logic if the domain is thin.

Source: <https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html>

---

## Presentation patterns: MVC, MVP, MVVM

These three separate the user interface from the logic behind it. They are
frequently confused because they share a **Model** and differ mainly in *how the
view and the logic connect*. Read them as a progression: MVC lets the view and
model interact fairly directly; MVP inserts a mediator that fully decouples them;
MVVM replaces the mediator's wiring with automatic data binding.

### MVC — Model-View-Controller

**What it is.** A UI split into three roles: the **Model** (data, logic, rules,
independent of the UI), the **View** (a presentation of the model), and the
**Controller** (accepts user input and turns it into commands for the model or
view).

**Problem it solves.** Bundling data, display, and input-handling into one blob
prevents having multiple views of the same data and makes each concern
impossible to change alone. MVC is the original expression of separation of
concerns for user interfaces.

**How it works.** The user acts on the controller; the controller updates the
model; the model's change is reflected in the view.

```mermaid
flowchart LR
    U[User] -->|input| C[Controller]
    C -->|updates| M[Model]
    M -->|notifies / is read by| V[View]
    V -->|displayed to| U
```

Trygve Reenskaug created MVC on Smalltalk-79 at Xerox PARC in the late 1970s, as
"a pattern that could be used to structure any program where users interact with
a large, convoluted data set." It carried through Smalltalk-80 into web
frameworks such as Ruby on Rails (2004) and Django (2005), where the "view" is
usually an HTML template.

**When to use.** The default for many web frameworks; good when several views
share one model and input processing is naturally separate from output.

**Trade-offs.** The boundaries between controller and view blur in practice, and
the term "MVC" means noticeably different things in Smalltalk, in server-side web
frameworks, and in older desktop toolkits.

### MVP — Model-View-Presenter

**What it is.** A derivative of MVC in which the **View** is *passive* and a
**Presenter** holds all the presentation logic, mediating completely between a
passive view and the model.

**Problem it solves.** In MVC the view still reads the model and holds display
logic, which makes it hard to unit-test the presentation. MVP pushes *all*
presentation logic out of the view and into the presenter so it can be tested
without any UI. The pattern originated at Taligent (an Apple/IBM/HP venture) in
the early 1990s and was popularized in Smalltalk, Java, and .NET.

**How it works.** The view is "a passive interface that displays data and routes
user commands (events) to the presenter to act upon that data." The presenter
retrieves from the model, formats for display, and pushes the result back into
the view. View and model never touch each other — everything goes through the
presenter.

```mermaid
flowchart LR
    V[View - passive] -->|events| P[Presenter]
    P -->|reads / writes| M[Model]
    P -->|pushes formatted data| V
```

Variants range from **Passive View** (view is as dumb as possible; presenter
sets every value) to **Supervising Controller** (view handles simple binding
itself, presenter handles the complex logic).

**When to use.** When you want to unit-test presentation behaviour without
instantiating the UI — the presenter is a plain object you can drive in a test.

**Trade-offs.** The presenter can grow large, and pushing every value into a
truly passive view is verbose.

### MVVM — Model-View-ViewModel

**What it is.** The **View** binds declaratively to a **ViewModel** — an
abstraction of the view that exposes its state as properties and its operations
as commands. A **binder** keeps view and view-model in sync automatically.

**Problem it solves.** MVP's presenter has to copy every value into the view by
hand. MVVM removes that boilerplate: a declarative **data-binding** mechanism
synchronizes the view and view-model automatically, so the view contains almost
no logic and designers can work on the UI while developers work on the
view-model. Microsoft's Ken Cooper and Ted Peters built it to simplify
event-driven UI programming, and John Gossman announced it in 2005 alongside WPF
and Silverlight, where the binder is XAML.

**How it works.** The view-model exposes bindable properties and commands. The
binder wires UI controls to them, so a change on either side propagates
automatically. Crucially, the **view-model holds no reference to the view** — the
view depends on the view-model, not the reverse.

```mermaid
flowchart LR
    V[View] <-->|two-way data binding| VM[ViewModel]
    VM -->|reads / writes| M[Model]
```

**How it differs.** Versus **MVP**: the presenter pushes data into the view by
reference; the view-model is passive and the view pulls via binding. Versus
**MVC**: MVVM minimizes controller-style logic in the view entirely.

**When to use.** UI stacks with a strong data-binding engine (WPF, Silverlight,
and later Angular, Vue, and similar), where binding eliminates the wiring code.

**Trade-offs.** Gossman himself warned MVVM is "overkill" for simple UIs, and
that large-scale data binding can hurt performance. Without a binding framework,
you end up rebuilding one.

Sources: <https://en.wikipedia.org/wiki/Model%E2%80%93view%E2%80%93controller> ·
<https://en.wikipedia.org/wiki/Model%E2%80%93view%E2%80%93presenter> ·
<https://en.wikipedia.org/wiki/Model%E2%80%93view%E2%80%93viewmodel>

---

## Event-Driven Architecture (EDA)

### What it is

A style built around the production, detection, and consumption of **events** — an
event being "a significant change in state," like a listing moving from *for
sale* to *sold*. Producers emit events; consumers react; neither knows the
other.

### Problem it solves

Direct calls couple the caller to the callee: the caller must know who to call,
that they exist, and wait for them. When a state change should trigger many
independent reactions — some added later — hard-wiring every call is brittle.
EDA decouples the *fact that something happened* from *what should be done about
it*: "the event itself doesn't know about the consequences of its cause."

### How it works

Three roles: **event producers** emit events without knowing consumers;
**event channels** (message-oriented middleware) carry them; **event consumers**
react.

```mermaid
flowchart LR
    P1[Producer] --> CH{{Event channel}}
    P2[Producer] --> CH
    CH --> C1[Consumer]
    CH --> C2[Consumer]
    CH --> C3[Consumer]
```

Two ways to shape an event's payload:

- **Event-carried state transfer** — pack all relevant data into the event, so
  consumers need no callback. Fast and scalable, but risks stale/duplicated data.
- **Event-as-reference** — carry only IDs; consumers fetch details themselves.
  Less bandwidth and coupling, but slower and chattier.

Processing styles range from **simple event processing** (react directly to one
change) through **event stream processing** to **complex event processing (CEP)**,
which "evaluates a confluence of events and then takes action," spotting patterns
across many events over time. Topologies split into **broker** (events broadcast,
no central coordinator, higher performance) and **mediator** (a central
orchestrator for control and error handling).

### When to use

- A single change must fan out to many independent reactions.
- Horizontal scalability and responsiveness matter — EDA "simplifies horizontal
  scalability in distributed computing models."
- Loose coupling between subsystems is a design goal.

### Trade-offs

- Harder to reason about and debug: no single call stack shows the whole flow.
- **Eventual consistency** — consumers update at different times.
- Getting event **granularity** right is genuinely hard; too fine or too coarse
  both hurt. Error handling and data-loss risks need explicit design.

Source: <https://en.wikipedia.org/wiki/Event-driven_architecture>

---

## Publish / Subscribe (pub/sub)

### What it is

A messaging pattern where **publishers** categorize messages into classes
(*topics*) and send them "without needing to know which components will receive
them," while **subscribers** receive only the messages they care about. It is the
common messaging substrate underneath much event-driven architecture.

### Problem it solves

Point-to-point messaging makes the sender name its receiver. When the set of
interested parties changes — new subscribers appear, old ones leave — the sender
has to change too. Pub/sub inserts an intermediary so publishers and subscribers
never need to know of each other's existence, decoupling them in both space
(who) and time (when).

### How it works

A **message broker** (or event bus) sits between the two sides. Publishers send
to a topic; the broker routes to whoever subscribed.

```mermaid
flowchart LR
    PUB1[Publisher] --> B{{Broker / topic}}
    PUB2[Publisher] --> B
    B --> SUB1[Subscriber]
    B --> SUB2[Subscriber]
    B --> SUB3[Subscriber]
```

Filtering comes in three flavours: **topic-based** (subscribe to a named topic,
get everything on it), **content-based** (subscribe with constraints on message
attributes, get only matches), and **hybrid**. Note the contrast with the plain
**Observer** pattern, which couples observers and subject tightly inside a single
process; pub/sub is network-oriented and broker-mediated.

### When to use

- Broadcasting a message to many, unknown, changing consumers.
- Adding or removing consumers without touching producers.
- The messaging layer under an event-driven system.

### Trade-offs

- **Delivery guarantees are hard** — a broker "may stop delivery attempts"
  without confirming every subscriber received the message; at-least-once /
  exactly-once semantics take real work.
- The **broker can become a bottleneck** or a single point of instability when
  it tracks many subscriptions at high volume, and the loose coupling that helps
  at small scale can erode at enterprise scale.
- Security surface: an unauthorized publisher can inject harmful messages into a
  broadcast channel.

Source: <https://en.wikipedia.org/wiki/Publish%E2%80%93subscribe_pattern>

---

## CQRS — Command Query Responsibility Segregation

### What it is

"You can use a different model to update information than the model you use to
read information." CQRS separates the **command** side (writes) from the
**query** side (reads) into distinct models.

### Problem it solves

CRUD systems drive everything through one model. As a domain grows, the shape of
data you want to *read* (denormalized, aggregated, per-screen) diverges from the
shape you need to *write* (validated, normalized, rule-enforcing). Forcing both
through one model compromises each. CQRS lets each side use the model that suits
it.

### How it works

The user reads from a query model and issues changes through a separate command
model. The two may share a database, use separate stores, or simply be different
objects; when stores differ they are often kept in sync by events.

```mermaid
flowchart LR
    U[User]
    U -->|commands / writes| CM[Command model]
    QM[Query model] -->|reads| U
    CM -.events sync.-> QM
```

Fowler stresses that CQRS should apply only within a specific **Bounded
Context**, never as a blanket system-wide style.

### When to use

- A **complex domain** where command logic and query logic genuinely diverge.
- **High-performance** applications with lopsided read/write loads that need to
  scale the two sides independently.

### Trade-offs

Fowler is pointed: "you should be very cautious about using CQRS," and "for most
systems CQRS adds risky complexity." He has seen it drag productivity and add
unwarranted risk even on capable teams. Most systems do not need it — reach for
it only when one of the two triggers above clearly applies.

Source: <https://martinfowler.com/bliki/CQRS.html>

---

## Event Sourcing

### What it is

Capture "all changes to an application state as a sequence of events." Instead of
storing only the current state, store the full ordered log of every change; the
current state is a derived view you can always rebuild.

### Problem it solves

A system that stores only current state cannot answer "how did we get here?" — the
history is overwritten on every update. Event Sourcing keeps the complete
history, enabling audit trails, temporal queries ("what was the state on date
X?"), debugging by replay, and recovery from corruption.

### How it works

The event log is the system of record. Current state is a snapshot kept for
performance, and can be discarded and **rebuilt by re-running the events from the
log against an empty application**.

```mermaid
flowchart LR
    C[Command] --> E[Append event to log]
    E --> LOG[(Append-only event log)]
    LOG -->|replay / fold| STATE[Current state - derived]
```

The rebuild property is what makes replay for testing, retroactive bug fixes, and
parallel models possible. It also creates the pattern's sharpest hazard: **replay
must not re-fire real-world side effects.** As Fowler warns, "if these events
cause update messages to be sent to external systems, then things will go wrong
because those external systems don't know the difference between real processing
and replays." The fix is a gateway that detects replay mode and suppresses or
buffers outbound calls; likewise, external *query* results must be cached so a
replay sees the same answers the original run saw. Event Sourcing pairs
naturally with **CQRS** — the events feed the write side while read models are
projected from them — and underpins horizontally scalable, event-driven designs.

### When to use

- Systems that need a detailed audit trail or temporal queries — accounting is
  the archetypal fit.
- A foundation for parallel models, retroactive events, or replay-based testing.

Fowler cautions that it should be committed to early rather than retrofitted
lightly, since anticipating future replay needs shapes the whole design.

### Trade-offs

- **External systems and queries** complicate replay, as above.
- **Code evolution is subtle** — new features replay cleanly, but bug fixes and
  time-dependent rules need careful handling (temporal properties, strategy
  patterns).
- More moving parts and a less familiar mental model than storing current state.

Source: <https://martinfowler.com/eaaDev/EventSourcing.html>

---

## Repository & Unit of Work

These two persistence patterns from Fowler's *Patterns of Enterprise Application
Architecture* are usually used together: the Repository gives you a
collection-like way to reach domain objects, and the Unit of Work batches the
resulting changes into one consistent database transaction.

### Repository

**What it is.** A pattern that "mediates between the domain and data mapping
layers using a collection-like interface for accessing domain objects." To the
domain code, persisted objects look like an in-memory collection you add to,
remove from, and query.

**Problem it solves.** Without it, query-construction logic scatters across the
codebase and the domain layer ends up knowing about database specifics. The
Repository concentrates query construction in one place — valuable when there are
many domain classes or heavy querying — and gives "a more object-oriented view of
the persistence layer."

**How it works.** Clients hand the Repository declaratively-built queries (often
as criteria); the Repository translates them into the actual data-store
operations and returns domain objects, keeping a clean one-way dependency from
domain to data mapping.

**When to use.** Non-trivial domain models, especially with a Domain Model and
many query types; also useful as a seam you can replace with an in-memory fake
for testing.

**Trade-offs.** Another abstraction layer to build and maintain; overkill for
simple table-and-CRUD applications where a data-access object is enough.

Source: <https://martinfowler.com/eaaCatalog/repository.html>

### Unit of Work

**What it is.** A pattern that "maintains a list of objects affected by a
business transaction and coordinates the writing out of changes and the
resolution of concurrency problems."

**Problem it solves.** Three problems at once: **change tracking** (modified
objects must be found and persisted), **performance** (persisting on every single
change floods the database with tiny calls), and **transaction management**
(holding a database transaction open across many reads and requests is
impractical).

**How it works.** The Unit of Work watches everything a business transaction
touches. Rather than writing immediately, it records what changed and, when the
transaction commits, works out the minimal set of inserts, updates, and deletes
and writes them in one batch — cutting database round-trips and keeping the write
consistent.

```mermaid
flowchart TD
    subgraph UOW[Unit of Work - during the transaction]
      N[New objects]
      D[Dirty / changed objects]
      R[Removed objects]
    end
    UOW -->|commit: one batched, ordered write| DB[(Database)]
```

**When to use.** Any business operation that changes several objects and must
persist them atomically; commonly the transaction boundary that wraps
Repository operations.

**Trade-offs.** Adds machinery to track object state; most ORMs (e.g.
Hibernate's session, EF's DbContext) already implement it, so hand-rolling it is
rarely warranted.

Source: <https://martinfowler.com/eaaCatalog/unitOfWork.html>

---

## Microservices vs Monolith

### What it is

**Microservices** structure an application as "suites of small services, each
running in its own process and communicating with lightweight mechanisms," built
around business capabilities and independently deployable. A **monolith** bundles
all functionality into a single deployable unit.

### Problem it solves

A large monolith couples every change: any edit means rebuilding and redeploying
the whole thing, one dependency graph constrains everyone's technology choices,
and you scale the entire app to relieve one hot spot. Microservices decouple
deployment, scaling, and technology per service.

### How it works — the nine characteristics

Fowler and Lewis define microservices by nine traits: **componentization via
services** (independently replaceable and deployable, unlike libraries);
**organized around business capabilities** (cross-functional teams own a
capability end-to-end, per Conway's Law); **products not projects** ("you build
it, you run it"); **smart endpoints and dumb pipes** (logic in the services,
simple protocols like HTTP between them, not a smart ESB); **decentralized
governance** (each team picks fit-for-purpose tech); **decentralized data
management** (a database per service, polyglot persistence); **infrastructure
automation** (CI/CD makes deployment "boring" at any service count); **design for
failure** (circuit breakers, timeouts, bulkheads, monitoring — the network is not
reliable); and **evolutionary design** (services are replaceable and expected to
be discarded).

```mermaid
flowchart TB
    subgraph Mono[Monolith]
      UIm[UI] --- BLm[Logic] --- DBm[(Single DB)]
    end
    subgraph Micro[Microservices]
      S1[Service A] --- D1[(DB A)]
      S2[Service B] --- D2[(DB B)]
      S3[Service C] --- D3[(DB C)]
      S1 -.HTTP / messaging.- S2
      S2 -.HTTP / messaging.- S3
    end
```

### Monolith-first

Fowler's companion advice: **start with a monolith.** Successful microservice
systems he has seen almost all began as monoliths that were later split; nearly
all greenfield microservice projects ran into serious trouble. The reasons:
microservices carry a real premium in operational complexity that a young, simple
app cannot amortize; **service boundaries are hard to get right** — "even
experienced architects working in familiar domains have great difficulty getting
boundaries right at the beginning" — and refactoring *across* services is far
harder than *within* a monolith; and the domain knowledge needed to place
boundaries well only accrues by building the thing first. Build a well-modularized
monolith, learn where the seams really are, then peel off services.

### When to use

- **Microservices:** large systems, multiple teams needing independent
  deployment, components with genuinely different scaling or technology needs —
  once the domain and its boundaries are well understood.
- **Monolith:** new projects, small teams, unproven domains — and as the deliberate
  first step before any split.

### Trade-offs

Microservices buy independent deployment, independent scaling, technology
flexibility, and fault isolation — at the cost of operational complexity,
distributed-systems problems (network latency, partial failure, **eventual
consistency**), painful cross-service refactoring, and a need for mature
infrastructure and team skills. Fowler himself notes it is still too early to
judge the long-term consequences; treat the choice as context-dependent, not a
default.

Sources: <https://martinfowler.com/articles/microservices.html> ·
<https://martinfowler.com/bliki/MonolithFirst.html>

---

## Saga (distributed transactions)

### What it is

A way to keep data consistent across services without a distributed ACID
transaction: model the business operation as **a sequence of local transactions,
each with a compensating transaction that undoes it** if a later step fails.

### Problem it solves

With a database per microservice, classic ACID guarantees stop at each service
boundary — there is no single transaction spanning them, and two-phase commit
scales badly. A multi-step operation (reserve stock, charge payment, book
shipping) can fail halfway, leaving the system inconsistent. The Saga replaces
one big transaction with many small ones plus explicit undo.

### How it works

Each local transaction commits atomically in its own service and triggers the
next via an event or message. If a step fails, the saga runs the **compensating
transactions** of the already-completed steps, in reverse, to unwind the work.
Azure's model adds nuance: **compensable** transactions can be undone;
a **pivot** transaction is the point of no return; **retryable** transactions
after the pivot are idempotent and are retried until they succeed.

Two coordination styles:

```mermaid
flowchart LR
    subgraph Choreography
      A1[Service A] -->|event| B1[Service B] -->|event| C1[Service C]
    end
    subgraph Orchestration
      O[Orchestrator] --> A2[Service A]
      O --> B2[Service B]
      O --> C2[Service C]
    end
```

- **Choreography** — no central controller; each service reacts to the previous
  one's events. Good for simple, few-service flows; no single point of failure.
  But the flow is hard to follow, risks cyclic dependencies, and is hard to
  integration-test.
- **Orchestration** — a central orchestrator tells each participant what to do
  and drives compensation on failure. Better for complex flows and avoids cycles,
  at the cost of coordination logic and a central point of failure.

### When to use

- You need consistency across services **without tight coupling**, and you need a
  way to **roll back or compensate** when one step in the sequence fails.

### Trade-offs

- A genuine shift in thinking toward explicit coordination and compensation.
- **Committed local changes cannot be truly rolled back** — you can only
  compensate, and compensation itself may fail, leaving inconsistency.
- No isolation across services means data anomalies (lost updates, dirty reads,
  non-repeatable reads); countermeasures include semantic locks, commutative
  updates, and versioning.
- Debugging and monitoring get harder as the number of participants grows.

Not suitable when transactions are tightly coupled, when compensation would have
to reach back into earlier participants, or when there are cyclic dependencies.

Source: <https://learn.microsoft.com/en-us/azure/architecture/patterns/saga>

---

## Strangler Fig (migration)

### What it is

A pattern for incrementally migrating a legacy system: gradually build the
replacement *around* the old system, routing more and more functionality to the
new one until the old system can be retired — named for the strangler fig vine
that grows around a host tree and eventually replaces it. Fowler took the image
from the fig trees of Queensland's rainforests.

### Problem it solves

Big-bang rewrites are high-risk: legacy systems accumulate decades of subtle
behaviour, and "replacements seem easy to specify, but often it's hard to figure
out the details of existing behavior." Betting everything on one cut-over
frequently fails. The Strangler Fig spreads the risk over many small steps.

### How it works

Find seams in the legacy system, put an interception layer in front, and
peel off one slice of functionality at a time — new features and migrated
behaviour go to the new system; everything else still falls through to the old
one. The two coexist behind the same façade until the legacy system is fully
strangled.

```mermaid
flowchart LR
    Client --> Router{{Interceptor / façade}}
    Router -->|migrated slices| New[New system]
    Router -->|not-yet-migrated| Legacy[Legacy system]
```

### When to use

- Modernizing a large, brittle legacy system that cannot be safely replaced in
  one move — and where you want investment and returns "to occur gradually and
  visibly" rather than as one all-or-nothing wager.

### Trade-offs

- Requires a transitional architecture (the interception layer, dual running)
  that itself must be built and maintained during the migration.
- Modernization is not only code: culture, process, and team structure (Conway's
  Law) must change too, or the new system re-acquires the old one's rigidity.

Source: <https://martinfowler.com/bliki/StranglerFigApplication.html>

---

## Backend-for-Frontend (BFF)

### What it is

Instead of one general-purpose backend serving every client, create a **separate
backend service per frontend interface**, each tailored to that frontend's needs.
Based on Sam Newman's BFF pattern.

### Problem it solves

When one backend serves, say, both a desktop web UI and a mobile app, their
needs conflict — screen size, bandwidth, and payload shape differ sharply. The
shared backend faces "competing demands from multiple frontend systems," causing
frequent updates, compatibility juggling, and a development bottleneck on a
single deployable, often with a backend team disconnected from the frontend
teams.

### How it works

Insert a per-frontend BFF layer between each client and the downstream services.
Each BFF handles only that interface's concerns; each frontend team owns its own
BFF, controlling its language, release cadence, and priorities independently.

```mermaid
flowchart TD
    Mobile[Mobile client] --> MBFF[Mobile BFF]
    Desktop[Desktop client] --> DBFF[Desktop BFF]
    MBFF --> Svc[Shared downstream services]
    DBFF --> Svc
```

Cross-cutting concerns (auth, monitoring, rate limiting) belong in a shared
gateway, not in each BFF. A GraphQL layer with per-frontend resolvers can serve
the same goal and may remove the need for separate BFFs entirely.

### When to use

- Multiple frontends with materially different needs, where a shared backend
  costs too much to maintain or a language suits one frontend but not others.

### Trade-offs

- More services to deploy, secure, and operate, plus an extra network hop and
  possible latency.
- **Code duplication** across BFFs is likely — weigh it against the better-tailored
  experience.

Not suitable when interfaces make the same requests, or when only one interface
exists. If you already have an API gateway with microservices, or GraphQL with
per-frontend resolvers, a BFF may add nothing.

Source: <https://learn.microsoft.com/en-us/azure/architecture/patterns/backends-for-frontends>

---

## Where to go next

The Azure Architecture Center keeps a broad, technology-agnostic **cloud design
pattern catalog** — dozens of patterns (Circuit Breaker, Bulkhead, Sidecar,
Ambassador, Gateway Aggregation, Cache-Aside, Retry, Queue-Based Load Leveling,
and more) grouped by the problem they solve and by Well-Architected pillar. It is
the place to look when a specific reliability, messaging, or scaling problem needs
a named, documented solution, and it notes that patterns are **composable** — Saga
builds on Compensating Transaction, Retry pairs with Circuit Breaker, and so on.

Source: <https://learn.microsoft.com/en-us/azure/architecture/patterns/>
