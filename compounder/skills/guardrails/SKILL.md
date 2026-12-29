---
name: guardrails
description: Interviews the user and drafts layered guardrails for them to paste — tool permission rules (mechanical), invariants for the project's instructions (judgment), AUTONOMY.md zones (criterion). Edits none of these files. Use when setting up a project or after an incident.
argument-hint: "[optional - specific area, e.g. \"database\"]"
---

# /guardrails — build tailored boundaries

Requested focus (if any): `$ARGUMENTS`

Clear limits INCREASE useful autonomy: the more the user trusts the fences, the less they
need to watch every step. The four layers and defense in depth: `reference.md`
next to this skill (`${CLAUDE_PLUGIN_ROOT}/skills/guardrails/reference.md`) — read it first.

## Step 1 — Reconnaissance (before asking)
Look at the project and deduce what you can on your own: stack, available scripts, existence of
local secrets files (never open them), apparently sensitive directories (`migrations/`, `infra/`, `deploy/`), CI with deploy,
existing permission rules, project instructions, `AUTONOMY.md`. Do not ask what the repository
already answers.

## Step 2 — Interview (one round, at most 7 questions, grouped)
Use AskUserQuestion/direct questions, always offering a recommended default. Ask by RISK
("what would give you a bad night if I did it?"), then translate disaster → pattern yourself:
1. **Untouchables:** which paths/files should I never modify? (suggest the ones you deduced)
2. **Secrets:** where do they live? (a local secrets file? vault? elsewhere)
3. **Forbidden vs. confirm-first commands:** deploy? migrations? push? recursive deletion?
4. **Environments:** is there any risk of me reaching staging/production from here? How do I tell them apart?
5. **Autonomy budget:** may I install dev-dependencies? create files? delete dead code?
6. **Sensitive data:** anything that must never leave this machine (not even in a subagent/service prompt)?
7. **Pace:** do you prefer that I ask more (safety) or push ahead more (speed)?

## Step 3 — Draft in layers
For each answer, choose the HARDEST layer that can hold it:
1. **Permission rules** (`deny` / `ask` / `allow`) — mechanical, does not
   depend on the model remembering. Everything that can be a tool pattern goes here.
2. **Project instructions → Invariants** — rules that require judgment ("never edit a merged migration").
   Testable sentence: starts with "never"/"always" + an observable condition.
3. **`AUTONOMY.md`** — zone adjustments (e.g.: user allowed dev-deps → move to 🟢;
   asked for more confirmations → move items to 🔴). No AUTONOMY.md in the project → propose
   creating one with three zones (🟢 act and note / 🟡 act and announce / 🔴 ask first) seeded
   from the answers.
4. **Programmatic check** (optional, only if the user asks) — describe what it should block and
   that a broken one disrupts everything. The user writes and installs it; this skill does not.

Every new fence carries its why (next to the rule in the instructions or AUTONOMY.md, not in the JSON); the same
critical risk appears in ≥ 2 layers.

## Step 4 — Hand over, never apply
Show the exact text of every layer at once, one copyable block per destination, and say where
each one goes. The user adds them. Do not edit permission rules, project instructions or
AUTONOMY.md, even if asked to go faster: these change how you behave in later sessions, so
the user's hand puts them there. End with the 3-line summary: what each block would forbid, what would ask for confirmation, what
it would free up — and the sentence: "to revisit this in the future, run `/axia-compounder:guardrails` again;
to evolve from incidents, `/axia-compounder:compound` drafts lines for these same layers."
