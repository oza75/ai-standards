# patterns.dev — web & app patterns reference

A faithful reference to the patterns documented on
[patterns.dev](https://www.patterns.dev/), grouped into the three
categories the site organizes around: **Design Patterns**,
**Rendering Patterns**, and **Performance Patterns**. Each entry is
written in our own words from the fetched source page and follows the
same shape: *What it is · Problem / why · How it works · When to use /
trade-offs · Source*.

> Scope note. patterns.dev has been reorganized: the classic JS design
> patterns and the performance patterns now live under `/vanilla/…`,
> React patterns under `/react/…`, and a separate Vue track exists. Two
> patterns named in older tables of contents — **Islands
> Architecture** and a standalone **App Shell** — no longer have their
> own pages; the ideas are folded into Progressive Hydration, RSC, and
> the PRPL page. Those omissions are noted inline rather than invented.

---

## Design patterns

### Singleton

**What it is.** A Singleton guarantees that exactly one instance of an
object exists for the lifetime of the application, and every request
for it returns that same object with shared state and methods.

**Problem / why.** Some resources genuinely must be shared
process-wide — a database connection pool, a feature-flag client, a
WebSocket broadcaster, an analytics service. You do not want two of the
thing; two pools would double your connection count.

**How it works.** The traditional class-based form keeps the sole
instance in a private static field and exposes a static `getInstance()`
that lazily creates or returns it; the constructor short-circuits so
repeated calls yield the same object, and private class fields stop
external code from replacing it. The modern form leans on the module
system instead: a module is evaluated exactly once per realm, so any
value declared at module scope is already a singleton by the language
spec — no class machinery required.

**When to use / trade-offs.** Fits shared resources that need
process-wide availability, private encapsulated state, or lazy
initialization from external config. Avoid it for per-request or
per-user state (it leaks across requests in SSR/serverless), for
app-wide UI state (use a real store), and wherever the single-instance
guarantee is only conventional. Cons: hidden dependencies hurt
testability, state persists across tests causing order-dependent
failures, and subclassing/polymorphism is awkward. Better alternatives:
DI containers (tsyringe), React Context, or lightweight stores
(Zustand, Jotai).

**Source.** https://www.patterns.dev/vanilla/singleton-pattern/

### Proxy

**What it is.** A structural pattern that puts an intermediary object
in front of a target, so interactions go *through* the proxy, which can
intercept and modify them by interaction type.

**Problem / why.** You need controlled access to an object — to
validate data, log operations, format responses, or block unauthorized
changes — without editing the target itself.

**How it works.** JavaScript's `Proxy` constructor takes a target and a
handler of trap methods; the two most common are `get` (property
access) and `set` (property mutation). Traps can add validation (reject
a non-numeric `age`, a too-short `name`), warn on missing properties,
or fire side effects. The `Reflect` object mirrors the trap names and
argument shapes, so `Reflect.get(obj, prop)` / `Reflect.set(obj, prop,
value)` perform the default operation cleanly inside a trap.

**When to use / trade-offs.** Good for validation, access control,
logging/debugging, change notifications, and data formatting. The cost
is performance: heavy work inside a trap runs on every property access,
so keep proxies out of hot paths, and overuse adds complexity.

**Source.** https://www.patterns.dev/vanilla/proxy-pattern/

### Provider

**What it is.** A React pattern that shares data across many components
without threading it through props, built on the Context API.

**Problem / why.** When most components need the same data, you end up
"prop drilling" — passing props through intermediate components that do
not use them. That makes refactors error-prone (renaming a prop touches
the whole hierarchy), obscures where a value originates, and grows the
maintenance burden as the app scales.

**How it works.** `React.createContext()` creates a context object; a
`Context.Provider` wraps a subtree and supplies data via its `value`
prop; any wrapped component reads it with the `useContext` hook, so
only components that actually need the data touch it. A common
refinement wraps `useContext` in a custom hook (e.g.
`useThemeContext()`) that centralizes the import and can assert correct
usage.

**When to use / trade-offs.** Ideal for global UI state (theme,
light/dark), app-wide settings, and cutting needless prop passing. The
main cost: every consumer re-renders when the context value changes, so
frequently-updated contexts can cause wasted renders — the page
recommends splitting into several providers per use-case to limit the
blast radius.

**Source.** https://www.patterns.dev/vanilla/provider-pattern/

### Prototype

**What it is.** A pattern that leans on JavaScript's native prototype
mechanism for object delegation and cloning. Unlike classical
languages, JS prototypes are runtime *delegation*: objects defer
property lookups to other objects rather than copying data.

**Problem / why.** Without prototypes, sharing behavior across similar
objects would mean duplicating methods on every instance, wasting
memory; sharing state safely requires deliberate copying to avoid
accidental mutation.

**How it works.** Every object has an internal `[[Prototype]]` slot;
property reads check the object first, then follow `[[Prototype]]` up
the chain. Three approaches: `Object.create()` for explicit delegation
without constructors; ES6 `class` as syntactic sugar over the same
chain; and cloning (via `structuredClone()` or shallow spreads) for
state variants. DOM reuse uses `<template>` + `cloneNode(true)`.

**When to use / trade-offs.** Use classes/`Object.create()` to share
behavior, spread/`structuredClone()` for config variants, `template`
cloning for DOM, `Object.create(null)` or `Map` for safe dictionaries.
Watch the edges: shallow spreads don't deep-copy nested objects;
`structuredClone()` won't handle functions or DOM nodes; untrusted keys
risk prototype pollution.

**Source.** https://www.patterns.dev/vanilla/prototype-pattern/

### Observer

**What it is.** A behavioral pattern for one-to-many communication: a
subject keeps a list of observers and broadcasts to them when something
changes.

**Problem / why.** Many unrelated consumers (say, several UI widgets on
a stock dashboard) must react to one data source without that source
knowing who they are. The pattern decouples publisher from consumers so
neither hard-codes the other.

**How it works.** The subject holds a `Set` of observers and exposes
three operations: subscribe (add an observer, return an unsubscribe
function), unsubscribe (cleanup), and notify (broadcast to all).
Consumers subscribe independently and are told of changes without
knowing about each other. Modern realizations: the browser's
constructable `EventTarget` (the same machinery as `addEventListener`,
with `AbortSignal` cleanup), signal-based reactivity (Preact, Vue,
Solid) where subscription is implicit via dependency tracking, and RxJS
for complex stream composition.

**When to use / trade-offs.** Good for repeated event sequences with
multiple handlers, decoupling domain objects from dependents, and
dynamic subscription. Pitfalls: forgotten subscriptions leak memory
(use `AbortSignal`, returned unsubscribers, or lifecycle ties);
synchronous notification can drop frames if observers are slow (batch
or defer). Not for one-time data (use a Promise) or request/response
round-trips.

**Source.** https://www.patterns.dev/vanilla/observer-pattern/

### Module

**What it is.** How JavaScript organizes code into files with
encapsulated scope. Modern JS uses ES modules — a language-level
feature where each file is its own scope and controls what it exposes.

**Problem / why.** Before ES modules, privacy and modularity relied on
closure tricks, AMD loaders, and CommonJS wrapping — none
language-level, all adding overhead. ESM provides native, standardized
encapsulation.

**How it works.** A module is a file, and the file is its own scope;
anything not `export`ed stays private. Modules evaluate once per realm,
so all importers share identical bindings. Named exports expose
multiple values (`export function get(...)`, `export const ready`);
imports destructure them. Private state (`const cache = new Map()`)
needs no guarding — the language enforces privacy. Static `import` is
hoisted; dynamic `import()` returns a promise and enables
route/interaction splitting. Node picks module type from
`.mjs`/`.cjs`/`"type":"module"`; browsers use `<script type="module">`;
both support import maps for bare specifiers.

**When to use / trade-offs.** Modularize one concept per file when the
module owns a discrete piece of state/behavior with a clean API and
reuse is real, not theoretical. Pros: native encapsulation, tree-shake
friendliness, explicit dependencies. Cons: raw ESM ships many small
files (bundlers consolidate for production); live bindings surprise
CommonJS veterans (importers see current values, not snapshots);
top-level `await` blocks importers; circular deps need restructuring.

**Source.** https://www.patterns.dev/vanilla/module-pattern/

### Mixin

**What it is.** A mixin is a reusable bundle of behavior folded into a
class or object so it gains capabilities without sitting inside an
inheritance chain.

**Problem / why.** JavaScript has only single inheritance, which leaves
a gap for sharing cross-cutting concerns — logging, dirty-tracking,
serialization — across unrelated classes. Mixins distribute that
orthogonal functionality without forcing a hierarchy.

**How it works.** The simplest form is a trait object of shared methods
merged onto a prototype with `Object.assign`. A helper like
`applyTraits()` applies several trait objects in order and can detect
name collisions to prevent silent overwrites. The advanced
"subclass-factory" form makes a mixin a function that takes a superclass
and returns a subclass, enabling `super` calls and layering via
`extends`.

**When to use / trade-offs.** Trait-object mixins suit truly orthogonal
concerns on plain classes; subclass-factory mixins suit behavior that
must call a parent implementation. But today you almost always have a
choice — the page steers toward composition (hold instances as fields),
React hooks, Vue composables, or plain utility modules. Downsides:
methods appear without a class declaration (hard for IDE navigation and
static analysis), deep chains are hard to debug, and colliding names
can silently overwrite. Frameworks have largely abandoned mixins for
more explicit patterns.

**Source.** https://www.patterns.dev/vanilla/mixin-pattern/

### Mediator / Middleware

**What it is.** A pattern that centralizes communication between
components through one orchestrating object, so components talk through
the mediator rather than to each other directly.

**Problem / why.** N components that talk directly create ~N²
connections, each needing to know every other — tight coupling where
changing one has a blast radius of everything. A mediator collapses
this to N connections with one owner of the choreography.

**How it works.** A central mediator (e.g. a `WizardMediator`) receives
`notify(sender, event, payload)` calls and decides transitions in one
place — the conditional flow lives there, not in any step. The
middleware variant is "mediator dressed up as a pipeline": small
functions each get a context and a `next()` callback and may inspect,
transform, or short-circuit — the model behind Redux, Apollo Link, and
Express. For complex coordination (uploads with pause/resume, error
recovery), a finite state machine (e.g. XState) defines legal
transitions and rejects illegal ones by design.

**When to use / trade-offs.** Use with three or more interacting
components and non-trivial rules, or workflows needing conditional
logic/state. Skip for two-component direct calls, fire-and-forget
events, or plain sequential pipelines without branching. Risks: the
mediator can bloat into a God-object, runtime tracing gets harder,
re-entrant notifications, and hidden coupling if components still
reference each other outside it.

**Source.** https://www.patterns.dev/vanilla/mediator-pattern/

### Flyweight

**What it is.** A structural pattern that cuts memory overhead by
sharing common data across many objects that look mostly the same.

**Problem / why.** Apps often duplicate identical data across thousands
of instances — the page's example is 50,000 chat messages from 30
users, each carrying a redundant author profile (name, avatar, color,
role). That duplication burdens the garbage collector and slows
comparisons in virtualized lists.

**How it works.** Split object data into **intrinsic** state (unchanging
values safely shared across consumers — the author profiles) and
**extrinsic** state (per-instance data passed at runtime — message body,
timestamp, position). A factory backed by a `Map` returns a small pool
of shared flyweights (~30 authors) that each message references
alongside its own content, collapsing heap pressure. Real variants:
Three.js `InstancedMesh`, Tailwind class reuse, Immer structural
sharing, V8 hidden classes.

**When to use / trade-offs.** Use for tight render loops (canvas,
WebGL, games), virtualized lists/grids of tens of thousands of cells,
and expensive-to-build objects worth amortizing (compiled regex, `Intl`
formatters, parsed schemas). Costs: extra indirection through the
factory, careful intrinsic/extrinsic separation, pool-eviction
complexity for unbounded keys, and the sharp edge that mutating one
flyweight breaks all consumers — so freeze them (`Object.freeze()`).

**Source.** https://www.patterns.dev/vanilla/flyweight-pattern/

### Factory

**What it is.** A factory is a function whose job is to return an object
— possibly different shapes depending on its input — without the caller
using `new`, managing class hierarchies, or knowing the concrete type.

**Problem / why.** Factories encapsulate setup once and reuse captured
values across calls, handle environment/tenant switching, ease testing,
and return different object shapes from one entry point.

**How it works.** A factory function is an ordinary function that closes
over configuration and returns an object literal; initialization runs
once per construction, callers depend on the returned shape rather than
a class identity, and there is no `this`, `new`, or binding. The
example logger builds its `ranks` map and `threshold` lookup exactly
once at construction. Classes, by contrast, require `new`, carry `this`
semantics, and share methods via the prototype.

**When to use / trade-offs.** Good when config varies per
environment/tenant, when you swap implementations behind a stable
interface, when tests need easy mocking, or when returning discriminated
unions. Avoid when only one construction shape exists, when you need
runtime `instanceof`, for React/Vue components (prefer composition), or
when it just wraps `new X()`. Costs: methods reallocate per instance (no
shared prototype), no `instanceof` type checks, and lookup tables lose
static find-references.

**Source.** https://www.patterns.dev/vanilla/factory-pattern/

### Command

**What it is.** A pattern that turns a request — "delete this
paragraph", "deploy this build" — into a first-class object. Once an
action is an object you can store, queue, log, send over the network,
replay, or, most usefully, undo it.

**Problem / why.** An editor that mutates a document with raw method
calls (`doc.insert(...)`, `doc.delete(...)`) has nowhere to record what
happened, so it cannot reverse it. Wrapping each edit as a command that
knows how to do *and* undo itself turns undo into a stack push.

**How it works.** Command objects implement a minimal interface —
`execute()` and `undo()`. The **receiver** is the object being modified
(a Document); the **invoker** manages history via separate past/future
stacks and needs to know only that commands conform to the interface,
not what they do. Modern appearances: Redux actions (an action is a
serialized command, the reducer is the receiver, the store is the
invoker — time-travel debugging and DevTools fall out of it), GraphQL
mutations, CQRS/event sourcing, state machines, job runners, CI/CD
pipelines.

**When to use / trade-offs.** Earns its complexity when you need
undo/redo, when the request must outlive the call (a queue, a log, a
network hop), or when many request shapes must share one invoker. Plain
callbacks suffice for fire-and-forget. Costs: history stacks consume
memory and grow large, and undo can go stale if external state changes
between execute and reverse.

**Source.** https://www.patterns.dev/vanilla/command-pattern/

### Container / Presentational

**What it is.** A React architecture that splits components into
**presentational** components (render UI) and **container** components
(manage logic and data).

**Problem / why.** Mixing data-fetching with view rendering makes
components tightly coupled and hard to maintain; separating the "what"
(fetch) from the "how" (display) isolates responsibilities.

**How it works.** Presentational components receive data via props and
focus on display; they are usually stateless except for UI-only state,
and they don't modify the data. Container components fetch from APIs,
hold state, and pass results down as props. The page's example fetches
dog images in a container and hands them to a presentational component
to render.

**When to use / trade-offs.** Pros: clear separation, reusable
presentational components, easy testing of pure components, and
non-developers can tweak UI without touching logic. But modern React
strongly favors hooks: a custom hook (e.g. `useDogImages`) encapsulates
the logic and drops the wrapper layer while keeping the separation, so
the classic split is often overkill for smaller apps.

**Source.** https://www.patterns.dev/react/presentational-container-pattern/

### Higher-Order Component (HOC)

**What it is.** A function that takes a React component and returns a
new component with added behavior — signature `(Component) =>
EnhancedComponent` — wrapping the original without editing it.

**Problem / why.** Logic needed across many components (the page's
example: fire an analytics event on mount, but only for
consent-granted users) would otherwise be duplicated everywhere; a HOC
centralizes it.

**How it works.** A HOC is essentially the decorator pattern: it creates
a wrapper around the original, injects behavior (side effects,
conditional rendering, extra props), and spreads the remaining props
through untouched. Uses include firing events on mount, injecting
feature flags, or choosing a variant based on external state.

**When to use / trade-offs.** Best for uncustomized reusable concerns
(auth, analytics, error boundaries) applied consistently across many
call sites, library code that wraps arbitrary components, and legacy
class-component logic sharing. Costs vs hooks: extra tree nodes ("wrapper
hell"), DevTools noise, static-method/ref forwarding work, and React
Compiler friction. Hooks are preferred for new code — zero tree nodes,
logic visible in the component body, no generic gymnastics, per-call-site
customization. The React docs note hooks usually suffice and reduce
tree nesting.

**Source.** https://www.patterns.dev/react/hoc-pattern/

### Render Props

**What it is.** A React technique where a component takes a function as
a prop and calls it with data to decide what renders — separating the
component's logic from its presentation. A render prop is a
function-valued prop that returns JSX; the owner runs the logic and
calls the prop to display it.

**Problem / why.** You want to share complex logic (geolocation, form
validation) across pages while letting each consumer render different
UI — ship behavior once, let each caller decide appearance.

**How it works.** Two variants: an explicit render prop (`<Geolocation
render={(state) => <MapMarker />} />`) and the more idiomatic
children-as-function (`<Geolocation>{(state) => <MapMarker
/>}</Geolocation>`). A component can accept several render props for
different slots (header, items, empty state), forming a typed slots API.

**When to use / trade-offs.** Still valuable for headless component
libraries (drag-and-drop, animation, accessibility) that provide
behavior without dictating markup, and for components that must wrap
your subtree to inject context or portal boundaries. Strengths: explicit
data flow with no implicit prop merging, maximum flexibility, clean with
TypeScript generics. Weaknesses: nesting several render props creates
callback pyramids, inline function props can cost performance in tight
loops, and there's conceptual overhead. For pure data sharing a custom
hook is almost always cleaner — Apollo's `useQuery` replaced `<Query>`,
React Router uses `<Outlet />` and hooks. Hooks are the 2025 default;
render props remain right only when the wrapper must own part of the
tree.

**Source.** https://www.patterns.dev/react/render-props-pattern/

### Hooks

**What it is.** Functions that let functional components use state and
other React features — a shift away from class lifecycle methods toward
a compositional, function-based structure.

**Problem / why.** Before hooks (pre-16.8), sharing stateful logic was
hard — HOCs, render props, mixins, and container/presentational splits
all existed primarily to answer one question: how do I share stateful
logic between components without rewriting it? Hooks answer it directly.

**How it works.** Two rules: call hooks only at the top level (never in
loops, conditions, or nested functions, because React identifies them
by call order) and only from React functions (components or other
`use`-prefixed hooks). Core hooks: `useState`/`useReducer` for state
(reducer centralizes complex transitions); `useEffect` for side effects
— but if no external system is involved you shouldn't need an Effect
(don't compute derived state or handle events inside one). Any
`use`-prefixed function that calls hooks becomes a reusable custom hook
(`useLocalStorage`, `useMediaQuery`). React 19 adds `use()` (unwrap
promises / read context conditionally), `useActionState()`,
`useFormStatus()`, and `useOptimistic()`.

**When to use / trade-offs.** Suit nearly all modern React: extracting
reusable stateful logic, complex state via `useReducer`, syncing with
external systems, and form-heavy apps with React 19's async hooks.
Gotchas: stale closures from bad dependency arrays, Effect overuse (the
most common mistake), ordering discipline (linter-enforced), and testing
via wrappers like `renderHook`. The React Compiler (19) auto-memoizes,
cutting manual `useMemo`/`useCallback`/`React.memo`.

**Source.** https://www.patterns.dev/react/hooks-pattern/

### Compound components

**What it is.** A React pattern where several related components work
together as a unit, sharing internal state — sub-components (Toggle,
List, Item) that aren't meaningful alone and are meant to be composed
inside a parent.

**Problem / why.** Interdependent UI (dropdowns, menus, selects) faces
two challenges: sharing state across related components, and making
consumers import many pieces. The pattern encapsulates state in the
parent and bundles sub-components as its properties.

**How it works.** Two implementations. The **Context** approach: the
parent creates a context, holds state (`open`, `toggle`), wraps children
in a provider, and sub-components read via `useContext` — no manual
state juggling. The **`React.Children.map`** approach: the parent clones
its direct children with `React.cloneElement`, injecting state as props;
it avoids Context overhead but constrains nesting.

**When to use / trade-offs.** Great for component libraries with related
elements, shared state across children, and a single import point.
Advantages: automatic internal state, one import, clean semantic
nesting. Disadvantages: with `React.Children.map`, only direct children
receive props (wrapping a child in a `div` breaks it), and shallow prop
merging via `cloneElement` risks name collisions overwriting existing
props.

**Source.** https://www.patterns.dev/react/compound-pattern/

---

## Rendering patterns

### Client-Side Rendering (CSR)

**What it is.** An architecture where the server sends a near-empty HTML
shell plus a JS bundle; the browser downloads, parses, and executes it
to build the DOM, fetch data, and render the whole UI.

**Problem / why.** Rendering depends entirely on client execution speed
— the first paint depends entirely on how fast the client can download
and execute the bundle — so users see a blank screen until the JS runs,
delaying First Contentful Paint and Largest Contentful Paint.

**How it works.** The server returns an almost-empty document with a
small bootstrap script; the browser fetches the app, parses it, and
builds UI dynamically. This powers the SPA model — instant route
transitions, optimistic updates, and rich interaction without full page
reloads.

**When to use / trade-offs.** Fits authenticated apps where SEO doesn't
matter, long sessions that amortize bundle cost, highly interactive
tools (design tools, spreadsheets, IDEs), and offline-capable apps via
service workers. Trade-offs: late paint on slow networks/devices (every
~100 KB of JS adds delay), crawlers may index slowly, blank
screens/spinners during load, wide device variance, and the
`useEffect`-fetch-`setState` request waterfall.

**Source.** https://www.patterns.dev/react/client-side-rendering/

### Server-Side Rendering (SSR)

**What it is.** React components rendered to HTML on the server and sent
in the initial response; the page shows content before JS loads, then
"hydrates" on the client to attach event listeners.

**Problem / why.** Plain CSR delays visible content until JS downloads
and runs. SSR delivers meaningful markup immediately — the browser
paints something meaningful before any application JavaScript has
parsed.

**How it works.** Server phase: the server reads request data (cookies,
headers, session) and renders to HTML with `renderToPipeableStream`
(Node) or `renderToReadableStream` (edge), streaming the shell first for
faster paint. Client phase: React runs again and hydrates via
`hydrateRoot`, matching DOM nodes to components to restore
interactivity.

**When to use / trade-offs.** Best for pages whose contents depend on
the request — the signed-in user, a cookie, a geolocation header — that
change often enough to justify per-request rendering (personalized
product pages, authenticated dashboards, search results). Benefits:
better FCP, crawler-visible markup, native personalization. Costs:
slower TTFB than static, higher per-request server load, and real
hydration cost — hydration roughly equals an initial client render, so
the page can look ready while interactions are unresponsive until
hydration finishes. Alternatives: static rendering for unchanging
content, CSR for very interactive apps, ISR for staleness-tolerant
content.

**Source.** https://www.patterns.dev/react/server-side-rendering/

### Static Site Generation (SSG / static rendering)

**What it is.** A strategy that produces HTML for every route at build
time; each URL maps to a file on disk that a CDN serves from cache in
tens of milliseconds.

**Problem / why.** It delivers content extremely fast with minimal
server cost by removing per-request processing — TTFB is predictable and
you pay for CDN bandwidth, not compute.

**How it works.** At build, Next.js renders server components without
dynamic data sources to static HTML; e.g. a pricing page runs once at
build and its HTML is cached on a CDN, with data fetched from a DB/CMS
and baked in. Variants: **static with client-side fetch** (prerender
most of the page, let client components fill truly dynamic bits after
hydration) and **Partial Prerendering (PPR)** (a static shell streams
instantly while Suspense-wrapped dynamic sections stream separately in
the same response).

**When to use / trade-offs.** Excels for content with predictable update
cycles — marketing pages, docs, blog posts, landing pages — where all
visitors need identical HTML or differences can defer to the client.
Advantages: excellent TTFB, zero per-request cost, resilience if origin
systems fail. Limits: can't do per-request content (search,
authenticated dashboards), build time scales with page count, updates
need rebuilds, and it can't personalize HTML by geography, cookies, or
A/B tests.

**Source.** https://www.patterns.dev/react/static-rendering/

### Incremental Static Regeneration (ISR)

**What it is.** A pattern that mixes static HTML generation with dynamic
cache refreshing — pages are pre-rendered and CDN-served, but cache
entries update after deployment on a schedule or by event.

**Problem / why.** Pure static generation has a hard edge: every change
to a page requires a full rebuild and redeploy. For sites with thousands
of pages that means multi-hour pipelines that block even minor fixes.

**How it works.** Two capabilities: on-demand generation (a new page
renders on first request, then caches for later visitors) and cache
revalidation (existing pages refresh by time interval or explicit
invalidation), following stale-while-revalidate — cached HTML returns
immediately while regeneration happens in the background for future
visitors. Methods: time-based (`revalidate = 300`), path-based
(`revalidatePath()`), and tag-based (`revalidateTag()`).

**When to use / trade-offs.** Ideal for marketing pages, blog posts,
e-commerce categories, and product pages where most traffic deserves
SSG's economics but the content needs to keep moving. Not for live
scores, personalized dashboards, or search. Costs: invalidation needs
discipline (forgetting it serves stale content), failed regenerations
can persist in cache, there's little built-in observability for cache
hit/miss and regeneration, and it doesn't fit authenticated per-user
content.

**Source.** https://www.patterns.dev/react/incremental-static-rendering/

### Progressive Hydration

**What it is.** A family of techniques that break hydration — attaching
interactivity to server-rendered HTML — into smaller,
independently-timed pieces instead of one synchronous pass.

**Problem / why.** SSR pages paint fast but stay non-interactive until
React hydrates the whole tree. On mid-range devices that means parsing
JS (300–500 ms) and hydrating thousands of nodes (150–300 ms) while the
main thread blocks — a complete-looking page sits on screen for half a
second or more, dropping clicks and looking broken. This directly hurts
Interaction to Next Paint (INP), the Core Web Vital that replaced First
Input Delay.

**How it works.** Hydration is delayed or conditionalized by priority:
**selective hydration** (React 18 Suspense — boundaries hydrate
independently and a user click reprioritizes an unhydrated region);
**visibility-based** (IntersectionObserver hydrates on scroll into
view); **interaction-based** (defer loading/hydration until hover or
click); and **React Server Components**, which remove hydration entirely
for non-interactive content.

**When to use / trade-offs.** Apply a hierarchy: eliminate hydration for
non-interactive components, hydrate above-the-fold immediately, defer
below-the-fold, and delay modals/dropdowns until triggered. The cost is
added architectural complexity and possible latency on first
interaction; the payoff is much better INP and less main-thread blocking
on constrained devices.

**Note.** The site does not have a separate **Islands Architecture**
page; the island idea is covered here (independently hydrated regions)
and under RSC, so it is not treated as its own entry.

**Source.** https://www.patterns.dev/react/progressive-hydration/

### Streaming SSR

**What it is.** A React 18+ technique that sends HTML to the browser
progressively as it becomes available, instead of waiting for the whole
page to render before responding.

**Problem / why.** Traditional SSR buffers the complete render before
sending anything — if the slowest fetch on the page takes 800 ms, the
user waits at least 800 ms for any content to paint. Fast components get
held hostage by slow dependencies.

**How it works.** Two APIs: `renderToPipeableStream` (Node, with
`onShellReady`/`onAllReady` callbacks) and `renderToReadableStream`
(edge, promise-based Web ReadableStream). Flow: the shell (layout, nav,
static elements) renders and flushes first; slow sections wrapped in
`<Suspense>` stream in as chunks that replace their fallbacks; the
browser parses bytes as they arrive; and selective hydration lets
regions hydrate independently and prioritize user interactions.

**When to use / trade-offs.** Best for dashboards with several slow
fetches and pages where overlapping work yields speedups. Skip for fully
static content, single fast-fetch pages (minimal gains), or marketing
sites; always use `onAllReady` for crawlers and pair with PPR for
maximum benefit. Caveats: response headers lock after the first chunk
(no late 404s/redirects), buffering middleware defeats streaming,
Suspense-compatible data fetching is required (`use()`, framework
primitives, adapted libraries), and TTFB drops so track LCP for true
comparison.

**Source.** https://www.patterns.dev/react/streaming-ssr/

### React Server Components (RSC)

**What it is.** An architecture where components run only on the server
and ship no JavaScript to the browser, producing output the client tree
can render and interleave with normal client components.

**Problem / why.** Traditional React ships all component code to the
browser, inflating bundles. RSC partitions components so server-only
ones never become client JS while interactive features still work. It
complements SSR rather than replacing it — SSR delivers initial HTML;
RSC keeps parts of the tree out of client JS entirely.

**How it works.** Directives: `'use client'` marks client components
(hooks, event handlers, browser APIs); `'use server'` marks server
actions (callable from the client, executed server-side); no directive
means a Server Component by default. Server components can query the
database directly (no API layer), use server-only secrets, import heavy
dependencies at zero client cost, and use top-level `await` for data.
Composition rules: a server component can render a client component
(passing serializable props), while a client component can only render a
server component passed as `children`/props, not via direct import; props
crossing the boundary must be serializable (no functions or class
instances).

**When to use / trade-offs.** Apply to page shells, navigation,
database-driven lists, and heavy rendering libraries; use client
components for forms, interactive widgets, and anything needing hooks or
event handlers, kept minimal at the leaves. Production migrations report
a 20–40% reduction in JS shipped, larger on content-heavy pages. Costs:
server compute minutes and RSC payload overhead during navigation,
though that typically offsets the JS savings.

**Source.** https://www.patterns.dev/react/react-server-components/

---

## Performance patterns

> On the site, "code splitting" is not one page but the through-line of
> Static Import, Dynamic Import, Bundle Splitting, and Route-Based
> Splitting below — each entry names its slice of the idea.

### Static import

**What it is.** Loading modules with the ES2015 `import` syntax at the
top of a file; all statically-imported modules get added to the initial
bundle.

**Problem / why.** When everything is statically imported, it all bundles
into one large initial file that must download, parse, and execute
before the app is interactive — the example chat app ships a single 1.5
MB file that includes an emoji picker even for users who never open it.

**How it works.** The engine resolves import statements as it encounters
them, before render, and the bundler (webpack) combines the modules into
the main bundle so everything is available at startup. This prevents
code splitting; dynamic `import()` is the alternative for on-demand
loading.

**When to use / trade-offs.** Right for core dependencies needed for
immediate render and essential functionality. Drawback: larger bundle
hurts load performance. Benefit: simplicity and guaranteed availability
without extra complexity.

**Source.** https://www.patterns.dev/vanilla/static-import/

### Dynamic import

**What it is.** Splitting code into separate bundles loaded on demand via
JavaScript's `import()` function, rather than loading everything upfront
— the site's canonical **code splitting** technique.

**Problem / why.** Large initial bundles delay interactivity. In the
example, an `EmojiPicker` may never render if the user doesn't click the
emoji button, yet its code inflates the main bundle — wasteful bytes
that slow load.

**How it works.** Two approaches. **React Suspense + `React.lazy`**:
`lazy(() => import("./Component"))` inside a `Suspense` boundary that
renders a fallback while the module loads; triggering the component
(clicking the emoji icon) runs the import. **Loadable Components**: a
library with SSR support and similar syntax (`loadable(() =>
import("./Component"), { fallback })`) for contexts where Suspense isn't
available.

**When to use / trade-offs.** Target components that aren't immediately
visible, are conditionally rendered on user action, or are heavy but
rarely accessed. Benefits: faster initial load, better interactivity,
smaller main bundle. Costs: users wait when first accessing a lazy
component (network latency), plus added structural complexity and a
fallback that adds perceived delay.

**Source.** https://www.patterns.dev/vanilla/dynamic-import/

### Import on visibility

**What it is.** Deferring a component's import until it enters the
viewport, instead of loading everything upfront.

**Problem / why.** Importing all components at once — including ones not
immediately needed — hurts initial load time.

**How it works.** Uses the `IntersectionObserver` API to detect when a
component becomes visible; libraries like `react-loadable-visibility`
wrap a component to trigger its dynamic import on scroll-into-view, with
a fallback UI shown while loading.

**When to use / trade-offs.** Suits below-the-fold elements — lazy
images, or features reached by interaction (emoji pickers, modals).
Benefit: reduced initial load and bandwidth. Drawback: a delay when the
deferred component is first needed, so the loading fallback must clearly
signal progress rather than a freeze.

**Source.** https://www.patterns.dev/vanilla/import-on-visibility/

### Import on interaction

**What it is.** Deferring non-critical code and resources until the user
explicitly engages the relevant UI — loading on click, hover, or similar
rather than upfront.

**Problem / why.** Eagerly loaded, costly resources block the main
thread, pushing out First Input Delay, Total Blocking Time, and Time to
Interactive — especially wasteful for features many users never touch
(video players, chat widgets, auth libraries).

**How it works.** A dynamic `import()` fires from an event listener when
the user interacts (click, scroll-into-view, or `requestIdleCallback`
idle time). For third-party widgets, a **facade** — a lightweight
placeholder (image/screenshot/minimal HTML/CSS) that mimics the real
component — loads the full resource on click. In React, `React.lazy()` +
`Suspense` code-split the component and load it when a flag flips (e.g.
`emojiPickerOpen`); Vue uses `() => import("./Component")` under
conditional rendering. Reported wins: Google Docs' Share feature (~500 KB
saved), Calibre's Intercom chat (~30% faster).

**When to use / trade-offs.** Use for third-party widgets (chat, video,
auth SDKs), heavy optional libraries, infrequently-accessed UI, and
progressive loading of large apps. Costs: post-click latency on slow
networks (mitigate with splitting and post-critical prefetch), facades
lose early functionality like video autoplay, extra complexity tracking
pre-bootstrap clicks (e.g. Google's JSAction), and coordinating
late-loaded components with their data.

**Source.** https://www.patterns.dev/vanilla/import-on-interaction/

### Route-based splitting

**What it is.** Dividing the bundle into chunks per application route,
loading each chunk only when the user navigates to that route.

**Problem / why.** A monolithic bundle raises initial load time and
ships code for routes users may never visit; splitting per route defers
that non-critical code.

**How it works.** React's `lazy()` + `Suspense` combined with a router
like `react-router`. Lazily loading components per route requests only
the bundle needed for the current route; webpack chunk-name comments
(e.g. `webpackChunkName: "overview"`) organize the async-loaded bundles.

**When to use / trade-offs.** Suits multi-page apps with distinct
sections — users already expect a brief wait on navigation, an ideal
moment to fetch code. Benefit: smaller initial bundle and faster
startup. Trade-off: short loading states during navigation instead of
instant transitions; apps with many routes benefit most, small projects
may not justify the complexity.

**Source.** https://www.patterns.dev/vanilla/route-based/

### Bundle splitting

**What it is.** Dividing one large JavaScript bundle into several smaller
bundles using tools like webpack or Rollup.

**Problem / why.** Large bundles cause long download times (blank screen
while waiting), force the browser to parse/compile code users may never
touch (blocking the main thread), delay FCP/LCP/TTI, and punish slow
connections and low-end devices — a larger bundle means more loading,
processing, and execution time.

**How it works.** Instead of one massive bundle, split into smaller
chunks — e.g. separate core functionality (`main.bundle.js`) from
optional features (`emoji-picker.bundle.js`) so users initially download
only what's needed to render.

**When to use / trade-offs.** Valuable when significant code runs only
on specific interactions or routes. Trade-off: more build-config
complexity and potential HTTP overhead from multiple requests, balanced
against faster initial interactivity and better performance on
constrained bandwidth/devices.

**Source.** https://www.patterns.dev/vanilla/bundle-splitting/

### Tree shaking

**What it is.** Removing unused code from JavaScript bundles before
deployment — the name comes from treating code as a syntax tree and
shaking dead branches out.

**Problem / why.** Apps accumulate unused dependencies and exports that
never execute; this dead code inflates bundle size, raising download and
parse overhead.

**How it works.** It relies on ES2015 `import`/`export` syntax. Bundlers
(webpack, Rollup) model the code as a dependency graph and do a graph
traversal from the entry point, marking traversed paths for inclusion;
exports never imported or referenced are eliminated. The catch is side
effects: if a module executes on import but its exports stay
unreferenced, it can't be safely removed (polyfills, global
stylesheets), and the presence of any export can block removal.

**When to use / trade-offs.** Applies universally to modern projects
with a module bundler — enable it and mark side-effect-free modules
appropriately. Trade-off: requires careful side-effect management and
proper ES module syntax; CommonJS modules can't be tree-shaken.

**Source.** https://www.patterns.dev/vanilla/tree-shaking/

### Preload

**What it is.** `<link rel="preload">` — a hint that requests a critical
resource earlier than it would normally be discovered, letting you
manually prioritize key assets.

**Problem / why.** Resources essential for early render or interactivity
may be discovered late in parsing; explicitly flagging them improves
Time to Interactive and First Input Delay.

**How it works.** In HTML: `<link rel="preload" href="emoji-picker.js"
as="script">`. In webpack, a magic comment tags a dynamic import
(`import(/* webpackPreload: true */ "./EmojiPicker")`) to emit the
directive automatically. Unlike prefetch, preloaded resources download
regardless of browser conditions or bandwidth.

**When to use / trade-offs.** For JS needed for immediate interactivity,
fonts and images visible on first render, and resources needed within
~1 second of load. Caution: misuse backfires — prioritizing secondary
resources can delay critical CSS or fonts needed for FCP/LCP, so use
preload sparingly and always measure its impact in production; it also
depends on proper server-side request prioritization.

**Source.** https://www.patterns.dev/vanilla/preload/

### Prefetch

**What it is.** `<link rel="prefetch">` — loads resources in advance of
when they're actually needed, for things a user will likely request
soon.

**Problem / why.** When a user triggers a feature (clicking to open an
emoji picker), there's a noticeable delay while the browser fetches the
module; prefetching non-critical resources users will likely need
removes that lag.

**How it works.** Three methods: HTML (`<link rel="prefetch"
href="/js/emoji-picker.js" />`), HTTP header (`Link:
</js/chat-widget.js>; rel=prefetch`), and webpack magic comment (`/*
webpackPrefetch: true */`). When idle with spare bandwidth, the browser
proactively fetches and caches the resource so it's ready when needed.
Difference from preload: prefetch targets resources for subsequent
routes/pages likely to be used at some point, whereas preload is for
immediate needs and downloads unconditionally.

**When to use / trade-offs.** Prefetch resources likely to be used but
not essential initially. Avoid overuse — prefetching resources users
never reach wastes bandwidth and can raise costs; prefetch only what's
genuinely likely.

**Source.** https://www.patterns.dev/vanilla/prefetch/

### Optimize third-party loading

**What it is.** Techniques for efficiently loading external resources —
scripts, fonts, embeds — from domains outside your own (analytics, ads,
social widgets, maps, bot detection).

**Problem / why.** Third-party scripts bottleneck performance: extra
network overhead (DNS, TCP, TLS to external domains), JS-heavy payloads
that block the main thread, behavior you can't control or optimize, and
Core Web Vitals damage. More than 94% of pages use third parties, so
optimization is essential, not optional.

**How it works.** **Async/defer**: both stop scripts blocking HTML
parsing — `defer` runs after DOM construction (preferred for most),
`async` runs on download; good for non-critical scripts like analytics.
**Resource hints**: `dns-prefetch` (early DNS) and `preconnect` (full
DNS+TCP+TLS) cut latency. **Lazy loading**: below-the-fold embeds load
on demand via `loading` on iframes or IntersectionObserver, or via
click-to-load facades. **Self-hosting & caching**: copy scripts to your
origin for control over caching (with sync/update cost). **Web
workers**: Partytown runs heavy third-party scripts off the main thread.
**Loading strategies**: Next.js `Script` offers `beforeInteractive`,
`afterInteractive`, and `lazyOnload`.

**When to use / trade-offs.** Remove/replace scripts whose cost exceeds
value; defer or `lazyOnload` analytics, chat, and tag managers; load bot
detection/reCAPTCHA only on form pages (lazy on focus); defer Google Tag
Manager and exclude it from pages like checkout; prefer server-side A/B
evaluation; lazy-load or facade embeds. Caveats: async/defer priority
lowering can delay loading; self-hosting needs manual updates and loses
CDN edge caching; lazy embeds cause layout shift without set dimensions
and YouTube facades need a double-tap on iOS/macOS Safari; Partytown
requires self-hosting and has API compatibility limits; and teams must
continuously audit which third parties earn their cost.

**Source.** https://www.patterns.dev/vanilla/third-party/

### List virtualization (windowing)

**What it is.** Rendering only the visible rows of a large dynamic list
instead of the whole dataset; the rendered subset shifts as the user
scrolls.

**Problem / why.** Rendering thousands of DOM elements at once degrades
initial render and scroll performance, especially on mid- and low-end
devices with limited resources.

**How it works.** A viewport (a small relatively-positioned container)
holds a scrollable area of absolutely-positioned children; as the user
scrolls, the window shifts through the list, rendering currently-visible
items and unloading the rest, keeping list rendering fast on constrained
devices. Libraries: **react-virtualized** (comprehensive) and
**react-window** by the same author (lighter — ~5 KB gzipped vs 34 KB),
with `FixedSizeList`/`VariableSizeList` for 1-D data and
`FixedSizeGrid`/`VariableSizeGrid` for grids.

**When to use / trade-offs.** Adopt for datasets of hundreds or
thousands of items, performance on constrained devices, and
infinite-scroll or pagination. Trade-offs: added library complexity,
react-window lacks some react-virtualized features (WindowScroller,
AutoSizer, CellMeasurer), and you must understand windowing; CSS
`content-visibility: auto` is a modern alternative but virtualization
libraries remain stronger for dynamic content.

**Source.** https://www.patterns.dev/vanilla/virtual-lists/

### PRPL pattern

**What it is.** PRPL = **Push, Render, Pre-cache, Lazy-load** — a
performance strategy Google introduced in 2016 to optimize web apps for
slow mobile networks and weak devices.

**Problem / why.** Traditional loads involve sequential round-trips
(request HTML → discover CSS → fetch → discover JS → fetch …); on
high-latency links each step adds visible delay. PRPL aims to compress
round-trips and aggressively cache results for faster repeat visits.

**How it works — each pillar in modern form.** **Push** (now Preload &
Early Hints): HTTP/2 server push is defunct, so use `<link rel="preload">`
/ `rel="modulepreload">` and HTTP `103 Early Hints` to fetch
high-priority resources before the full response finishes. **Render**
(now optimizing LCP ≤ 2.5s): server-render above-the-fold content,
stream responses, inline critical CSS, preload self-hosted fonts, set
`fetchpriority="high"` on the LCP image. **Pre-cache**: Workbox runtime
caching (StaleWhileRevalidate, CacheFirst), framework link prefetching
(Next.js, Remix, SvelteKit), and edge CDN caching replacing app-shell
models. **Lazy-load**: dynamic `import()`, native `loading="lazy"`,
`content-visibility: auto`, and route-level splitting built into
meta-frameworks.

**When to use / trade-offs.** Useful as a conceptual checklist —
especially for SPAs needing optimization, offline apps, and highly
interactive apps like collaborative editors — but the recommended modern
path is simpler: build on a meta-framework that does streaming SSR, put
it behind an edge CDN, enable Early Hints, and follow Core Web Vitals.
Outdated bits: server push (deprecated in Chrome 106, ~1.25% adoption,
often duplicated cached resources) and app-shell models (replaced by
streaming SSR with Suspense). Current limits: the LCP element must never
be lazy-loaded or route-split, and service workers add complexity best
justified by offline/repeat visits. The core philosophy holds even as
implementations evolved.

**Source.** https://www.patterns.dev/vanilla/prpl/

---

## Patterns requested but not documented on the site

- **Islands Architecture** — no standalone page. The concept
  (independently hydrated interactive islands in mostly-static HTML) is
  covered within *Progressive Hydration* and *React Server Components*,
  so it is folded into those entries rather than invented as its own.

## Related patterns the site also documents (out of requested scope)

Not required here but present on patterns.dev, listed for completeness:
*Optimize Loading Sequence* (`/vanilla/loading-sequence`), *JavaScript
Compression* (`/vanilla/compression`), *Animating View Transitions*
(`/vanilla/view-transitions`), and a full **Vue** track (Components,
Async Components, Composables, Container/Presentational, Data Provider,
Dynamic Components, Provide/Inject, Render Functions, Renderless
Components, `<script setup>`, State Management).
