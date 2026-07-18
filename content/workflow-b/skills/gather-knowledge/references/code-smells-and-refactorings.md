# Code Smells & Refactorings — A Working Reference

A practical catalog of the code smells and refactorings popularized by
Martin Fowler's *Refactoring* and organized by refactoring.guru. A **code
smell** is a surface indication that usually corresponds to a deeper
problem in the system — not a bug, but a hint that the design is drifting.
A **refactoring** is a small, behavior-preserving change to the structure
of the code that pays down that drift.

The two halves of this document are meant to be read together: smells tell
you *where* something is wrong and *why* it hurts; refactorings are the
named moves that fix it. Each smell entry ends by naming the refactorings
that treat it, and each refactoring entry says when to reach for it.

A note on naming: Fowler's second edition (2018) renamed many
refactorings (e.g. *Extract Method* → *Extract Function*, *Introduce Null
Object* → *Introduce Special Case*). This reference uses the classic names
that refactoring.guru uses, and lists the modern equivalents in the final
section so you can map between the two vocabularies.

---

## Part 1 — Code Smells

Smells are grouped into five families by the kind of trouble they cause.

- **Bloaters** — code that has grown to unwieldy size.
- **Object-Orientation Abusers** — incomplete or wrong use of OO features.
- **Change Preventers** — structures that force one change to ripple.
- **Dispensables** — things whose absence would make the code cleaner.
- **Couplers** — excessive coupling, or the over-delegation that replaces
  it.

---

### 1. Bloaters

Bloaters are code, methods, and classes that have swollen to proportions
that make them hard to work with. They rarely appear overnight; they
accumulate as feature after feature is bolted onto the same place because
that is the path of least resistance.

#### Long Method

**Signs / symptoms.** A method holds too many lines of code. As a rule of
thumb, anything longer than about ten lines should prompt you to ask
whether it is doing too much.

**Why it's a problem.** The longer a method is, the harder it is to
understand, and long methods hide the seams where responsibilities could
be separated. New code keeps landing inside them because adding a few
lines to an existing method feels cheaper than creating a new one — so
they only grow.

**How to fix.** The workhorse is **Extract Method** — pull a coherent
fragment into its own well-named method. When local variables get in the
way, use **Replace Temp with Query**, **Introduce Parameter Object**, or
**Preserve Whole Object** to thin the parameter and variable set. If the
locals are too tangled to extract at all, escalate to **Replace Method
with Method Object**. For long conditional blocks, **Decompose
Conditional** breaks the branches into named methods.

**Source.** https://refactoring.guru/smells/long-method

#### Large Class

**Signs / symptoms.** A single class carries too many fields, too many
methods, or too many lines — work that should be spread across several
classes.

**Why it's a problem.** Just as with long methods, developers find it
mentally cheaper to add a feature to an existing class than to create a
new one, so classes accrete responsibilities. A large class is hard to
hold in your head and tends to hide duplicated code inside itself.

**How to fix.** **Extract Class** peels a cohesive slice of behavior into
its own component. **Extract Subclass** moves behavior that only some
instances use, and **Extract Interface** names the slice of the API that
clients actually depend on. For a class that mixes GUI concerns with
domain data, **Duplicate Observed Data** splits the domain data into its
own object and keeps the copies in sync.

**Source.** https://refactoring.guru/smells/large-class

#### Primitive Obsession

**Signs / symptoms.** Primitives stand in for small objects — a bare
string or number used for currency, a phone number, a range, or a
coordinate. Constants encode meaning (`USER_ADMIN_ROLE = 1`). String
constants are used as field names to index into arrays.

**Why it's a problem.** Primitives are convenient, so the habit spreads: a
codebase simulates types with loose sets of numbers or strings, scattering
validation and formatting logic wherever the primitive is touched. There
is no single place to put behavior that belongs to the concept.

**How to fix.** **Replace Data Value with Object** turns a lonely
primitive field into a small class. Groups of primitives that travel
together become an object via **Introduce Parameter Object** or **Preserve
Whole Object**. Type codes become real types with **Replace Type Code with
Class**, **Replace Type Code with Subclasses**, or **Replace Type Code
with State/Strategy**. An array holding heterogeneous data becomes an
object with named fields via **Replace Array with Object**.

**Source.** https://refactoring.guru/smells/primitive-obsession

#### Long Parameter List

**Signs / symptoms.** A method takes more than about three or four
parameters, making it hard to read and easy to call incorrectly.

**Why it's a problem.** Long lists usually mean several algorithms were
merged into one method, or that data is being passed in explicitly to
avoid a dependency. Every extra parameter is one more thing the caller
must assemble correctly and one more axis on which the method can change.

**How to fix.** If an argument is just the result of calling another
object you already have, use **Replace Parameter with Method Call**. If
several arguments come from one object, pass that object with **Preserve
Whole Object**. If a bag of arguments recurs across methods, gather them
with **Introduce Parameter Object**.

**Source.** https://refactoring.guru/smells/long-parameter-list

#### Data Clumps

**Signs / symptoms.** The same cluster of variables appears in several
places — fields grouped in multiple classes, or the same parameters listed
in many method signatures. A quick test: delete one value from the group;
if the rest no longer make sense on their own, you have a genuine clump.

**Why it's a problem.** Clumps signal poor structure and are usually the
fingerprint of copy-paste programming. The data clearly forms a concept,
but that concept has no home, so operations on it are scattered.

