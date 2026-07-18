# Workflow A — story-driven

Task decomposition into reviewer-converged user stories, built test-first and
AI-driven. Run as a **loop** in **two phases**; neither is a straight line —
each repeats until it converges.

**Planning phase — loop until the story set converges.** Driven by `plan-task`:
propose the story set → `reviewer-loop` challenges the decomposition → revise →
re-review, until no CRITICAL/MAJOR remains. Only then write the story files, and
run `reviewer-loop` once more on what was written. No code is written until this
converges.

**Coding phase — loop per story until done.** Driven by `implement-story`, one
story at a time in dependency order: `test-driven-development` (red → green →
refactor, one unit at a time, itself a loop) → `verification-before-completion`
(the full gate green, with the behaviour observed) → `reviewer-loop` (repeat
until no CRITICAL/MAJOR) → commit → next story.

| Phase | Entry skill | Loops until |
|-------|-------------|-------------|
| Plan | `plan-task` | story set has no CRITICAL/MAJOR |
| Code (per story) | `implement-story` (nests `test-driven-development` → `verification-before-completion` → `reviewer-loop`) | gate green and review converged |

`plan-task` plans only and hands off to `implement-story` to build. `review`
runs a single pass; `reviewer-loop` runs it to convergence. The four base skills
— `read-docs`, `test-driven-development`, `verification-before-completion`,
`systematic-debugging` — are used throughout: research current docs before
deciding (via Context7), build test-first, verify, and root-cause any non-obvious
failure before fixing it.
