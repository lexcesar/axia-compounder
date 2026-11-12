---
name: review
description: Multi-lens review with adversarial verification of the findings. Use after implementing, before commit/PR, or when the user asks for a review of a diff/branch/files. Token "ultra" = swarm engine (rounds until dry + 3-vote tribunal).
argument-hint: "[scope: branch | files | empty = diff vs default] [apply] [ultra] [budget:released]"
---

# /review — panel + tribunal

Input: `$ARGUMENTS` (token `apply` = beyond reporting, apply safe-class fixes).

Two stages because reviewer agents have one specific poison: PLAUSIBLE-BUT-FALSE findings.
The panel finds; the tribunal kills the false ones. Only what survives reaches the user.

## Step 0 — Scope
No argument: diff of the current branch vs default (`git diff <default>...HEAD` + working tree).
With argument: whatever it says. Empty diff → say so and stop. Note: N files, ~N lines.
Giant diff (>~1500 lines): review by area in rounds and say you did that.

## Step 1 — Panel (parallel)
Dispatch the 4 reviewers in ONE single message (true parallelism), each with the scope + the goal
of the change (1 sentence) + format instruction:
`correctness-reviewer`, `security-reviewer`, `simplicity-reviewer`, `tests-reviewer`.
Each is a file in this plugin's `agents/` folder (`../../agents/<name>.md` from this SKILL.md).
This skill explicitly asks for sub-agents. A host that doesn't register them as agent types
still gets the panel: one generic sub-agent per lens (Codex: one `spawn_agent` call per lens,
`fork_turns="none"`), its message = that file's body followed by the brief. Their `tools` lists
then bind by instruction only — say so in COVERAGE.
Small diff (<50 lines, no external input surface): correctness + tests alone suffice — say you
trimmed the panel. No subagent tool at all: run the 4 lenses yourself, in sequence, one pass per
lens (don't mix — a single lens at a time is what keeps the eye sharp).

## Step 2 — Dedup and corroboration (you, no agent)
Merge findings at the same `file:line`. Corroborated by 2+ reviewers → severity rises 1 level.
Discard style findings with no behavior change (not this panel's job).

## Step 3 — Adversarial tribunal
Every SEVERE/MEDIUM finding goes to the `adversarial-verifier` (dispatched as in Step 1;
parallel, one per finding; many findings → group by file) with the order: REFUTE this — open the
code, build the concrete failure scenario, hunt for the counterexample. Verdict: CONFIRMED
(scenario demonstrated) | REFUTED (dies; vanishes from the report) | INCONCLUSIVE (downgraded to
"suspicion"). MINOR ones skip the tribunal (too cheap to judge — report them as minor as they are).
Codex keeps finished sub-agents open and caps how many may be open, so there the tribunal reuses
the panel: `followup_task` each finding to the panel agent of ANOTHER lens, its message = the body
of `../../agents/adversarial-verifier.md` + the finding. Whoever found a defect never judges it.
**Demonstrated = executed.** CONFIRMED needs proof RUN during this review — a test, script, query
or grep whose output shows the defect. A scenario only reasoned out is INCONCLUSIVE, however
obvious it looks. No subagent tool at all: you are the tribunal — follow
`../../agents/adversarial-verifier.md` yourself, one finding at a time, running each proof; the
report then says `tribunal: inline`, never that a tribunal confirmed it.

## Step 4 — Report
```
VERDICT: <approved | reservations | rejected> — 1 sentence
CONFIRMED (by severity):
1. [SEVERE] file:line — <defect> | Scenario: <input/state → consequence> | Proof: <command run → observed output> | Suggested fix: <1 line>
SUSPICIONS (inconclusive): <...>
MINOR: <grouped, 1 line each>
DISCARDED BY THE TRIBUNAL: <N findings refuted — not problems>
COVERAGE: <lenses run + where we searched without finding anything> | engine: <N sub-agents spawned> | tribunal: subagents | generic subagents | inline
```
COVERAGE names what you actually ran: count the sub-agents you spawned; zero → `inline`, whatever
this skill asked for. `Proof:` copies the observed output, numbers included — never a retelling.
Without the `apply` token: the opinion is the deliverable — don't touch the code. Close with the
routed menu:
```
Review ready (N confirmed, N minor). Next step?
1. Apply safe class — only mechanical/covered fixes, suite after each one
2. Fix item by item — walkthrough of the confirmed findings with me
3. Just record — I write the findings to docs/plans/<context>-residuals.md and stop
```
Recommend by severity ("2 SEVERE confirmed → option 2; only minors → option 1").

## Ultra mode (`ultra` token)
Same contract and report as Steps 0–5 — only the ENGINE of Steps 1–3 changes, for scale.
Inspired by `/code-review ultra`: more rounds, more votes, less wall-clock. Runs LOCAL
(session tokens), not in any cloud.

**Cost and consent:** 3–10× a normal `/review`. Without `budget:released` in the arguments,
announce the estimate ("~N agents: panel 4×R rounds, tribunal 3 per finding") and ask for an
ok BEFORE firing.

Engine, by capability (detect and degrade gracefully, as in `/slfg`):

1. **`Workflow` tool available** — deterministic orchestration script:
   - **Pipeline, no barrier**: each lens's findings enter the tribunal while other lenses
     still sweep.
   - **Loop-until-dry**: after the first panel pass, re-fire finder rounds (each briefed with
     what was ALREADY found — "hunt what the previous round missed") until 2 consecutive rounds
     yield nothing new. Dedup against everything SEEN (including refuted findings — else
     rejected findings reappear and the loop never converges).
   - **3-vote tribunal**: each SEVERE/MEDIUM finding judged by 3 `adversarial-verifier` calls
     with distinct lenses (correctness / security / does-it-reproduce). Dies with ≥2 REFUTED;
     CONFIRMED needs ≥2 non-refutations.
   - **Budget**: user gave a token target ("+500k") → scale rounds off `budget.remaining()`;
     no target → cap at ~15 agents total.
   Script skeleton (adapt scope/prompts; JS, no TS annotations):
   ```js
   export const meta = { name: 'review-ultra', description: 'Panel rounds until dry + 3-vote tribunal',
     phases: [{ title: 'Find' }, { title: 'Verify' }] }
   const seen = new Set(), confirmed = [], minors = []; let dry = 0, round = 0
   while (dry < 2 && (budget.total ? budget.remaining() > 50_000 : round < 3)) {
     round++
     const found = (await parallel(LENSES.map(l => () =>
       agent(brief(l, [...seen]), { phase: 'Find', schema: FINDINGS })))).filter(Boolean).flatMap(r => r.findings)
     const fresh = found.filter(f => !seen.has(key(f)))
     if (!fresh.length) { dry++; continue }
     dry = 0; fresh.forEach(f => seen.add(key(f)))
     minors.push(...fresh.filter(f => f.sev === 'MINOR'))
     await parallel(fresh.filter(f => f.sev !== 'MINOR').map(f => () =>
       parallel(['correctness', 'security', 'reproduces'].map(lens => () =>
         agent(refuteBrief(f, lens), { phase: 'Verify', schema: VERDICT })))
         .then(vs => { if (vs.filter(Boolean).filter(v => !v.refuted).length >= 2) confirmed.push(f) })))
   }
   return { confirmed, minors, examined: seen.size }
   ```
2. **Subagent tool only** — fixed 2 rounds of the 4-lens panel (round 2 briefed with round 1's
   findings), tribunal of 1 verifier per finding as in Step 3; each wave in ONE single message.
3. **No subagents** — run the normal `/review` inline and say ultra was unavailable.

Report: Step 4 format, plus one line:
`Ultra: <N agents, N rounds, N found / N refuted / N confirmed> | engine: workflow|subagents|inline`

## Step 5 — Application (only with `apply`)
Classify each CONFIRMED finding:
- **Safe class** (mechanical, local, behavior covered by an existing test or trivially
  verifiable): apply, smallest diff, run the suite after EACH application.
- **Unsafe class** (requires a design decision, changes a contract, no coverage): do NOT apply —
  return it in the list with the why.
Final report: applied (with green suite) vs returned. Suite broke with a fix → revert THAT fix
and return the finding with the note.