**How to fix.** Give the clump a class of its own with **Extract Class**
for fields, and **Introduce Parameter Object** or **Preserve Whole
Object** where it appears as parameters. Then move the behavior that
operates on the clump into the new class.

**Source.** https://refactoring.guru/smells/data-clumps

---

### 2. Object-Orientation Abusers

These smells all come from applying object-oriented principles
incompletely or incorrectly — inheritance used for the wrong reasons,
polymorphism replaced by conditionals, and so on.

#### Alternative Classes with Different Interfaces

**Signs / symptoms.** Two classes do the same job but expose it through
differently named methods.

**Why it's a problem.** Whoever wrote the second class probably did not
know the first one already existed. The duplication is now split across
two incompatible interfaces, so clients cannot treat the classes
interchangeably.

**How to fix.** Align the interfaces: **Rename Method** to match names,
**Add Parameter** and **Parameterize Method** to reconcile signatures, and
**Move Method** to relocate behavior so the classes truly match. Once they
line up, **Extract Superclass** to capture the shared part — after which
one of the duplicate classes can often be deleted entirely.

**Source.**
https://refactoring.guru/smells/alternative-classes-with-different-interfaces

#### Refused Bequest

**Signs / symptoms.** A subclass uses only a fraction of what it inherits.
The unwanted methods and fields either sit unused or are overridden to do
nothing or to throw.

**Why it's a problem.** The inheritance was set up to reuse superclass
code even though the two classes are conceptually unrelated (the classic
image: a `Dog` extending `Chair` because both have four legs). Inheritance
implies "is a," and here that promise is false, which misleads every
reader.

**How to fix.** If there is no real "is a" relationship, use **Replace
Inheritance with Delegation** — hold the former superclass in a field and
delegate to it. If the relationship is legitimate but the hierarchy is
wrong, **Extract Superclass** to lift the genuinely shared members into a
new parent both classes can inherit.

**Source.** https://refactoring.guru/smells/refused-bequest

#### Switch Statements

**Signs / symptoms.** A complex `switch`, or an equivalent chain of `if`
statements branching on a type code or class.

**Why it's a problem.** The same switch tends to be duplicated across the
program, so adding a new case means hunting down and editing every copy.
This is exactly the work polymorphism is meant to eliminate — "when you
see `switch`, think of polymorphism."

**How to fix.** Isolate the switch with **Extract Method** and relocate it
with **Move Method**. Then replace the conditional itself: **Replace Type
Code with Subclasses** or **Replace Type Code with State/Strategy** to
give each case a class, followed by **Replace Conditional with
Polymorphism**. When a switch dispatches on a parameter value, **Replace
Parameter with Explicit Methods** can split it apart; when a branch guards
against a missing object, **Introduce Null Object** removes the check.

**Source.** https://refactoring.guru/smells/switch-statements

#### Temporary Field

**Signs / symptoms.** A field holds a value only during certain
operations and sits empty the rest of the time.

**Why it's a problem.** Readers reasonably expect a field to always mean
something. A field that is populated only mid-algorithm violates that
expectation and makes the object hard to reason about. It usually exists
because an algorithm needed many inputs and the author preferred fields
over a long parameter list.

**How to fix.** **Extract Class** the temporary fields and the code that
uses them into a dedicated class (a method object), so those fields live
only where they are meaningful. Where code branches on whether the field
is populated, **Introduce Null Object** can replace the checks.

**Source.** https://refactoring.guru/smells/temporary-field

---

### 3. Change Preventers

These smells mean that a change in one place forces you to make many other
changes elsewhere. The more scattered those edits, the more likely you are
to miss one.

#### Divergent Change

**Signs / symptoms.** You find yourself changing many unrelated methods in
one class for a single reason — e.g. adding a product type forces edits to
the finding, displaying, and ordering methods all in the same class.

**Why it's a problem.** The class has more than one reason to change; it
mixes concerns that ought to be separable. This is usually a symptom of
weak structure or duplicated code.

**How to fix.** **Extract Class** to split the class along the axes of
change so each resulting class changes for one reason. When several
classes share the diverging behavior, reorganize them with **Extract
Superclass** and **Extract Subclass**.

**Source.** https://refactoring.guru/smells/divergent-change

#### Parallel Inheritance Hierarchies

**Signs / symptoms.** Every time you add a subclass to one hierarchy, you
are forced to add a matching subclass to another hierarchy.

**Why it's a problem.** The two hierarchies are locked in step, so they
grow together and duplicate each other's structure — more to maintain and
easy to get out of sync. (It is a special case of Shotgun Surgery.)

**How to fix.** De-duplicate by making one hierarchy refer to instances of
the other, then dissolve the redundant hierarchy using **Move Method** and
**Move Field** to relocate its behavior onto the surviving classes.

**Source.** https://refactoring.guru/smells/parallel-inheritance-hierarchies

#### Shotgun Surgery

**Signs / symptoms.** A single conceptual change requires many small edits
scattered across many different classes.

**Why it's a problem.** One responsibility has been smeared across the
codebase, so no one place owns it. It is the mirror image of Divergent
Change and often results from pushing that refactoring too far.

**How to fix.** Pull the scattered pieces back together with **Move
Method** and **Move Field**, concentrating the responsibility in one
class. If that leaves a class with almost nothing left, fold it in with
**Inline Class**.

**Source.** https://refactoring.guru/smells/shotgun-surgery

