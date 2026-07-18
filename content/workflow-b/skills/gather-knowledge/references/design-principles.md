# Software Design Principles

A working reference for the principles that keep code changeable. None of
these are laws in the physical sense; they are heuristics distilled from
decades of maintaining software that outlived its first author. Each entry
states the principle plainly, explains the problem it prevents, shows how to
apply it, and — just as important — names the failure mode you get when you
apply it too hard. Read the pitfalls as carefully as the principles. Most bad
code written in the name of "good design" comes from a principle taken past
the point where it paid for itself.

The through-line across all of them: **isolate what changes from what
doesn't, and depend on stable things.** SOLID, DRY, composition, and the rest
are all specific tactics for that one strategic goal.

---

## The SOLID Principles

SOLID is a mnemonic for five object-oriented design principles introduced by
Robert C. Martin in his 2000 paper *Design Principles and Design Patterns*
(the paper was about "software rot" — how systems degrade under change). The
acronym itself was coined around 2004 by Michael Feathers. The five are meant
to be read together: they describe complementary ways of arranging classes and
dependencies so that change stays local.

### Single Responsibility Principle (SRP)

**What it is** — "There should never be more than one reason for a class to
change." Every module or class should have one responsibility — one axis of
change it is accountable for.

**Why it matters** — When a class serves several concerns, a change to any one
of them forces you to open and re-test the whole class, and risks breaking the
concerns you didn't mean to touch. Focused classes are easier to understand,
easier to test in isolation, and changes to one responsibility don't cascade
into unrelated parts of the system.

