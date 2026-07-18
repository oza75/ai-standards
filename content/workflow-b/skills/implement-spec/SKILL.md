---
name: implement-spec
description: Phase 3 of workflow B — the filler. Use after co-design, to build the code from an agreed spec (spec.md + diagram.mmd + optional contract.md). Fills the bodies of the agreed classes/functions and wires them together, one todo item at a time, test-first. Reuses test-driven-development and verification-before-completion. Discovers exact signatures against real libraries with read-docs (the spec froze structure, not types). Ends with a light, single-pass conformance review that the code matches the agreed structure. Does NOT re-architect — if the design proves wrong, stop and return to co-design. Also invocable as /implement-spec.
---

# implement-spec

Phase 3 of workflow B — the **filler**. The user owns the architecture and it is
already agreed in the spec; your job is to write the bodies and wire them
together so the whole thing works. When the structure is clear — files, classes,
functions, and their names, in `diagram.mmd` and `spec.md` — filling it
correctly is exactly what you are good at. This phase does that, test-first, and
checks the result matches what was agreed.

The spec is the contract:

- **`spec.md`** — the problem, the design decisions and their reasons, and the
  ordered `todo` fill-list.
- **`diagram.mmd`** — the agreed structure (classes, relationships, named public
  methods). This is what the code must match.
- **`contract.md`** *(if present)* — the precise signatures, for when the
  interface is itself the deliverable.

## The filler's stance

- **Fill the agreed structure; do not re-architect it.** The classes,
  relationships, and public methods in `diagram.mmd` are the user's decisions.
  Build them as named — do not rename, merge, split, or add to the public
  structure on your own.
- **Discover signatures; do not invent them.** The spec froze *structure*, not
  types — deliberately. Pin the exact parameters, types, and return shapes now,
  against the real libraries, using `read-docs` (Context7). A signature guessed
  from memory is the exact bug this defer-to-fill approach exists to avoid.
- **Wire everything; leave no orphans.** Each todo item builds on the previous
  and ends by integrating into what is already there — no hanging code that is
  not connected.
- **If the design proves wrong, stop — do not quietly fix it in code.** If while
  filling you find the agreed structure cannot work (a missed case, a pattern
  that fights the real API), surface it to the user and return to `co-design`.
  Silently re-architecting during fill breaks the ownership the whole workflow
  exists to protect.

## Reuse, do not reinvent

This phase drives the shared **base skills** — use them as-is, do not restate
them:

- **`test-driven-development`** — every unit is built red → green → refactor, one
  at a time.
- **`verification-before-completion`** — the full gate green, with the behaviour
  actually observed, before the work is called done.
- **`systematic-debugging`** — when a test fails for a non-obvious reason, find
  the root cause before patching; never paper over a failure with a guess.
- **`read-docs`** — pin real, version-correct signatures against the libraries
  (see below); never write a dependency's API from memory.

## The flow

### 1. Load the spec

Read `spec.md`, `diagram.mmd`, and `contract.md` (if present). Understand the
agreed structure and the order of the `todo` list before writing anything.

### 2. Fill, one todo item at a time

Work the `todo` list in order. For each item:

1. **Research** the real APIs it touches with `read-docs` — pin the current,
   version-correct signatures.
2. **Build it test-first** with `test-driven-development` — red → green →
   refactor.
3. **Wire it in** — integrate with the units already built; no orphaned code.

Keep the code matching `diagram.mmd`: the classes, relationships, and public
method names stay as agreed.

### 3. Verify

Run `verification-before-completion` — the full gate green (the project's
`make check` or equivalent), with the behaviour observed, not assumed.

### 4. Conformance review (light, single pass)

Hand the diff to the **`conformance-reviewer`** subagent (turn-capped, so it
stays small — this is a check, not workflow A's convergence loop). It verifies
two things only:

- **Structural conformance** — every class, relationship, and public method in
  `diagram.mmd` (and `contract.md`, if present) is present in the code as
  agreed; nothing was silently renamed, merged, or added to the public surface.
- **Correctness** — the code does what `spec.md`'s decisions intend.

Fix what it flags. One pass is enough. If it surfaces a *design* problem rather
than a fill problem, that goes back to `co-design`, not another review round.

### 5. Done

The spec is filled, the gate is green, and the code matches the agreed
structure. The task is complete.

## Red flags — stop

- You are about to rename, merge, split, or add to the public structure in
  `diagram.mmd` — that is a design change, not a fill.
- You are writing a library call's signature from memory instead of `read-docs`.
- You are leaving code that is not wired into the rest.
- A unit went in without a test written first.
- You found the design is wrong and are fixing it in code instead of returning
  to `co-design`.
- You are looping the conformance reviewer to convergence — it is one light pass.

## Checklist

Before calling the task done:

- [ ] Every `todo` item is built, test-first, and wired in.
- [ ] The code matches `diagram.mmd` — agreed classes, relationships, and public
      method names, unchanged.
- [ ] Signatures were pinned from `read-docs`, not memory.
- [ ] `verification-before-completion` passed — gate green, behaviour observed.
- [ ] The conformance review passed (one pass); its findings are fixed.
- [ ] Any design problem found during fill was taken back to `co-design`, not
      patched silently.