---

### 4. Dispensables

A dispensable is something pointless whose removal would make the code
cleaner and easier to understand.

#### Comments

**Signs / symptoms.** A method is padded with explanatory comments that
narrate what the code is doing.

**Why it's a problem.** Comments are often written with the best of
intentions but end up as deodorant for code that is not clear on its own.
"The best comment is a good name for a method or class." When a comment
explains *what*, the code should have been made to say it.

**How to fix.** **Extract Variable** to name a confusing sub-expression.
**Extract Method** to turn a commented block into a method whose name says
what the comment did, and **Rename Method** to make an existing method
self-explanatory. When a comment states a precondition, **Introduce
Assertion** to make that assumption executable. (Comments that explain
*why* a non-obvious decision was made are legitimate and should stay.)

**Source.** https://refactoring.guru/smells/comments

#### Duplicate Code

**Signs / symptoms.** Two fragments look almost identical — including
subtler cases where the code reads differently but computes the same
thing.

**Why it's a problem.** Every copy must be found and updated together, so
duplication multiplies maintenance cost and invites bugs when one copy is
missed. It arises from copy-paste under deadline pressure and from
different people solving the same problem independently.

**How to fix.** Within one class or its subclasses, **Extract Method** and
call it from both sites. In subclasses, hoist shared members with **Pull
Up Field** and shared constructor logic with **Pull Up Constructor Body**;
where the code is similar but not identical, **Form Template Method** or
**Substitute Algorithm**. Across unrelated classes, **Extract Superclass**
(or **Extract Class** when a superclass is awkward). For duplication inside
conditionals, use **Consolidate Conditional Expression** and **Consolidate
Duplicate Conditional Fragments**.

**Source.** https://refactoring.guru/smells/duplicate-code

#### Data Class

**Signs / symptoms.** A class contains only fields and crude getters and
setters, with no behavior of its own — a passive container that other
classes manipulate.

**Why it's a problem.** Objects earn their keep by pairing data with the
behavior that operates on it. A data class pushes that behavior out into
its clients, where it tends to be duplicated, and leaves the data
unprotected.

**How to fix.** Lock down the data with **Encapsulate Field** and
**Encapsulate Collection**, and tighten the API with **Remove Setting
Method** and **Hide Method** where callers should not have full access.
Then find the client code that operates on this data and bring it home
with **Move Method** (using **Extract Method** first to isolate the piece
to move).

**Source.** https://refactoring.guru/smells/data-class

#### Dead Code

**Signs / symptoms.** A variable, parameter, field, method, or class is no
longer used — typically because it became obsolete.

**Why it's a problem.** Unused code still has to be read, understood, and
navigated around; it lies about what the system does. It accumulates as
requirements shift and after bug fixes that were never cleaned up, and it
hides in unreachable conditional branches.

**How to fix.** Delete it — the simplest treatment, and modern IDEs will
locate most of it. For an unnecessary class, fold it in with **Inline
Class** or **Collapse Hierarchy**; for a now-unused argument, **Remove
Parameter**.

**Source.** https://refactoring.guru/smells/dead-code

#### Lazy Class

**Signs / symptoms.** A class does too little to justify its existence.
"If a class doesn't do enough to earn your attention, it should be
deleted."

**Why it's a problem.** Every class costs comprehension and maintenance
overhead. One that barely pulls its weight — often the residue of an
earlier refactoring, or a placeholder for planned work that never arrived
— is pure overhead.

**How to fix.** **Inline Class** to merge a near-useless class into its
main user, or **Collapse Hierarchy** when a subclass adds almost nothing
over its parent.

**Source.** https://refactoring.guru/smells/lazy-class

#### Speculative Generality

**Signs / symptoms.** An unused class, method, field, or parameter that
exists only to support functionality someone anticipated but never built.

**Why it's a problem.** "Just in case" flexibility — abstract hooks,
extra parameters, hierarchies with a single implementation — adds
complexity that everyone pays for now to serve a need that may never come.

**How to fix.** Remove the unused generality: **Collapse Hierarchy** for a
needless abstract layer, **Inline Class** and **Inline Method** for
pass-through indirection, **Remove Parameter** for arguments nobody uses,
and delete unused fields outright. (Exception: framework code may keep
extension points its users genuinely need, and take care not to delete
members that only tests currently use.)

**Source.** https://refactoring.guru/smells/speculative-generality

---

### 5. Couplers

These smells all involve too much coupling between classes — or the
opposite failure, where coupling has been traded for excessive delegation.

#### Feature Envy

**Signs / symptoms.** A method is more interested in another class's data
than in its own, calling that other object's accessors far more than it
touches its own fields.

**Why it's a problem.** Data and the behavior that uses it should live
together — "if things change at the same time, keep them in the same
place." A method that reaches across the boundary duplicates knowledge and
increases coupling. It commonly appears right after fields have been moved
into a data class while their behavior stayed behind.

**How to fix.** **Move Method** to put the method with the data it envies.
If only part of the method is envious, **Extract Method** that part first,
then move it; if the method draws on several classes, split it so each
piece lands with the data it uses. (Exception: patterns like Strategy and
Visitor deliberately separate behavior from data.)

**Source.** https://refactoring.guru/smells/feature-envy

#### Inappropriate Intimacy

**Signs / symptoms.** One class dives into the private fields and methods
of another; two classes are entangled in each other's internals.

