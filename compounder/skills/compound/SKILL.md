---
name: compound
description: Capture the session's learning and file each lesson at the right address (docs/solutions/, docs/decisions/, project instructions, memory, CONCEPTS.md), always with your approval first. Use after solving something that cost time. Refresh mode to prune the library; explainer mode to turn it into an onboarding artifact.
argument-hint: "[learning context | refresh]"
---

# /compound — interest on knowledge

Input: `$ARGUMENTS`

The compounding thesis: the first solution costs an investigation; documented AT THE RIGHT
ADDRESS, the next occurrence costs minutes. The classic mistake is capturing expensively
(ceremony → capture skipped) or capturing everything (noise → an unreadable library). This skill
distills and routes. Cheap enough to run EVERY time something cost time.

## `refresh` mode (input = "refresh")
Sweep `docs/solutions/**/*.md` and `docs/decisions/**/*.md`, skipping `archive/`: for each
record, do the cited paths/symbols still exist (quick grep)? Is it still how the project does
it? Then classify by FUTURE value — never by age or size:
- **keep** while it still guides a change: a rejected alternative that remains tempting, a
  negative guarantee ("X must never…"), an ownership boundary, a reintroduction condition;
- **update** what changed — in a decision record only facts that moved (paths, names, keys),
  never the decision itself: a changed decision is a new record that supersedes the old one,
  both cross-linked;
- **retire** (move to `<dir>/archive/` with a reason note) when complete and no longer guiding;
  an archived record is history, never cited as a current rule;
- **delete** when it only recorded a mechanical change (rename, move, formatting).
Propose per record, apply after ok. A library that lies is worse than an empty one.
Then the **enforcement audit** — rules, not just docs, go stale: sweep the rule surface
("never/always" lines in the project's instructions, permission rules, gates in CI and scripts) and classify each rule that
matters: HARD (a deny rule, hook, or CI check blocks on its own) or instruction-only. For each
gate found: can it go red, and does it fail closed when its own tool is absent? Report the
ghosts. A rule whose only enforcement is text is a leak waiting for a default to exploit it
(2026-08-18: a harness default beat a written attribution rule in a client repo; only a settings
key plus a CI gate closed it). Done.

## `explainer` mode (input = "explainer")
The library records; it doesn't teach — a new dev or agent internalizes nothing by knowing the
files exist. Build an inoculation artifact: harvest the lessons that carry a REAL incident
(`docs/solutions/` Symptom/Cause, project rules with dated incidents) and pick at most the ~7
most expensive — an explainer that lists everything teaches nothing. Each lesson, in order:
1. **The rule** as a headline → 2. **the incident** that birthed it (date, what it cost) →
3. **why the obvious path fails** → 4. **simulation**: 1–2 questions with hidden answers that
test whether the reader would catch it fresh ("what happens at build time?" — never trivia recall).
Output: self-contained HTML at `docs/onboarding/explainer.html` (no external deps; `<details>`
hides the quiz answers) — markdown if the user prefers. Close with "you are inoculated when you
can answer every simulation" + pointers to the full library. Done.

## Step 1 — Harvest (with `$ARGUMENTS` as a hint; otherwise, sweep the session)
What in this session: took > 15 min to figure out? surprised you (the system wasn't what it
seemed)? was a user correction? will recur if not written down? List candidates, 1 line each.
Nothing qualifies → say so and stop. An empty compound doesn't invent lessons.

## Step 2 — Value bar (per candidate)
Record ONLY if: (a) it will save real time in a plausible future occurrence AND (b) it isn't
derivable from the code/git AND (c) you can write "when X, do Y because Z". Failed any one → trash.

## Step 3 — Routing (one address per lesson)
| The lesson is... | Address | Form |
|---|---|---|
| Reusable technical solution (solved bug, library gotcha, pattern that worked) | `docs/solutions/<category>/<slug>.md` | Solution doc (below) |
| Stable project rule ("never X here") | The project's instructions — handed to the user to paste, never written by this skill | 1 line: rule + the incident that birthed it (≤1 sentence, dated) when one exists — an anchored rule survives renegotiation; line-test: only goes in if it changes behavior |
| User preference/style | Project memory — handed to the user to paste, never written by this skill | Distilled rule + Why + How to apply |
| Domain term with local meaning | `CONCEPTS.md` (create it if missing) | Term + definition in 1–3 sentences |
| Decision expensive to reverse, or one that will raise "why did we do it this way?" in 6 months — with the alternatives it beat | `docs/decisions/YYYY-MM-DD-<slug>.md` | The project's `docs/templates/adr.md` if it exists; else `# <decision>`, `Status: accepted \| superseded by <link>`, then Problem / Decision / Rejected alternatives / Consequences |
| Repeatable multi-step procedure | Patch to an existing skill/command, or proposal for a new one | Proposed diff |
Solution categories: `bugs/`, `integration/`, `performance/`, `conventions/`, `infra/` (create
on demand; don't create empty taxonomy).

## Step 4 — Anti-duplicate (before writing)
Grep `docs/solutions/` and `docs/decisions/` for the lesson's terms. A doc on the subject
already exists → UPDATE it (and note `updated: YYYY-MM-DD`) — unless it is a decision record
whose decision changed: that gets a new superseding record (refresh's `update` rule).
Duplicates diverge and start lying.
The new lesson contradicts or partly supersedes a record on another subject → settle it in this
same pass: retire the old one, or cross-link both and correct the facts that changed. Never
leave the contradiction for `refresh` to find.

## Solution doc (fixed format, ~20 lines — fits in the searcher's head)
```markdown
---
title: <1 symptom-oriented sentence — how someone would search for this>
date: YYYY-MM-DD
category: bugs|integration|performance|conventions|infra
tags: [<module>, <lib>, <symptom>]
---
## Symptom
<what is observed — paste the literal error if there is one (it's what the future will grep)>
## Cause
<the primary cause, 2–4 lines>
## Solution
<what fixes it, with file:line or command>
## Prevention
<test/guardrail/rule that prevents recurrence — or "none viable">
## References
<commits, PRs, links, related docs>
```

## Step 5 — Close the loop
1. Show every lesson: address → the exact text. Then STOP and wait for the user's yes. No
   exceptions: nothing is written first and announced later, not even a rule that constrains
   only you, and not when another skill or a pipeline called this one. No answer = nothing
   written. After the yes, write only the approved records under `docs/` and `CONCEPTS.md`.
   Lines for the project's instructions or memory are never written here: give each one in a
   copyable block, say where it goes, and let the user add it. Before showing, run the session-vantage test
   (`${CLAUDE_PLUGIN_ROOT}/agents/simplicity-reviewer.md`, item 7) on the proposed text: the
   record outlives this session, and a reader without its transcript must be able to use it.
2. Compounding only compounds if it gets READ: confirm the consumers exist — this plugin's
   `/brainstorm`, `/plan` and the `researcher` agent grep `docs/solutions/` and `CONCEPTS.md`;
   `/plan` and `researcher` also read `docs/decisions/`. If the project's instructions don't yet
   mention `docs/solutions/`, hand the user the discovery line to paste: "Before investigating an error or
   planning in a new area: grep `docs/solutions/` (solution library) and `docs/decisions/`
   (why things are the way they are), and check `CONCEPTS.md` (vocabulary)."
3. Recurrence of an already-recorded lesson that was NOT consulted → the problem is discovery,
   not content: improve `title`/`tags` (symptom-oriented) instead of writing another doc.
