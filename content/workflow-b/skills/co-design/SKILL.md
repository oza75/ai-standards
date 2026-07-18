---
name: co-design
description: Phase 2 of workflow B — co-design. Use after gather-knowledge, when turning the gathered knowledge and the user's direction into an agreed design — the file/class/function structure, a mermaid diagram, and named parts. The USER owns the architecture; you are a thinking partner who proposes structure, offers 3–5 naming options for everything, draws the diagram, and challenges weak decisions — but the user decides. Freezes structure, not code. Ends by writing the spec; NEVER writes production code (that is implement-spec). Also invocable as /co-design.
---

# co-design

Phase 2 of workflow B — where you and the user turn the knowledge from
`gather-knowledge` into an **agreed design**: the structure the filler will
build. This is the opposite stance from the librarian. There, you had no
opinion. Here you are an active thinking partner — you propose structure, draw
the diagram, offer names, and push back on weak decisions. But one thing does
not change: **the user owns the architecture.** You propose; they decide.

This phase exists for ownership. The user wants to understand and own what gets
built rather than leave the AI to plan and build alone. Once the structure is
clear and agreed — files, classes, functions, and their names — the filler
(`implement-spec`) is very good at writing the bodies and wiring them together.
Your job here is to make that structure clear and agreed, *together*.

## The collaboration contract

- **The user owns the architecture; you propose and challenge.** Offer
  structure, patterns, and names. When the user gives a direction, follow it —
  but if you see a problem (a pattern fighting the grain of the code, a missed
  case, a misunderstanding), say so plainly. A partner who never pushes back is
  useless; a partner who overrides the user is worse. Surface the concern, then
  defer to the user's call.
- **Decisions are the user's, and each is recorded with its reason.** Every
  design decision that lands in the spec carries *why* it was chosen, so a
  future reader — and the filler — understands the intent.
- **Freeze structure, not code.** Agree the shape: which classes exist, how they
  relate, their responsibilities, and the public methods by name. Do **not** pin
  exact signatures or types up front — those are discovered during fill against
  the real libraries. Freezing them early is the spec-driven-development failure
  mode: an over-specified contract the code then has to fight.

## Naming — do this deliberately

Naming is hard and it matters; getting the names right is half of a good design.

- For every file, class, function, and method that needs a name, **propose 3–5
  options** and choose *with* the user. Never silently settle on one.
- Names state intent in full — a reader infers purpose from the name alone (see
  the Naming standard in `universal.md`). No abbreviations that are not already
  domain vocabulary.
- When the user is unsure, lay the options side by side with what each one
  emphasises, and let them choose.

## The flow

Not a straight line — expect to loop between shaping and naming until the
structure feels right.

### 1. Frame the decision

Restate the problem and the specific choices to be made, drawing on the
`gather-knowledge` digest. If a piece of knowledge you need is missing, go back
to `gather-knowledge` — do not fill the gap by guessing.

### 2. Choose the approach

The user picks from the digest's options — the pattern(s), the architectural
style, the refactoring approach. Record each decision and its reason. Challenge
a choice that looks wrong, then follow the user's call.

### 3. Shape the structure

Propose the file/class/function layout that realises the chosen approach, and
draw it as a **mermaid diagram**: the classes, how they relate (inheritance,
composition, dependency), and the **named public methods with a one-line
intent** — not full signatures. Iterate with the user until the shape is agreed,
naming everything together (3–5 options each, per above). If the structure leans
on a real library's interface, use `read-docs` to get that interface right
rather than inventing it.

**Pick the mermaid type that fits what is being designed.** Default to
`classDiagram` — OOP structure is the usual output and the shape the filler
builds against. Reach for another type when the design is about something else,
and use more than one when both structure *and* behaviour need to be agreed:

| The design is about… | mermaid type |
|----------------------|--------------|
| OOP class / object structure (default) | `classDiagram` |
| Runtime flow or module/component interaction | `flowchart` |
| A sequence of calls between participants | `sequenceDiagram` |
| A state machine | `stateDiagram-v2` |
| A data model / schema | `erDiagram` |
| Service / deployment architecture | `flowchart` (or `C4Context`) |

`diagram.mmd` holds the **primary structural** diagram (a `.mmd` file is one
diagram). When a second view is genuinely needed — say a `sequenceDiagram` for a
tricky runtime flow alongside the `classDiagram` — add it as another `.mmd` file
(e.g. `flow.mmd`), and reference it from `spec.md`. Do not add a second diagram
for its own sake; one clear structural view is usually enough.

### 4. Write the spec

Once the structure is agreed, write the spec folder under
`docs/codes/tasks/[CODE]-[name]/`:

- **`spec.md`** — the problem in a few lines, the design decisions with their
  reasons, and a `todo` checklist (an ordered fill-list for the filler; keep it
  concise).
- **`diagram.mmd`** — the agreed structure diagram.
- **`contract.md`** *(optional)* — a precise list of signatures, **only** when
  the interface itself is the deliverable (a public library, or a hard boundary
  two people build against in parallel). Otherwise omit it; signatures are
  discovered during fill.

### 5. Agree and hand off

The user confirms the spec. Then hand off to `implement-spec` to fill it. Do
**not** start writing production code here — the wall between designing and
filling is what keeps the user the owner.

## Red flags — stop

- You are about to make an architectural decision the user did not make.
- You named something silently instead of offering options.
- You are pinning exact type signatures into the spec before implementation.
- You are writing production code — that is `implement-spec`, not this skill.
- A design decision is going into the spec with no recorded reason.
- You hit a knowledge gap and are about to guess instead of returning to
  `gather-knowledge`.

## Checklist

Before handing off to `implement-spec`:

- [ ] The chosen approach is the user's, and each decision records its reason.
- [ ] Every named part was chosen from 3–5 options, together.
- [ ] The diagram shows classes, relationships, and named public methods — not
      full signatures.
- [ ] `spec.md` holds the problem, the decisions + why, and an ordered todo.
- [ ] `contract.md` exists only if the interface is the deliverable.
- [ ] No production code was written.
- [ ] The user has confirmed the spec.