**Why it's a problem.** "Good classes should know as little about each
other as possible." Intimacy breaks encapsulation and welds the two
classes together, so neither can be understood, changed, or reused
independently.

**How to fix.** **Move Method** and **Move Field** to put things where
they belong. **Extract Class** to give a shared concern its own home, or
**Hide Delegate** to route access through a clean interface. **Change
Bidirectional Association to Unidirectional** when the dependency only
needs to run one way. When a subclass is too intimate with its superclass,
**Replace Delegation with Inheritance** may formalize the relationship.

**Source.** https://refactoring.guru/smells/inappropriate-intimacy

#### Incomplete Library Class

**Signs / symptoms.** A library class lacks a method you need, and because
the library is read-only you cannot simply add it.

**Why it's a problem.** The library author did not build (or would not
add) the feature, yet rewriting the library from scratch is wasteful. You
need to extend it without owning it.

**How to fix.** For one or two missing methods, **Introduce Foreign
Method** — a method in your own client class that takes the library object
as an argument. For a larger gap, **Introduce Local Extension** — a
subclass or wrapper that adds the methods while still building on the
existing library.

**Source.** https://refactoring.guru/smells/incomplete-library-class

#### Message Chains

**Signs / symptoms.** A sequence of calls that walks from object to
object, like `a.b().c().d()`, each call returning the object the next call
is made on.

**Why it's a problem.** The client is coupled to the shape of the whole
navigation path. Any change to the relationships between those
intermediate objects forces a change to the client.

**How to fix.** **Hide Delegate** — add a method on the first object that
performs the walk internally, so the client asks once. When the useful
work sits at the end of the chain, **Extract Method** it and **Move
Method** it closer to the start. (Do not overdo it: hiding every delegate
produces the opposite smell, Middle Man.)

**Source.** https://refactoring.guru/smells/message-chains

#### Middle Man

**Signs / symptoms.** A class does little but forward calls to another
class — most of its methods just delegate.

**Why it's a problem.** An object that only passes messages along adds a
layer to read through without adding value. It often results from over-
eager Hide Delegate, or from a once-useful class whose real work has
migrated elsewhere, leaving an empty shell.

**How to fix.** **Remove Middle Man** — let clients talk to the delegate
directly and drop the pass-through methods. (Exception: a middle man that
is a deliberate Proxy or Decorator, or one that exists to break a
dependency, is doing real work and should stay.)

**Source.** https://refactoring.guru/smells/middle-man

---

## Part 2 — Refactorings

Refactorings are named, behavior-preserving transformations. They are
grouped here into six families. Each is described by **what it does** and
**when to use** it — the smells and situations that call for it. Many
refactorings have an inverse in the same list (Extract/Inline,
Pull Up/Push Down, Change Value to Reference/Reference to Value); which
direction you go depends on which way the design has drifted.

---

### Composing Methods

Much of refactoring is about getting methods into good shape: streamlining
what a method does, removing duplication inside it, and untangling local
variables so the method can be broken up.

**Extract Method**
- *What it does.* Takes a coherent fragment of code, moves it into a new
  method with a name that describes its purpose, and replaces the original
  fragment with a call to that method.
- *When to use.* The single most-used refactoring — reach for it whenever
  a method is too long, whenever a comment is explaining a block of code,
  or whenever a fragment recurs. It is the first step in treating Long
  Method, Duplicate Code, Comments, and Feature Envy.
- *Source.* https://refactoring.guru/extract-method

**Inline Method**
- *What it does.* Replaces every call to a method with the method's body,
  then deletes the method.
- *When to use.* When the body is as clear as the name and the indirection
  earns nothing — often to remove speculative indirection or before
  re-splitting a group of methods differently.
- *Source.* https://refactoring.guru/inline-method

**Extract Variable**
- *What it does.* Puts the result of a complex expression (or a piece of
  it) into a well-named local variable that explains what it means.
- *When to use.* When an expression is hard to read, or a comment is
  needed to explain what a sub-expression computes. Frequently a precursor
  to Extract Method.
- *Source.* https://refactoring.guru/extract-variable

**Inline Temp**
- *What it does.* Replaces references to a temporary variable with the
  expression that was assigned to it, then removes the variable.
- *When to use.* When a temp holds nothing more than a simple expression
  and is getting in the way of another refactoring (typically Replace Temp
  with Query). The inverse of Extract Variable.
- *Source.* https://refactoring.guru/inline-temp

**Replace Temp with Query**
- *What it does.* Moves the expression behind a temporary variable into
  its own method that returns the result, and replaces uses of the temp
  with calls to that method.
- *When to use.* When a local variable stores a computed value for reuse —
  turning it into a query makes the value available elsewhere and clears
  locals out of the way so a long method can be split.
- *Source.* https://refactoring.guru/replace-temp-with-query

**Split Temporary Variable**
- *What it does.* Introduces a separate variable for each distinct thing a
  reused variable stands for, so each holds exactly one responsibility.
- *When to use.* When one local (other than a loop counter or an
  accumulator) is assigned more than once for unrelated purposes. Reusing
  a variable for two meanings confuses readers and blocks extraction.
- *Source.* https://refactoring.guru/split-temporary-variable

**Remove Assignments to Parameters**
- *What it does.* Replaces a parameter that gets reassigned inside a method
  with a fresh local variable.
