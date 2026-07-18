# Domain-Driven Design

Domain-Driven Design (DDD) is an approach to building complex software that
puts a rich model of the business domain — its concepts, processes, and rules —
at the center of the design. It was introduced by Eric Evans in his 2003 book
*Domain-Driven Design: Tackling Complexity in the Heart of Software* (the "Big
Blue Book") and has been extended by the community ever since.

This file is a learning reference. It explains DDD in two layers, the same way
Evans organizes it:

- **Strategic design** works at the large scale: how to carve a big system into
  areas that each keep their own consistent model, and how those areas relate.
- **Tactical design** works inside one such area: the building blocks —
  entities, value objects, aggregates, and so on — that keep a model expressive
  and its code aligned with it.

Evans summarizes the whole approach in three points: focus on the *core
domain*; explore models in a creative collaboration between domain experts and
software practitioners; and speak a *ubiquitous language* within an explicitly
*bounded context*. Every term in that sentence is defined below. It is grounded
in Evans' own *DDD Reference* and in Martin Fowler's bliki, cited per section.

A note on when to reach for it: DDD earns its keep on **complex domains** with
intricate, often messy business logic. On a simple CRUD application the
machinery is overhead. Fowler stresses that the model must live in the code,
not just on a whiteboard — a diagram that never shapes the software is not doing
DDD.

Source: <https://martinfowler.com/bliki/DomainDrivenDesign.html>
Source: <https://www.domainlanguage.com/ddd/reference/>

## Strategic design

Strategic design is about the shape of the whole system: which models exist,
where each one is valid, and how they meet. Evans considered this his most
important contribution, because it tackled a problem — organizing large domains
— that earlier design writing had largely left alone.

### Ubiquitous Language

**What it is.** A shared, precise vocabulary, structured around the domain
model, that *every* member of a team uses — domain experts and developers
alike — in conversation, in documents, in diagrams, and in the code itself.
Evans defines it as "a language structured around the domain model and used by
all team members within a bounded context to connect all the activities of the
team with the software."

**Why it matters.** Software demands rigor, and translation between a domain
expert's jargon and a developer's technical dialect quietly corrupts that
rigor. The most incisive descriptions of the domain often surface in
conversation and are lost before they reach the code. A single shared language
removes that translation step so that insight flows straight into the design.

**How it's used.** The team commits to exercising the language relentlessly.
You describe scenarios out loud using the model's own terms and see whether
they flow; when a phrase is awkward, that awkwardness is a signal the model is
wrong, so you experiment with alternative wordings — and because a change in the
language *is* a change to the model, you then rename the classes, methods, and
modules in code to match. Domain experts are expected to object to terms that
fail to capture their meaning; developers watch for ambiguity that would trip up
the design. For example, if analysts keep saying "backlog item" while the code
says "Ticket," you do not translate forever — you rename the class to
`BacklogItem` so speech and code agree.

**Pitfalls / trade-offs.** The language is only ubiquitous *within one bounded
context*; the same word can and will mean different things elsewhere, and
forcing one global vocabulary is the mistake bounded contexts exist to prevent.
It also takes real discipline — a model used only to draw UML diagrams for the
technical members has already failed, because it is no longer feeding the
collaboration at the heart of DDD.

Source: <https://martinfowler.com/bliki/UbiquitousLanguage.html>
Source: <https://www.domainlanguage.com/ddd/reference/>

### Bounded Context

**What it is.** An explicit boundary — typically a subsystem, or the work of a
particular team — within which a single domain model is defined and applies
consistently. Evans defines it as "a description of a boundary … within which a
particular model is defined and applicable."

**Why it matters.** On any large project multiple models are inevitable: two
subsystems serve different user communities, teams solve the same problem
differently, toolsets differ so code cannot be shared. Fully unifying the model
of a large system is neither feasible nor cost-effective. Worse, everyday words
are polysemous — Fowler's example is an electricity utility where "meter" meant
three different things depending on who was speaking. A human resolves that in
conversation; precise software cannot. When code built on distinct meanings is
combined, it becomes buggy and unreliable and communication turns confused. The
bounded context is the answer: draw a line, and inside it every term has exactly
one meaning.

**How it's used.** You explicitly define the context a model applies to and set
its boundaries in concrete terms — team organization, which parts of the
application use it, and physical artifacts like code bases and database schemas.
Inside, you keep concepts and terms strictly consistent (Evans pairs this with
continuous integration so the model does not fragment) and you refuse to be
distracted by issues outside the line. For instance, a "Customer" in a Sales
context (leads, negotiations) and a "Customer" in a Support context (tickets,
entitlements) are deliberately kept as two separate models rather than one
overloaded class straddling both.

**Pitfalls / trade-offs.** Boundaries usually fall where human culture and
language shift, but drawing them is a judgment call — too coarse and the model
fragments internally; too fine and you lose valuable integration and coherence,
and pay translation costs at every seam. In a microservices architecture a
bounded context often maps to a service, but the boundary is fundamentally about
model consistency, not deployment.

Source: <https://martinfowler.com/bliki/BoundedContext.html>
Source: <https://www.domainlanguage.com/ddd/reference/>

### Context Map

**What it is.** A realistic, large-scale picture of all the models in play
across your project and the projects you integrate with, naming each bounded
context and describing the relationships between them. It maps the existing
terrain before anyone tries to change it.

**Why it matters.** A single bounded context is blind to the world around it.
People on other teams are not aware of your boundaries and unknowingly blur
them; where contexts must connect, they tend to bleed into each other. Even
clean boundaries impose constraints — the pace or shape of a neighboring
model limits what you can change — and those constraints often arrive through
non-technical channels that are hard to trace back to a design decision. The map
makes all of this visible so you can plot a realistic strategy.

**How it's used.** Identify every model on the project (including the implicit
models of non-object-oriented and legacy subsystems), name each context and put
those names into the ubiquitous language, then describe each point of contact —
what is translated, what is shared, what is isolated, and who influences whom.
The relationships themselves follow a small catalog of recurring patterns,
several of which are worth knowing:

- **Anti-Corruption Layer (ACL).** A downstream context builds an isolating
  translation layer that speaks to an upstream (often legacy) system through its
  existing interface and converts, in one or both directions, between the two
  models. This keeps a messy or ill-fitting foreign model from leaking in and
  reshaping your own. It is the most defensive integration and the go-to when
  you cannot trust or influence the other side.

- **Shared Kernel.** Two teams agree to share an explicit, deliberately *small*
  subset of the model (and its code or schema). The shared part has special
  status and cannot be changed unilaterally — it requires consultation and a
  coordinated integration process. It reduces duplication but creates an intimate
  coupling that can undermine both teams if abused.

- **Customer/Supplier.** An upstream–downstream relationship where the upstream
  team can succeed on its own but agrees to treat the downstream team as a
  customer: downstream priorities factor into upstream planning, and jointly
  written acceptance tests (run in the upstream's build) let the upstream change
  freely without breaking the downstream.

- **Conformist.** The same upstream–downstream shape, but the upstream has no
  incentive to accommodate the downstream. Rather than fight it, the downstream
  team *slavishly adheres* to the upstream model, eliminating all translation.
  This surrenders design freedom but hugely simplifies integration.

(The reference lists more — Partnership, Open-host Service, Published Language,
Separate Ways, and Big Ball of Mud — but the four above are the ones you meet
most often.)

**Pitfalls / trade-offs.** A map is only useful if it reflects reality; an
aspirational map that ignores the legacy Big Ball of Mud lies to you. Each
pattern trades autonomy against integration cost — a Shared Kernel buys reuse
at the price of coordination, a Conformist relationship buys simplicity at the
price of an imperfect model — so the map is where you choose those trade-offs
deliberately instead of by accident.

Source: <https://www.domainlanguage.com/ddd/reference/>
Source: <https://en.wikipedia.org/wiki/Domain-driven_design>

### Subdomains: Core, Supporting, Generic

**What it is.** A large domain is not uniform. DDD distinguishes three kinds of
subdomain by how much they matter to *your* business:

- **Core domain** — the part that makes the application worth building, the real
  business asset and competitive edge.
- **Supporting subdomain** — necessary to the system and specific to your
  business, but not the reason it exists.
- **Generic subdomain** — necessary too, but solved the same way everywhere
  (authentication, notifications, standard accounting), capturing no specialized
  knowledge of yours.

**Why it matters.** Not all parts of a design can be equally polished; priorities
must be set. In a large system the essence of the model — the core — is easily
obscured and neglected, especially because skilled developers tend to gravitate
toward interesting technical infrastructure instead. Naming what is core keeps
the most valuable model sleek and fully leveraged, and justifies every other
investment by how it supports that core.

**How it's used.** *Distill* the model: define the core domain, make it easy to
tell apart from the supporting mass, keep it small, and apply your top talent to
finding a deep model and supple design there. Factor cohesive generic
subdomains out into their own modules with no trace of your specialties left in
them, give them lower priority, and seriously consider off-the-shelf or
published solutions instead of building. For example, an e-commerce company's
pricing-and-promotions engine may be core; its order workflow, supporting; its
tax calculation, a generic subdomain best bought rather than built.

**Pitfalls / trade-offs.** The classification is a business judgment, not a
technical one, and it shifts as strategy shifts — today's core can become
tomorrow's commodity. Misjudging it is expensive in both directions: pouring
scarce expertise into a generic subdomain wastes it, while treating the true
core as routine squanders the one thing that differentiates the product.

Source: <https://www.domainlanguage.com/ddd/reference/>
Source: <https://en.wikipedia.org/wiki/Domain-driven_design>

## Tactical design (building blocks)

Tactical design is the toolkit you use *inside* a single bounded context to
build a model-driven design — where the code is a literal, maintainable
expression of the domain model. These patterns recast familiar object-oriented
practices in the light of the domain, so each element clarifies the model and
keeps model and implementation reinforcing each other.

### Entity

**What it is.** An object defined by a thread of identity and continuity that
runs through time and across representations, rather than by its attributes. Two
entities with identical attributes are still distinct; the same entity remains
itself even as its attributes change. Evans calls these "Reference Objects."

**Why it matters.** Many domain concepts — a customer, a ship, an order — must
be tracked as *the same thing* across a lifecycle even as their data changes,
and must be told apart from lookalikes. Mistaking one for another corrupts data.
The identity is the point, not the current field values.

**How it's used.** When an object is distinguished by identity, make that
primary in the model and keep the class focused on lifecycle continuity, not on
carrying every attribute. Define a means of distinguishing each instance
regardless of form or history — often an identifier assigned by the system
(a surrogate key) or drawn from the outside, but one that matches the identity
distinctions the domain actually cares about. Equality is by identity, so two
`Customer` objects loaded from the same record are equal even if one has a stale
address. Because identity matters, Evans notes entities are usually large
objects and typically do *not* override value-based equality.

**Pitfalls / trade-offs.** Attaching identity everywhere is costly and muddles
the model by making all objects look the same — so only make something an entity
when its identity genuinely matters; otherwise it is a value object. Choosing the
identifier is its own trap: natural keys (an email address, a national ID) tend
to change or collide, which is why system-generated identifiers are common.

Source: <https://martinfowler.com/bliki/EvansClassification.html>
Source: <https://www.domainlanguage.com/ddd/reference/>

### Value Object

**What it is.** An object that describes some characteristic of a thing and has
*no* conceptual identity — it is defined entirely by its attribute values. Two
value objects with equal attributes are considered equal and interchangeable.
Money, a date range, a coordinate, and a phone number are typical examples.

**Why it matters.** Tracking identity for every object hurts performance, adds
analytical work, and — Evans warns — muddles the model by making everything look
the same. Software design is a constant battle with complexity, and recognizing
that a whole category of objects needs no identity lets you apply special
handling only where it is actually needed. Value objects also give you a natural
home for related behavior and validation, and a place to attach a real type
instead of a bare string.

**How it's used.** When you care only about the attributes and logic of an
element, classify it as a value object, make it express the meaning of those
attributes, give it related functionality — and treat it as **immutable**.
Because equality is by value, `Point(2, 3)` equals any other `Point(2, 3)`; you
must implement that equality explicitly rather than rely on reference identity.
To "change" a value you create a new one — `money.add(tax)` returns a new
`Money` rather than mutating the original. Evans recommends all its operations
be side-effect-free functions.

**Pitfalls / trade-offs.** The immutability rule is not optional: Fowler stresses
that mutable value objects reintroduce aliasing bugs, where changing one
reference silently alters another that shares it. The payoff is real —
identifying value objects and replacing primitives like raw strings with typed
values can significantly simplify and harden a system — but you must remember to
override equality (and hashing) for value semantics to hold.

Source: <https://martinfowler.com/bliki/ValueObject.html>
Source: <https://www.domainlanguage.com/ddd/reference/>

### Aggregate & Aggregate Root

**What it is.** A cluster of associated entities and value objects treated as a
single unit for the purpose of data changes, with one entity designated the
**aggregate root**. External objects may hold references to the root only;
inner members are reached through it. Fowler's canonical example is an order and
its line items — distinct objects grouped as one logical whole.

**Why it matters.** In a model with complex associations it is hard to guarantee
consistency: an object supposed to maintain its own valid state can be
blindsided by changes to its conceptual parts, and cautious database locking
makes users interfere pointlessly with each other. The aggregate solves this by
being a **consistency boundary** — a place where invariants are enforced and
transactions are scoped — and a clear unit of ownership.

**How it's used.** Cluster the entities and value objects into aggregates and
draw a boundary around each. Choose one entity as the root and let outside code
hold references to the root only (an inner reference may be passed out for use
within a single operation, no longer). Define the aggregate's invariants — the
rules that must always hold — and give the root responsibility for enforcing
them, so it validates every change routed through it. For an order aggregate,
the `Order` root enforces a rule like "the order total equals the sum of its
line items" whenever a line is added; nothing may modify a line item behind the
root's back. Persistence follows the same boundary: a repository loads and saves
a whole aggregate as one unit.

**Pitfalls / trade-offs.** The key rule is that **transactions should not cross
aggregate boundaries**: within a boundary you apply consistency rules
synchronously and keep the aggregate on one server; across boundaries you handle
updates *asynchronously* and accept eventual consistency (often via domain
events). This makes aggregate size a real design tension — large aggregates give
strong consistency but throttle concurrency and scale, while small ones scale
but push more coordination into eventual consistency. A DDD aggregate is also
not a generic collection: it embodies a domain concept (an order, a clinic
visit), which is why an aggregate typically *contains* collections rather than
being one. If the boundaries keep fighting your transactions, Evans says treat
that as a hint to reconsider the model.

Source: <https://martinfowler.com/bliki/DDD_Aggregate.html>
Source: <https://www.domainlanguage.com/ddd/reference/>

### Domain Event

**What it is.** A full-fledged model object representing something that happened
in the domain that the domain experts care about — `OrderPlaced`,
`PaymentReceived`, `ShipmentDispatched`. It is distinct from a mere system event
about the software's own machinery, though the two often travel together.

**Why it matters.** An entity tracks its current state, but not *why* the state
changed; audit trails can trace history but are not built to drive program
logic, and plain change histories lose the *meaning* of each change. Modeling
the causes explicitly, as events, captures that meaning inside the domain layer.
Events are also how DDD copes with distributed systems: you keep each aggregate
internally consistent and propagate change to others asynchronously as events,
so state can be inferred from the events a node has seen even without full global
information.

**How it's used.** Model significant activity as a series of discrete events,
each a domain object, making explicit exactly what the experts want to track or
be notified of — and ignoring irrelevant activity. Events are ordinarily
**immutable**, since they record the past, and typically carry a timestamp for
when the event occurred plus the identities of the entities involved (often also
a second timestamp for when it was entered and by whom). For example, completing
checkout raises an `OrderPlaced` event carrying the order id and time; other
aggregates or bounded contexts react to it asynchronously rather than being
updated in the same transaction. An event's identity can be derived from these
properties so that duplicate deliveries are recognized as the same event.

**Pitfalls / trade-offs.** Domain events introduce eventual consistency and its
attendant hard problems — updates can arrive out of order or from multiple
sources across a network, and you must design for that. Distinguish domain
events (immutable, business-meaningful, often internal to one context) from the
heavier *integration events* used to synchronize across contexts, which tend to
carry richer payloads because you cannot know exactly what every listener needs.

Source: <https://www.domainlanguage.com/ddd/reference/>
Source: <https://en.wikipedia.org/wiki/Domain-driven_design>

### Repository

**What it is.** An object that provides the illusion of an in-memory collection
of all aggregates of a given root type, offering query access expressed in the
ubiquitous language while hiding the actual database and query technology behind
it.

**Why it matters.** Two failure modes motivate it. First, a proliferation of
traversable associations used only for *finding* things clutters the model.
Second, the sheer technical complexity of database access tends to swamp client
code, tempting developers to dumb down the domain layer until the model becomes
irrelevant. Worse, unconstrained queries can reach into an aggregate's interior,
breach encapsulation, and blindside the root — leaving entities as mere data
containers with the domain logic leaking into queries and application code.

**How it's used.** For each aggregate type that needs global access, create a
repository behind a well-known interface. Provide methods to add and remove
objects (encapsulating the real insert/delete) and methods that select objects
by criteria meaningful to domain experts, returning fully instantiated
aggregates — or lazy proxies of them. Keep application logic focused on the
model and delegate all storage to repositories. Crucially, provide a repository
**only for aggregate roots that actually need direct access**, so
`OrderRepository.findById(...)` returns a whole `Order` aggregate, while a line
item is never fetched independently.

**Pitfalls / trade-offs.** The discipline of one repository per aggregate root
is what protects aggregate boundaries; opening query access to inner members
defeats the whole point. A repository is a domain-facing abstraction, not a
generic data-access object — its methods should speak the ubiquitous language,
not expose raw SQL or table structure. It pairs naturally with the Factory,
which handles the *creation* side that the repository's reconstitution
complements.

Source: <https://www.domainlanguage.com/ddd/reference/>

### Domain Service

**What it is.** A standalone operation in the model that represents a
significant domain process or transformation which is not a natural
responsibility of any single entity or value object. Evans introduces it with
the line "Sometimes, it just isn't a thing."

**Why it matters.** Some domain concepts are genuinely *activities* spanning
several objects, and forcing such an operation to belong to one entity either
distorts that entity's definition or breeds meaningless artificial objects. A
domain service gives the operation an honest home while keeping the entities and
value objects clean.

**How it's used.** When a significant process does not sit naturally on an entity
or value, add it to the model as a standalone interface declared as a service,
named in the ubiquitous language so the name itself becomes part of the shared
vocabulary. Define its contract — the assertions about how callers interact with
it — in the language of the specific bounded context. A funds-transfer between
two accounts, for instance, belongs to neither account alone, so a
`FundsTransferService` coordinates both. Domain services are ideally *stateless*.

**Pitfalls / trade-offs.** The danger is overuse: reaching for services too
readily drains behavior out of entities and value objects and slides toward an
anemic domain model, where the objects hold only data and all the logic lives in
services. Reserve domain services for operations that truly span objects.
Distinguish them, too, from *application services*, which orchestrate use cases
and transactions but hold no domain logic — a domain service expresses a rule of
the domain itself.

Source: <https://www.domainlanguage.com/ddd/reference/>
Source: <https://martinfowler.com/bliki/EvansClassification.html>

### Factory

**What it is.** An object whose job is to create other objects — specifically to
assemble an entire, internally consistent aggregate or a complex value object —
encapsulating the creation logic. The factory may itself have no ongoing
responsibility in the domain, yet it is still part of the domain design.

**Why it matters.** Creating a complex object can be a major operation in its
own right, and that assembly work does not fit the responsibility of the object
being created. Making the client do the construction muddies the client's
design, breaches the encapsulation of the assembled aggregate, and couples the
client to the concrete classes involved. A factory hides all of that.

**How it's used.** Shift responsibility for constructing complex instances to a
separate object, and give it an interface that does not require the client to
reference the concrete classes being instantiated. The factory creates the
aggregate as a single piece, **enforcing its invariants at the moment of
creation** so the object is valid from birth; for a complex value object it may
assemble the elements (optionally via a builder). For example, an
`OrderFactory.createFrom(cart)` produces a fully consistent `Order` aggregate —
lines, totals, and status all valid — rather than leaving the client to wire it
together.

**Pitfalls / trade-offs.** A factory is worth it only when construction is
genuinely complicated or reveals too much internal structure; for a simple
object a plain constructor is clearer, and adding a factory is needless
indirection. Note the division of labor: a **factory makes new objects**, while
a **repository reconstitutes existing ones** from storage — conflating the two
blurs whether an object is being born or merely reloaded.

Source: <https://www.domainlanguage.com/ddd/reference/>

### Module

**What it is.** A named partition of the model that groups a cohesive set of
domain concepts — a first-class part of the model itself, not merely a technical
or filesystem convenience. Evans also calls these Packages.

**Why it matters.** Everyone uses modules, but few treat them as part of the
model; code usually gets split along technical-architecture lines or by who
happened to write it. Yet it is not just code being divided but *concepts*, and
there is a limit to how much a person can hold in mind at once. Well-chosen
modules let a reader understand one part of the domain without drowning in the
whole.

**How it's used.** Choose modules that tell the story of the system and each
contain a cohesive set of concepts, and give them names drawn from the
ubiquitous language so the names carry domain insight. Seek **low coupling and
high cohesion** in a conceptual sense — concepts that can be understood and
reasoned about independently — and let the model, not the folder structure,
drive the split. A `billing` module holding invoices, payments, and pricing,
for example, should read as a coherent chapter of the domain, not a grab-bag.

**Pitfalls / trade-offs.** Coupling and cohesion here are about *concepts*, not
just mechanical association counts, so a module that looks tidy by dependency
metrics can still be conceptually muddled. When modules do not come out loosely
coupled, Evans' advice is to treat that as feedback — change the model to
disentangle the concepts (or find an overlooked concept that unifies them)
rather than shuffling code around. And because developers tend to freeze the
module structure early in a project, revisit it as the model deepens; a change in
the language is a change to the model, and that includes its module names.

Source: <https://www.domainlanguage.com/ddd/reference/>

## Extending this reference

This article covers DDD's strategic core (ubiquitous language, bounded context,
context maps with the main integration patterns, and the core/supporting/generic
subdomain distinction) and the full tactical toolkit (entity, value object,
aggregate and aggregate root, domain event, repository, domain service, factory,
and module). It is grounded in Eric Evans' *DDD Reference* and Martin Fowler's
bliki. Related material lives in sibling references: layered, hexagonal, and
clean architecture, CQRS, and event sourcing in `architectural-patterns.md`, and
the underlying object-oriented patterns in `design-patterns.md`.