**How to apply** — Ask "who asks for changes to this code, and why?" A class
that formats a report *and* computes the report's data has two masters —
accounting wants the numbers right, the design team wants the layout right.
Split them so each answers to one master. A useful smell: if you find yourself
describing a class with "and" ("it parses the file and validates it and writes
it to the database"), those are candidate seams to cut along.

**Pitfalls / trade-offs** — Taken literally, "one reason to change" can be
sliced infinitely fine, leaving you with a swarm of one-method classes and the
real logic scattered so thin that no single file tells you what happens. SRP is
about *cohesion*, not minimalism: things that change together should live
together. Over-splitting trades one kind of coupling (too much in one place)
for another (behavior smeared across many places you must assemble in your
head).

**Source** — https://en.wikipedia.org/wiki/SOLID

### Open/Closed Principle (OCP)

**What it is** — "Software entities should be open for extension, but closed
for modification." You should be able to add new behavior by adding new code,
not by editing code that already works.

**Why it matters** — Every time you modify a tested, working entity to
accommodate a new case, you risk introducing a defect into something that was
already correct. If new requirements can be met by writing *new* classes
instead, the existing code — and everything that depends on it — stays stable.

**How to apply** — Identify the axis along which new cases keep arriving (new
payment methods, new export formats, new shapes to draw) and put an abstraction
across it — an interface or abstract base — so each new case is a new
implementation rather than another branch in a growing `if/else`. Composition
and polymorphism are the usual tools: the caller depends on the abstraction and
never learns the concrete list grew.

**Pitfalls / trade-offs** — You cannot make everything open to extension; every
abstraction you add to permit future extension is complexity you carry now. Guess
the wrong axis and you get plug-in points nobody ever uses while the change that
actually arrives cuts straight across your carefully closed class. The pragmatic
reading is: don't pre-build extension points speculatively — wait until a second
case appears, *then* introduce the abstraction that both cases share. This is
where OCP meets YAGNI.

**Source** — https://en.wikipedia.org/wiki/SOLID

### Liskov Substitution Principle (LSP)

**What it is** — Barbara Liskov's rule, as Martin phrases it: "Functions that
use pointers or references to base classes must be able to use pointers or
references of derived classes without knowing it." A subtype must be usable
anywhere its supertype is expected, without the caller noticing the difference.

**Why it matters** — Polymorphism only works if a derived class honors the
*contract* of its base — not just the method signatures, but the promised
behavior. When a subclass quietly violates an expectation the base class set
(throws where the base returned, narrows what inputs it accepts, weakens a
guarantee callers rely on), every piece of code written against the base type
becomes a latent bug the moment your subtype flows through it.

**How to apply** — Design subclasses so they strengthen nothing the caller
relies on and weaken nothing the base promised: accept at least what the base
accepted, deliver at least what the base guaranteed, and don't throw new kinds
of failure. The classic violation is `Square extends Rectangle`: a rectangle
lets you set width and height independently, a square can't, so code that sets
them separately breaks when handed a square. The fix is usually to stop forcing
an "is-a" relationship that doesn't actually hold under all operations.

**Pitfalls / trade-offs** — LSP is the principle most often violated by
inheritance hierarchies that look right taxonomically ("a square *is a*
rectangle") but wrong behaviorally. Its practical lesson is often
anti-inheritance: if honoring the substitution contract is awkward, the
relationship should probably be composition, not subclassing. Note also that
LSP constrains *your* subclasses — it's not a reason to add defensive
type-checks in callers, which would defeat the polymorphism it's meant to
protect.

**Source** — https://en.wikipedia.org/wiki/SOLID

### Interface Segregation Principle (ISP)

**What it is** — "Clients should not be forced to depend upon interface methods
that they do not use." Prefer many small, role-specific interfaces over one
large general-purpose one.

**Why it matters** — When a client depends on a fat interface, it is coupled to
every method on that interface — including the ones it never calls. A change to
a method some *other* client cares about can force recompilation, re-testing, or
a broken implementation on a client that had nothing to do with it. Narrow
interfaces cut those accidental dependencies.

**How to apply** — Split interfaces along the lines of who uses them. If a
`Machine` interface has `print()`, `scan()`, and `fax()`, a simple printer is
forced to implement `scan` and `fax` with empty or throwing stubs. Break it into
`Printer`, `Scanner`, and `Fax`, and let a multifunction device implement all
three while a plain printer implements only one. Each client then depends on
exactly the role it needs.

**Pitfalls / trade-offs** — Over-segregation produces a cloud of one-method
interfaces that obscure the fact that certain methods genuinely belong together,
and it can create ceremony (many interfaces to declare and wire) out of
proportion to the coupling you actually had. Segregate along real client roles
you can name, not along every individual method by reflex.

**Source** — https://en.wikipedia.org/wiki/SOLID

### Dependency Inversion Principle (DIP)

**What it is** — "One should depend upon abstractions, not concretes." Both
high-level policy and low-level detail should depend on a shared abstraction;
the high-level module should not depend directly on the low-level one.

**Why it matters** — In naive layering, business logic imports and calls
concrete infrastructure (a specific database, a specific mailer). That makes the
valuable, stable policy hostage to volatile details: swap the database and the
business rules must change; test the logic and you must stand up the real
infrastructure. Inverting the dependency — having both sides meet at an
interface the high-level module *owns* — frees the policy from the plumbing.

**How to apply** — Define the abstraction in terms of what the high-level code
needs (`interface UserStore { save(user); find(id); }`), have the low-level
detail implement it, and inject the concrete implementation from outside
(constructor parameter, configuration) rather than constructing it inline. Now
the business logic knows only `UserStore`; the Postgres implementation is a
detail supplied at the edges, and a fake implementation makes the logic testable
without a database.

**Pitfalls / trade-offs** — Not every dependency needs inverting. Wrapping stable,
unlikely-to-change libraries (your language's standard collections, say) behind
hand-rolled abstractions adds indirection that buys you nothing — you'll never
swap them. Overused, DIP produces interfaces with a single permanent
implementation and a maze of injection wiring that makes "what actually runs
here?" hard to answer. Invert dependencies on the things that are *volatile* or
that you genuinely need to substitute (in tests, across environments), not on
everything.

**Source** — https://en.wikipedia.org/wiki/SOLID

---

## DRY — Don't Repeat Yourself

**What it is** — Formulated by Andy Hunt and Dave Thomas in *The Pragmatic
Programmer*: "Every piece of knowledge must have a single, unambiguous,
authoritative representation within a system." Each fact about the system —
a business rule, a constant, a schema — should live in exactly one place.

**Why it matters** — When a piece of knowledge is duplicated, a change to it
must be made in every copy, and the copies drift: you fix the tax rate in three
places and miss the fourth. Single-sourcing means a change is made once and
every dependent part stays consistent by construction. Hunt and Thomas applied
this broadly — not just to code, but to database schemas, build scripts, test
plans, and documentation.

**How to apply** — When you notice the same *knowledge* expressed twice, extract
it: a function, a constant, a shared module, a code generator, or data
normalization in a schema. The emphasis is on knowledge, not text: two functions
that happen to contain similar-looking lines but encode *different* rules that
merely coincide today are not a DRY violation, and merging them couples two
things that should be free to diverge.

**Pitfalls / trade-offs** — DRY's dangerous failure mode is premature
abstraction: collapsing two things that look alike but aren't the same
knowledge, producing a rigid shared abstraction that both callers must fight as
their needs diverge. The counter-heuristic is **AHA — Avoid Hasty
Abstractions**: tolerate a little duplication until the duplication proves it's
genuine (the "rule of three" — wait for a third occurrence). A small amount of
copied code is cheaper to fix later than a wrong abstraction is to unwind. The
opposite extreme, WET ("write everything twice"), is the redundancy DRY exists
to prevent — but AHA reminds you the cure can be worse than the disease.

**Source** — https://en.wikipedia.org/wiki/Don%27t_repeat_yourself

---

## KISS — Keep It Simple, Stupid

**What it is** — A design maxim attributed to aircraft engineer Kelly Johnson at
Lockheed's Skunk Works: most systems work best if they are kept simple rather
than made complicated, so simplicity should be an explicit design goal.

**Why it matters** — Johnson's original framing is instructive: he challenged
engineers to design a jet that an average mechanic could repair in the field
with basic tools. The "stupid" isn't an insult to the user — it names the gap
between how clever the design is and how much sophistication is available when
something goes wrong. Complex software has the same problem: the person
debugging it at 3am (often you, months later) has far less context than the
person who wrote it. Simple systems have fewer places to hide bugs and fewer
interactions to reason about.

**How to apply** — Prefer the plainest construction that solves the actual
problem: a straightforward function over a configurable framework, a flat list
over a class hierarchy, boring code over clever code. When two solutions work,
take the one a tired stranger could read. KISS is the family resemblance behind
DRY, YAGNI, and the Unix philosophy of small composable tools, and it echoes
Einstein's paraphrased guidance to make things "as simple as possible, but no
simpler."

**Pitfalls / trade-offs** — "Simple" is not the same as "easy" or "short."
Collapsing necessary structure — skipping error handling, cramming distinct
concerns into one function to reduce file count — is false simplicity that
produces something harder to change, not easier. And "as simple as possible, but
no simpler" is the whole warning: some problems are irreducibly complex, and
pretending otherwise just moves the complexity somewhere less visible.

**Source** — https://en.wikipedia.org/wiki/KISS_principle

---

## YAGNI — You Aren't Gonna Need It

**What it is** — An Extreme Programming principle, championed by Martin Fowler:
don't build a capability until it's actually required. Resist adding features,
configuration, and flexibility for needs you merely anticipate.

**Why it matters** — Fowler breaks the cost of a speculative ("presumptive")
feature into four parts. **Cost of build**: the effort to analyze, code, and
test something that may never be used. **Cost of delay**: that effort could have
shipped a feature you *do* need, sooner. **Cost of carry**: the speculative code
makes the whole codebase harder to understand and change — as Fowler puts it, an
extensibility point that's never used "isn't just wasted effort, it's likely to
also get in your way." **Cost of repair**: when the future arrives and doesn't
match your guess, you must rework or work around what you built. Compounding all
this: studies suggest only about a third of carefully planned features actually
move the metric they were meant to.

**How to apply** — Build for the requirements you have now, and trust that you
can add the capability when the need is real. When tempted to add a
configuration knob, a generalized abstraction, or a "we'll probably need this"
hook, stop and ask whether a concrete need exists today. If not, leave it out
and note the possibility.

**Pitfalls / trade-offs** — YAGNI is frequently misquoted as a license to skip
quality work. Fowler is explicit that it does **not** apply to refactoring,
testing, or continuous-delivery infrastructure — those are what *make* deferring
decisions safe. YAGNI restricts speculative *feature complexity*, not the
practices that keep code malleable. And the principle depends on that
malleability: in a codebase that's painful to change, "add it later" can be more
expensive than building it now, which is exactly why YAGNI and disciplined
refactoring are a package deal.

**Source** — https://martinfowler.com/bliki/Yagni.html

---

## Law of Demeter (Principle of Least Knowledge)

**What it is** — Proposed by Ian Holland at Northeastern University in 1987 (part
of the Demeter Project). A method should only talk to its immediate
collaborators — "only talk to your friends; don't talk to strangers." Concretely,
a method may call methods on: the object itself, its own fields, its parameters,
objects it creates locally, and (loosely) globals in scope — but not on objects
it reached *through* another object.

**Why it matters** — When code reaches through one object to get at another
(`order.getCustomer().getAddress().getCity()`), it silently depends on the entire
chain of intermediate structure. Any link that changes shape breaks the caller,
even though the caller never asked to know about the middle objects. Limiting
each unit to its direct friends keeps that knowledge — and the coupling it
creates — contained, which lowers the odds of breakage when internals shift.

**How to apply** — The one-dot heuristic: `a.method()` respects the law;
`a.getB().getC()` is a "train wreck" that usually doesn't. Instead of walking the
chain, ask the nearest friend to do the work: give `Order` a `shippingCity()`
method (or better, `Order` tells the shipper what it needs) rather than having
callers navigate its internals. The analogy from the literature: you tell the dog
to walk, you don't reach in and command its legs.

**Pitfalls / trade-offs** — Followed dogmatically, the law forces you to write a
proliferation of wrapper/forwarding methods to propagate calls one hop at a time,
which can bloat interfaces with delegating boilerplate and add indirection (and
some runtime cost). It's a heuristic about *coupling through navigation*, not a
literal ban on chained calls — fluent builders and pipelines chain dots without
exposing internal structure, and those are fine. Apply it to reduce reaching into
other objects' guts, not to punish every dot.

**Source** — https://en.wikipedia.org/wiki/Law_of_Demeter

---

## Composition Over Inheritance

**What it is** — Favor assembling behavior from smaller collaborating objects
(objects hold references to other objects and delegate to them — "has-a") over
building tall class hierarchies where behavior is acquired by subclassing
("is-a"). The delegation is sometimes called method forwarding.

**Why it matters** — Inheritance couples a subclass tightly to its parent's
implementation and freezes the relationship at compile time. Three recurring
problems follow. **Combinatorial explosion**: modeling every mix of behaviors as
a class (`VisibleAndSolidAndMovable`) produces a mass of near-duplicate classes.
**The fragile base class**: a change high in the hierarchy ripples unpredictably
into distant descendants. **Rigidity**: subtyping is static in most languages and
can't be changed at runtime. Composition sidesteps all three — behaviors become
independent components you can mix, swap, and even re-wire while the program runs.

**How to apply** — Instead of `class MallardDuck extends Duck` hard-coding a fly
behavior, give `Duck` a `FlyBehavior` field and a `QuackBehavior` field, and
delegate to them. Now a duck that can't fly just gets a `NoFly` component,
combinations are configuration rather than new classes, and you can change a
duck's flying at runtime. Define the pluggable behaviors as interfaces so
implementations are interchangeable — this is composition, DIP, and OCP working
together.

**Pitfalls / trade-offs** — Composition's cost is boilerplate: forwarding methods
that exist only to delegate to a component. (Modern languages soften this — Go's
embedding, Kotlin's delegation, Rust's traits, C#'s default interface methods
generate much of the forwarding for you.) And "composition over inheritance" is a
*default preference*, not a prohibition: genuine, stable "is-a" relationships that
honor Liskov substitution are exactly what inheritance is for. Don't contort a
real hierarchy into awkward composition out of dogma — the guidance is to reach
for composition *first*, because most reuse relationships turn out not to be true
subtyping.

**Source** — https://en.wikipedia.org/wiki/Composition_over_inheritance

---

## Encapsulate What Varies

**What it is** — A foundational principle behind most design patterns: identify
the parts of your program that are likely to change, and isolate them from the
parts that stay stable, so a change to a volatile part doesn't ripple into the
stable ones.

**Why it matters** — Change is where cost lives. If the volatile aspect of your
program (a pricing rule, a storage backend, an algorithm choice) is tangled
through code that otherwise never changes, every revision to it forces you into —
and risks breaking — the stable code around it. Drawing a boundary around what
varies means you can extend or replace it independently, and the rest of the
system doesn't feel it.

**How to apply** — Find the aspect that keeps changing and put it behind a stable
boundary: extract a fluctuating computation into its own method, or a family of
interchangeable behaviors behind an interface or abstract class so different
implementations can be swapped in without touching callers. A tax calculation
that keeps sprouting new country-specific cases, for instance, gets pulled out
behind a `TaxCalculator` abstraction; new countries become new implementations,
and the order-processing code that uses it never changes. This is the seed of
Strategy, State, and many other patterns.

**Pitfalls / trade-offs** — The hard part is predicting *what* will actually vary.
Encapsulate the wrong axis and you've added a boundary and its indirection around
something that never changes, while the real change cuts across your abstraction.
Like OCP, this pairs with YAGNI: it's often cheaper to wait for change to reveal
itself — encapsulate the variation you've *seen*, not every variation you can
imagine.

**Source** — https://refactoring.guru/design-patterns/design-principles

---

## Program to an Interface, Not an Implementation

**What it is** — Depend on *what* a collaborator does (an abstraction — an
interface or abstract type) rather than on *how* it does it (a specific concrete
class). The interface is a contract; client code is written against the contract,
not against any particular implementation of it.

**Why it matters** — When code names a concrete class directly, it's welded to
that class: you can't substitute a different implementation, test with a fake, or
let the object vary at runtime. Depending on an interface instead makes
implementations interchangeable — the client says, in effect, "I need any object
that can do *this*; I don't care what class it is" — which is the basis of
polymorphism, reuse, and testability.

**How to apply** — Extract the behavior a client needs into an interface, and
have the client hold a reference of the interface type while a concrete class is
supplied from outside. If your code will eventually support several kinds of
server, define a `Server` interface up front and have each variety implement it,
so the client works against `Server` and never against `PostgresServer`
specifically. The *Extract Interface* refactoring is the mechanical way to
introduce this after the fact: pull an interface off an existing concrete class
to break the client's dependency on it.

**Pitfalls / trade-offs** — Not everything deserves an interface. An abstraction
with exactly one permanent implementation is pure ceremony — indirection you
maintain and readers must trace, buying flexibility you never use. Introduce the
interface when you actually have (or clearly foresee) more than one
implementation, or a genuine need to substitute one in testing. This is the
close cousin of DIP, and it obeys the same restraint: abstract the volatile and
the substitutable, not everything.

**Source** — https://refactoring.guru/design-patterns/design-principles

---

## Separation of Concerns

**What it is** — A complex problem should be divided into distinct *concerns* —
aspects or issues — that can be analyzed and addressed individually. A concern is
any aspect that deserves focused attention: a functional domain, an architectural
layer, a quality like security. The term was coined by Edsger W. Dijkstra in his
1974 paper "On the Role of Scientific Thought," arguing that clear thinking
requires studying one aspect in isolation while acknowledging the others exist.

**Why it matters** — Human attention is finite. When several concerns are
interleaved in one place, you can't reason about any of them without dragging in
all the others, and a change to one risks disturbing the rest. Separating them
lowers the cognitive load, contains the blast radius of change, and improves
reliability and maintainability — each concern can be understood, tested, and
evolved on its own.

**How to apply** — The most familiar embodiment is modularity: each module
encapsulates a single concern behind an interface. The web stack is the textbook
example — HTML carries content, CSS carries presentation, JavaScript carries
behavior — as is the layered network protocol stack, where each layer handles its
own concern independently. Cross-cutting concerns that resist tidy modular
boundaries (logging, security) are what aspect-oriented programming was invented
to separate. You can separate along several axes: by size (modularity), by view
(data flow vs. control flow), by quality (correctness vs. efficiency), or
temporally (sequencing the work).

**Pitfalls / trade-offs** — Concerns don't always partition cleanly; forcing a
separation where the real problem is genuinely entangled can spread one
conceptual operation across many modules, so following a single behavior means
hopping through layers. And separation adds interfaces and indirection — worth it
when the concerns truly change independently, overhead when they don't. Separate
where the seams are real.

**Source** — https://en.wikipedia.org/wiki/Separation_of_concerns

---

## Tell, Don't Ask

**What it is** — Rather than pulling data out of an object and acting on it from
outside, tell the object what you want done and let it act on its own data. As
Martin Fowler puts it, the principle "reminds us that rather than asking an object
for data and acting on that data, we should instead tell an object what to do."

**Why it matters** — It keeps data together with the behavior that operates on it
— the core bet of object orientation, since an object bundles state and the
operations on that state, and a change to one usually implies a change to the
other. When callers repeatedly fetch an object's fields and compute over them
outside the object, that logic gets scattered across every caller and duplicated;
moving it inside raises cohesion and means the rule lives in exactly one place.

**How to apply** — Watch for code that queries an object and then makes a decision
on its behalf: `if (account.getBalance() < amount) …` scattered across callers
should become `account.withdraw(amount)`, with the check living inside `Account`.
Look for "ask" patterns — a getter immediately followed by logic about what was
gotten — and push that logic into the object that owns the data.

**Pitfalls / trade-offs** — Fowler is pointed about not taking this dogmatically:
pushing it to the limit means eliminating every query method, which can produce
more convoluted code than it prevents. Some information genuinely needs to be
asked for — reporting, display, and code that lives in a different layer than the
data all have legitimate reasons to query. He treats Tell-Don't-Ask as a prompt
to *notice* where behavior belongs, not a rule to obey, and notes that co-locating
data and behavior sometimes rightly yields to concerns like proper layering.

**Source** — https://martinfowler.com/bliki/TellDontAsk.html