- *When to use.* Whenever the method body assigns to its own parameter.
  Reassigned parameters obscure whether the parameter still refers to the
  passed-in argument and cause confusion with by-reference passing.
- *Source.* https://refactoring.guru/remove-assignments-to-parameters

**Replace Method with Method Object**
- *What it does.* Turns a method into a class of its own, with the former
  local variables becoming fields, so the pieces can then be extracted
  freely.
- *When to use.* When a method is long *and* its local variables are so
  interdependent that Extract Method cannot get a clean cut. The escalation
  path for the hardest Long Methods.
- *Source.* https://refactoring.guru/replace-method-with-method-object

**Substitute Algorithm**
- *What it does.* Replaces the body of a method with a different, clearer
  algorithm that produces the same results.
- *When to use.* When you have found a simpler or better way to do what a
  method does, or need to align a method with another to remove
  duplication.
- *Source.* https://refactoring.guru/substitute-algorithm

---

### Moving Features Between Objects

These refactorings move responsibilities to where they belong — relocating
methods and fields, carving out new classes, folding useless ones away,
and managing how much one class knows about another.

**Move Method**
- *What it does.* Creates a copy of a method in the class that uses it most
  and turns the original into a delegate or removes it.
- *When to use.* When a method touches another class's data more than its
  own — the core treatment for Feature Envy, Switch Statements,
  Inappropriate Intimacy, and Shotgun Surgery.
- *Source.* https://refactoring.guru/move-method

**Move Field**
- *What it does.* Creates the field in the class that uses it most and
  redirects all references to the new home.
- *When to use.* When a field is used more by another class than by its
  owner; usually paired with Move Method when reorganizing responsibilities.
- *Source.* https://refactoring.guru/move-field

**Extract Class**
- *What it does.* Creates a new class and moves a related subset of fields
  and methods into it.
- *When to use.* When one class is doing the work of two — the treatment
  for Large Class, Data Clumps, Divergent Change, and Temporary Field.
- *Source.* https://refactoring.guru/extract-class

**Inline Class**
- *What it does.* Moves all of a class's members into another class and
  deletes the emptied one.
- *When to use.* When a class no longer earns its keep and has no planned
  responsibilities — the treatment for Lazy Class and part of Shotgun
  Surgery. The inverse of Extract Class.
- *Source.* https://refactoring.guru/inline-class

**Hide Delegate**
- *What it does.* Adds a delegating method to a server class so clients
  call it instead of reaching through to the object it holds.
- *When to use.* When clients navigate `a.getB().doSomething()` — hiding
  the delegate breaks Message Chains and reduces coupling, so clients no
  longer depend on the intermediate object.
- *Source.* https://refactoring.guru/hide-delegate

**Remove Middle Man**
- *What it does.* Removes pass-through delegating methods and lets clients
  call the delegate directly.
- *When to use.* When a class does little but forward calls — the treatment
  for Middle Man. The inverse of Hide Delegate; balance the two.
- *Source.* https://refactoring.guru/remove-middle-man

**Introduce Foreign Method**
- *What it does.* Adds the method you wish a library class had to a client
  class, passing the library object in as an argument.
- *When to use.* When a read-only library class is missing one or two
  methods you need — a lightweight treatment for Incomplete Library Class.
- *Source.* https://refactoring.guru/introduce-foreign-method

**Introduce Local Extension**
- *What it does.* Creates a new class — a subclass or a wrapper of the
  library class — that provides the missing methods.
- *When to use.* When you need several methods a library class lacks, too
  many to justify scattering foreign methods. The heavier treatment for
  Incomplete Library Class.
- *Source.* https://refactoring.guru/introduce-local-extension

---

### Organizing Data

These refactorings make data easier to work with: replacing bare
primitives with rich objects, controlling access to fields and
collections, and managing associations and type codes.

**Self Encapsulate Field**
- *What it does.* Routes even a class's own access to a private field
  through getter and setter methods rather than touching the field
  directly.
- *When to use.* When you want subclasses to override how a field is
  accessed, or need an access point to hook computation onto. (Fowler's
  second edition merges this with Encapsulate Variable.)
- *Source.* https://refactoring.guru/self-encapsulate-field

**Replace Data Value with Object**
- *What it does.* Turns a simple data field into an object that can carry
  its own behavior.
- *When to use.* When a primitive field starts needing associated behavior
  or data — a primary treatment for Primitive Obsession.
- *Source.* https://refactoring.guru/replace-data-value-with-object

**Change Value to Reference**
- *What it does.* Replaces many identical value instances with references
  to a single shared object.
- *When to use.* When duplicate value objects should really be one
  logical entity (e.g. many `Customer` copies that should be the same
  customer), especially when updates must be shared.
- *Source.* https://refactoring.guru/change-value-to-reference

**Change Reference to Value**
- *What it does.* Turns a shared reference object into a value object that
  is compared by content and freely copied.
- *When to use.* When a reference object is small, immutable, and awkward
  to manage the life cycle of. The inverse of Change Value to Reference.
- *Source.* https://refactoring.guru/change-reference-to-value

**Duplicate Observed Data**
- *What it does.* Copies data that lives in a GUI class into a domain
  object and keeps the two synchronized (typically via observer).
- *When to use.* When domain data is trapped in presentation classes —
  helps split a Large Class along the UI/domain seam.
- *Source.* https://refactoring.guru/duplicate-observed-data

**Replace Array with Object**
- *What it does.* Replaces an array whose elements mean different things
  with an object that has a named field per element.
- *When to use.* When an array is being used as a record — `data[0]` is
  the name, `data[1]` is the count. A treatment for Primitive Obsession.
- *Source.* https://refactoring.guru/replace-array-with-object

**Change Unidirectional Association to Bidirectional**
- *What it does.* Adds a back-reference so two classes that each need the
  other can navigate both ways.
- *When to use.* When a class needs access to another that currently only
  points one way toward it.
- *Source.*
  https://refactoring.guru/change-unidirectional-association-to-bidirectional

**Change Bidirectional Association to Unidirectional**
- *What it does.* Removes an association direction that is no longer used.
- *When to use.* When one side of a two-way link never uses the other —
  cutting it reduces coupling and helps treat Inappropriate Intimacy. The
  inverse of the above.
- *Source.*
  https://refactoring.guru/change-bidirectional-association-to-unidirectional

**Encapsulate Field**
- *What it does.* Makes a public field private and provides accessor
  methods.
- *When to use.* Whenever data is public — the basic move that protects a
  Data Class and restores encapsulation.
- *Source.* https://refactoring.guru/encapsulate-field

**Encapsulate Collection**
- *What it does.* Returns a read-only view of a collection field and
  provides dedicated add/remove methods instead of a raw setter.
- *When to use.* When a class exposes a collection through a plain getter
  and setter, letting clients mutate it behind the owner's back. A
  treatment for Data Class.
- *Source.* https://refactoring.guru/encapsulate-collection

**Replace Magic Number with Symbolic Constant**
- *What it does.* Replaces a literal number that carries meaning with a
  named constant.
- *When to use.* Whenever an unexplained literal appears in code —
  especially one repeated in several places. (Fowler: Replace Magic
  Literal.)
- *Source.* https://refactoring.guru/replace-magic-number-with-symbolic-constant

**Replace Type Code with Class**
- *What it does.* Replaces a numeric or string type code that does not
  affect behavior with a small class of allowed values.
- *When to use.* When a type code needs type safety and validation but the
  code itself does not drive different behavior. A treatment for Primitive
  Obsession.
- *Source.* https://refactoring.guru/replace-type-code-with-class

**Replace Type Code with Subclasses**
- *What it does.* Creates a subclass for each value of a type code and
  moves the value-specific behavior into it, using polymorphism.
- *When to use.* When a type code *does* drive behavior (switches on it)
  and the value is fixed at construction — treats Switch Statements and
  Primitive Obsession.
- *Source.* https://refactoring.guru/replace-type-code-with-subclasses

**Replace Type Code with State/Strategy**
- *What it does.* Replaces the type code with a state/strategy object held
  in a field, delegating behavior to it.
- *When to use.* Like the subclass version, but when the type can change
  during the object's life or subclassing is otherwise unavailable.
- *Source.* https://refactoring.guru/replace-type-code-with-state-strategy

**Replace Subclass with Fields**
- *What it does.* Collapses subclasses that differ only in constant return
  values into fields on the parent, then deletes them.
- *When to use.* When subclasses carry no real behavior, only different
  hardcoded values — a form of Lazy Class. (Fowler: Remove Subclass.)
- *Source.* https://refactoring.guru/replace-subclass-with-fields

---

### Simplifying Conditional Expressions

Conditional logic tends to grow more tangled over time. These refactorings
break it apart, consolidate it, and — where possible — replace it with
polymorphism or objects.

**Decompose Conditional**
- *What it does.* Extracts the condition, the then-branch, and the
  else-branch of a complex conditional into separately named methods.
- *When to use.* When a big `if/else` or `switch` is hard to follow. Names
  replace the need to decode the logic. Helps treat Long Method.
- *Source.* https://refactoring.guru/decompose-conditional

**Consolidate Conditional Expression**
- *What it does.* Merges several conditionals that all lead to the same
  result into one combined expression, usually behind an extracted method.
- *When to use.* When multiple separate checks return or do the same
  thing. A treatment for Duplicate Code inside conditionals.
- *Source.* https://refactoring.guru/consolidate-conditional-expression

**Consolidate Duplicate Conditional Fragments**
- *What it does.* Moves code that appears identically in every branch of a
  conditional out of the branches.
- *When to use.* When the same statements run regardless of which branch
  is taken. (Fowler folds this into Slide Statements.)
- *Source.*
  https://refactoring.guru/consolidate-duplicate-conditional-fragments

**Replace Nested Conditional with Guard Clauses**
- *What it does.* Turns nested conditionals into a flat series of guard
  clauses that handle special cases up front and return early.
- *When to use.* When deep nesting hides the main path. Guard clauses make
  the normal flow obvious and edge cases explicit.
- *Source.*
  https://refactoring.guru/replace-nested-conditional-with-guard-clauses

**Replace Conditional with Polymorphism**
- *What it does.* Moves each branch of a type-based conditional into an
  overriding method on a corresponding subclass.
- *When to use.* When a conditional selects behavior by an object's type
  or state — the payoff refactoring for Switch Statements, usually after
  Replace Type Code with Subclasses/Strategy.
- *Source.* https://refactoring.guru/replace-conditional-with-polymorphism

**Remove Control Flag**
- *What it does.* Replaces a boolean flag that governs loop or branch
  control with direct `break`, `continue`, or `return`.
- *When to use.* When a variable exists only to signal "stop" or "skip" in
  control flow. (Fowler: Replace Control Flag with Break.)
- *Source.* https://refactoring.guru/remove-control-flag

**Introduce Null Object**
- *What it does.* Replaces repeated null checks with a null object that
  provides default do-nothing behavior.
- *When to use.* When `null` is returned in place of a real object and the
  same `if (x != null)` check is scattered everywhere. Treats Temporary
  Field and null-checking in switches. (Fowler: Introduce Special Case.)
- *Source.* https://refactoring.guru/introduce-null-object

**Introduce Assertion**
- *What it does.* Makes an implicit assumption about state explicit by
  adding an assertion.
- *When to use.* When a section of code only works if some condition
  holds, and that condition is currently undocumented. Can replace a
  clarifying comment.
- *Source.* https://refactoring.guru/introduce-assertion

---

### Simplifying Method Calls

These refactorings make interfaces easier and safer to use — clarifying
names, adjusting parameter lists, and cleaning up how methods signal
results and errors.

**Rename Method**
- *What it does.* Changes a method's name to describe what it actually
  does.
- *When to use.* Whenever a name misleads or under-explains — including as
  the finishing touch after Extract Method, and to align Alternative
  Classes with Different Interfaces.
- *Source.* https://refactoring.guru/rename-method

**Add Parameter**
- *What it does.* Adds a parameter so a method can receive data it needs.
- *When to use.* When a method lacks information to do its job. Prefer
  passing a whole object over a long list of individual values.
- *Source.* https://refactoring.guru/add-parameter

**Remove Parameter**
- *What it does.* Drops a parameter the method body no longer uses.
- *When to use.* When an argument has become dead weight — a treatment for
  Dead Code and Speculative Generality. The inverse of Add Parameter.
- *Source.* https://refactoring.guru/remove-parameter

**Separate Query from Modifier**
- *What it does.* Splits a method that both returns a value and changes
  state into two methods — one pure query, one command.
- *When to use.* When a method has a side effect that callers do not
  expect from something that also returns data. Improves testability and
  reasoning.
- *Source.* https://refactoring.guru/separate-query-from-modifier

**Parameterize Method**
- *What it does.* Merges several near-identical methods into one that takes
  the differing value as a parameter.
- *When to use.* When methods differ only by a constant baked into each.
  Removes duplication.
- *Source.* https://refactoring.guru/parameterize-method

**Introduce Parameter Object**
- *What it does.* Replaces a group of parameters that travel together with
  a single object.
- *When to use.* When the same cluster of arguments recurs across methods —
  a treatment for Long Parameter List and Data Clumps.
- *Source.* https://refactoring.guru/introduce-parameter-object

**Preserve Whole Object**
- *What it does.* Passes the whole object to a method instead of pulling
  several values out of it and passing them individually.
- *When to use.* When a caller extracts multiple fields from one object
  just to hand them over — treats Long Parameter List and Data Clumps.
- *Source.* https://refactoring.guru/preserve-whole-object

**Replace Parameter with Method Call**
- *What it does.* Removes a parameter and lets the method obtain the value
  itself by calling the relevant method.
- *When to use.* When an argument is just the result of a call the method
  could make on its own. Shortens Long Parameter Lists.
- *Source.* https://refactoring.guru/replace-parameter-with-method-call

**Remove Setting Method**
- *What it does.* Removes the setter for a field that should be set only at
  construction.
- *When to use.* When a value must never change after creation but a setter
  invites it to. Enforces immutability; helps treat Data Class.
- *Source.* https://refactoring.guru/remove-setting-method

**Replace Parameter with Explicit Methods**
- *What it does.* Replaces a method that branches on a parameter value with
  a separate method for each value.
- *When to use.* When a parameter is really a mode selector chosen from a
  small fixed set. Treats Switch Statements. (Fowler: Remove Flag
  Argument.)
- *Source.* https://refactoring.guru/replace-parameter-with-explicit-methods

**Hide Method**
- *What it does.* Reduces a method's visibility (private or protected) when
  no outside class needs it.
- *When to use.* When a method is used only within its class or hierarchy —
  tightens the interface and helps treat Data Class.
- *Source.* https://refactoring.guru/hide-method

**Replace Constructor with Factory Method**
- *What it does.* Replaces direct constructor calls with a factory method
  that can do more than assign fields.
- *When to use.* When object creation needs logic — choosing a subtype,
  reusing instances, or clearer naming than the constructor allows.
- *Source.* https://refactoring.guru/replace-constructor-with-factory-method

**Replace Error Code with Exception**
- *What it does.* Throws an exception where a method previously returned a
  special value to signal an error.
- *When to use.* When error signaling relies on magic return values that
  callers must remember to check. Separates the error path from the normal
  result.
- *Source.* https://refactoring.guru/replace-error-code-with-exception

**Replace Exception with Test**
- *What it does.* Replaces a caught exception with an up-front conditional
  check.
- *When to use.* When an exception is being used for a condition you could
  simply test for first. Exceptions are for the exceptional, not for
  ordinary control flow. (Fowler: Replace Exception with Precheck.)
- *Source.* https://refactoring.guru/replace-exception-with-test

---

### Dealing with Generalization

These refactorings move features up and down the inheritance hierarchy,
introduce or remove abstraction layers, and choose between inheritance and
delegation.

**Pull Up Field**
- *What it does.* Moves a field that duplicate subclasses share up into the
  superclass.
- *When to use.* When two or more subclasses declare the same field.
  Removes duplication.
- *Source.* https://refactoring.guru/pull-up-field

**Pull Up Method**
- *What it does.* Moves identical (or made-identical) methods from
  subclasses up into the superclass.
- *When to use.* When subclasses have methods doing the same work — a
  treatment for Duplicate Code across a hierarchy.
- *Source.* https://refactoring.guru/pull-up-method

**Pull Up Constructor Body**
- *What it does.* Moves shared initialization logic from subclass
  constructors into a superclass constructor the subclasses call.
- *When to use.* When subclass constructors repeat the same setup — treats
  Duplicate Code.
- *Source.* https://refactoring.guru/pull-up-constructor-body

**Push Down Field**
- *What it does.* Moves a field that only some subclasses use out of the
  superclass and into those subclasses.
- *When to use.* When a superclass field is relevant to only a few
  subclasses. The inverse of Pull Up Field.
- *Source.* https://refactoring.guru/push-down-field

**Push Down Method**
- *What it does.* Moves behavior used by only one or a few subclasses out
  of the superclass and down into them.
- *When to use.* When superclass behavior no longer applies to all
  subclasses. The inverse of Pull Up Method.
- *Source.* https://refactoring.guru/push-down-method

**Extract Subclass**
- *What it does.* Creates a subclass for features that only some instances
  of a class use.
- *When to use.* When a class has behavior or fields relevant only in
  certain cases — a treatment for Large Class. Compare Extract Class, which
  uses composition instead.
- *Source.* https://refactoring.guru/extract-subclass

**Extract Superclass**
- *What it does.* Creates a shared superclass and pulls the common fields
  and methods of two similar classes into it.
- *When to use.* When two classes share features but have no common parent
  — treats Duplicate Code, Alternative Classes with Different Interfaces,
  Refused Bequest, and Divergent Change.
- *Source.* https://refactoring.guru/extract-superclass

**Extract Interface**
- *What it does.* Extracts the subset of a class's methods that clients
  share into a named interface.
- *When to use.* When several clients use the same slice of a class's API,
  or you need a role to program against. Helps treat Large Class.
- *Source.* https://refactoring.guru/extract-interface

**Collapse Hierarchy**
- *What it does.* Merges a superclass and subclass when they have become
  nearly indistinguishable.
- *When to use.* When a subclass adds so little that the separation is not
  worth it — treats Lazy Class and Speculative Generality.
- *Source.* https://refactoring.guru/collapse-hierarchy

**Form Template Method**
- *What it does.* Lifts the common skeleton of an algorithm into a
  superclass method that calls overridable steps, leaving the varying
  steps to subclasses.
- *When to use.* When subclasses implement the same algorithm with the same
  step order but differing step details — treats Duplicate Code.
- *Source.* https://refactoring.guru/form-template-method

**Replace Inheritance with Delegation**
- *What it does.* Replaces an inheritance relationship with a field holding
  the former superclass, delegating to it as needed.
- *When to use.* When a subclass uses only part of its superclass or the
  "is a" relationship is false — the treatment for Refused Bequest.
  (Fowler: Replace Superclass with Delegate.)
- *Source.* https://refactoring.guru/replace-inheritance-with-delegation

**Replace Delegation with Inheritance**
- *What it does.* Turns a class that delegates most of its methods to
  another into a subclass of that other class, removing the boilerplate.
- *When to use.* When a class delegates nearly everything to one delegate
  and a genuine "is a" relationship holds. The inverse of the above;
  overuse can bring on Refused Bequest.
- *Source.* https://refactoring.guru/replace-delegation-with-inheritance

---

## Appendix — Classic vs. Second-Edition Names

Fowler's *Refactoring, 2nd Edition* (2018) generalized many names from
"method" to "function" and renamed several refactorings. The mapping below
lets you move between the classic vocabulary used above and the names in
Fowler's current online catalog.

- Extract Method → **Extract Function**
- Inline Method → **Inline Function**
- Extract Variable → (still Extract Variable)
- Inline Temp → **Inline Variable**
- Move Method → **Move Function**
- Replace Method with Method Object → **Replace Function with Command**
- Replace Magic Number with Symbolic Constant → **Replace Magic Literal**
- Replace Data Value with Object / Replace Type Code with Class →
  **Replace Primitive with Object**
- Self Encapsulate Field / Encapsulate Field → **Encapsulate Variable**
- Parameterize Method → **Parameterize Function**
- Replace Parameter with Explicit Methods → **Remove Flag Argument**
- Remove Control Flag → **Replace Control Flag with Break**
- Introduce Null Object → **Introduce Special Case**
- Replace Exception with Test → **Replace Exception with Precheck**
- Replace Subclass with Fields → **Remove Subclass**
- Replace Inheritance with Delegation → **Replace Superclass with Delegate**
- Replace Constructor with Factory Method →
  **Replace Constructor with Factory Function**

**Source.** https://refactoring.com/catalog/

---

## Sources

- Code smells index and per-smell pages —
  https://refactoring.guru/refactoring/smells
- Refactoring techniques index and category pages —
  https://refactoring.guru/refactoring/techniques
- Martin Fowler's online refactoring catalog —
  https://refactoring.com/catalog/
- Martin Fowler, *Refactoring: Improving the Design of Existing Code*
  (1st ed. 1999; 2nd ed. 2018), the primary source both sites build on.
