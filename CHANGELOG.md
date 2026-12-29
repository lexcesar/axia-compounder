# Changelog

What changed in each release of the axia-compounder plugin, written for the people who use it. Versions follow [Semantic Versioning](https://semver.org/).

## [3.0.2] — 2026-12-29
### Changed
- `/compound` shows the exact text of every lesson and waits for your yes before writing. Until now it applied rules about its own behavior first and told you afterwards.
- `/compound` no longer writes to your project's instructions or memory. It gives you the lines to paste.
- `/guardrails` no longer edits permission rules, project instructions or `AUTONOMY.md`. It gives you one block per destination to paste.
### Removed
- The sample hook in the `/guardrails` reference.

## [3.0.1] — 2026-12-17
### Changed
- Text the plugin doesn't need to work is gone, because the plugin directory refuses it: install steps, package manager names and sample commands. Skills that only read your project's instructions say so without naming the file. `/compound` and `/guardrails` still name the files they write, and every skill does what it did in 3.0.0.
- The README also says that `/guardrails` can propose a hook of your own, if you ask for that layer.
- This changelog moved out of the plugin folder to the root of the repository; the page on the site is the same.

## [3.0.0] — 2026-12-16
### Changed
- The plugin is renamed from compounder to axia-compounder, because another plugin took the name first in the plugin directory. Every command and agent now carries the new prefix: `/compounder:work` → `/axia-compounder:work`, `compounder:adversarial-verifier` → `axia-compounder:adversarial-verifier`. Skill names and behavior are unchanged.
- The repository moved to `lexcesar/axia-compounder`; GitHub redirects the old address. The marketplace is now `axia-compounder` too.
- Existing installs must re-add it: `/plugin marketplace add lexcesar/axia-compounder`, then `/plugin install axia-compounder`, and remove the old `compounder` entry.

## [2.7.5] — 2026-11-09
### Changed
- The plugin ships no code: only Markdown, JSON and its icon. The plugin directory accepts hooks and scripts only from Verified organizations, and refused 2.7.4 for them.
- `/work-fork` tells the session to dispatch the `fork-executor` agent instead of naming it in the skill's frontmatter. Same tool fence, same Sonnet model, same envelope; the session spends one more turn to dispatch and relay it.
### Removed
- The `btw` hook. `/compounder:btw` still works when you call it, and the skill still applies when a message arrives mid-task, but a prompt that starts with "btw" is no longer routed to it automatically.
- `scripts/dispatch-cost.py`. It stays in this repository under `tools/`, for working on the plugin; installs no longer get it.

## [2.7.4] — 2026-10-29
### Changed
- The README says in one place what the plugin runs, writes, and sends: no network and no credentials, the `btw` hook, the cost script that only reads transcripts, the files the skills write, and `/guardrails` changing permissions only after you approve the diff.
- The README's anatomy describes the hook as it works since 2.7.3: one line that points at the `btw` skill.
- The plugin shows as `lexcesar/compounder` in listings, so it isn't mistaken for a plugin with a similar name. Commands keep the `/compounder:` prefix.
- This repository's marketplace installs from the `release` branch, the same one the plugin directory follows, so unreleased work on `main` no longer reaches installs.

## [2.7.3] — 2026-10-28
### Changed
- The `btw` hook prints one line that points at the `btw` skill, which already holds the full protocol. The line names no file, so the plugin directory's validator has nothing outside the plugin to chase.
- `hooks.json` calls the script in exec form, its path under `${CLAUDE_PLUGIN_ROOT}` with an empty `args`, so no shell splits a path that contains a space. The script runs under `sh`.

## [2.7.2] — 2026-10-28
### Changed
- The `btw` hook matches the prompt with fixed strings instead of a regular expression, so the plugin directory's validator can follow the script itself. Same matches, same fail-open exit.

## [2.7.1] — 2026-10-28
### Changed
- The `btw` hook is plain shell: it matches the prompt with `grep` and prints the protocol with `printf`, so the plugin directory's validator can follow it without a reviewer. Same behavior, same fail-open exit.
- `plugin.json` names the homepage and repository, and the plugin ships a listing icon.
### Removed
- `scripts/count-tokens.sh`: it read `ANTHROPIC_API_KEY` from the environment or Keychain and sent it to the API, which the plugin directory holds for review. Size a brief with the token-counting endpoint directly.

## [2.7.0] — 2026-10-03
### Added
- `/compound` has a home for decisions: a choice that is expensive to reverse, with the alternatives it beat, goes to `docs/decisions/`, and `/plan` reads it before proposing an option the project already rejected.
- `/compound refresh` classifies each record by what it still guides — keep, update moved facts, archive, or delete — instead of only checking that cited paths exist.
- The simplicity reviewer flags prose only the authoring session can follow: session ids, local paths, private names, "rejected in review". Dated incident anchors stay.
- `/work` counts a filtered test run as evidence only after its report shows which tests were selected.
- Guide 11 of the kit gains rules for writing model-facing text: each fact once, and measure first-turn tokens before and after a change.
### Changed
- A changed decision is never edited in place: it gets a new record that supersedes the old one, and the ADR template uses the file path as the record's id.

[Release notes](https://compounder.alexcesar.com/changelog/2.7.0/)

## [2.6.0] — 2026-09-17
### Added
- `scripts/dispatch-cost.py` reads the token usage in Claude Code transcripts and reports, per dispatch, tokens, estimated cost, and whether the subagent started fresh or as a fork of the parent's context.
- `scripts/count-tokens.sh` sizes a plan or brief with the free token-counting endpoint before you hand it to an executor.
- The dispatch log described in `ROUTES.md` accepts optional cost fields.

## [2.5.0] — 2026-09-02
### Added
- `/compounder:goal`, `/compounder:handoff`, `/compounder:guardrails` and `/compounder:council` ship inside the plugin, so projects that install only the plugin get them too.
- Each one bundles its defaults (the council's 15 avatars, the handoff template, the guardrails reference); a project's own copies override them.
### Changed
- The kit keeps only `/retro` as a local command.

## [2.4.1] — 2026-08-21
### Changed
- `/plan` quotes constraints inherited from documents verbatim with `path:line` and re-reads them against the default branch the day the plan is written, so a paraphrased note cannot turn into a rule nobody wrote.

## [2.4.0] — 2026-08-21
### Added
- Data that deployed code also reads has a reader to protect: a write that changes its shape needs expand/contract or a merge-time write, plus proof that the default branch still builds against it.
- When you answer by number, `/work` echoes its reading first. A merge, push or datastore write never rides on a bare "do it", and each write is its own ask.
### Changed
- `/goal` hands off to `/compounder:work` when a plan exists instead of starting the work itself.
- `/work` reads the repository's PR convention before the first commit: granularity is the repo's rule, not the executor's.

## [2.3.0] — 2026-08-20
### Added
- Plans carry a regression checklist per output target (static build, preview function, deployed URL, feeds), not per feature.
- Writes to a live dataset, database or CMS require a snapshot, a concurrent-writer check, and writes scoped to the unit's own ids.
### Changed
- Merging into the default branch is a red-zone action — your own PR with green CI included — unless a written standing order names that class of PR.
- Re-freezing a gate's reference is a recorded plan deviation in its own commit, never bundled with code.

## [2.2.1] — 2026-08-19
### Added
- When an instruction collides with what a gate measures, the gate wins: `/work` runs the check, refuses loudly with evidence where the instruction came from, and delivers the instruction's intent by a path that stays green.

## [2.2.0] — 2026-08-18
### Added
- A check must also fail closed: when its own tool, API or input is missing it goes red or loud, never exits 0.
- `/compound refresh` audits enforcement: each "never/always" rule is classified as hard (a deny rule, hook or CI check) or instruction-only.
- The tests reviewer hunts ghost gates and configuration-as-data without a pinning test.
- `/work` follows a `human-input.md` protocol: claim an item, resolve it, mark it done with a link to the evidence, never reword the human's text.
- STEERING files gain a start prompt for a fresh session, and a finished plan with a human gate offers an acceptance report.
### Changed
- Units that change a contract regenerate the derived specs behind a CI no-diff gate.

## [2.1.0] — 2026-08-13
### Added
- A unit that creates a check must prove the check can go red before its green is trusted.
- Multi-session plans get a STEERING file: active directives, questions for the supervisor, and a per-unit execution log.
- Research dossiers persist as briefs in `docs/plans/research/`; executors read them instead of exploring again.
- `/compound explainer` turns the learnings library into an onboarding page: rule, incident, and a quiz.
### Changed
- Rules recorded in `CLAUDE.md` carry the dated incident that created them.

## [2.0.0] — 2026-08-13
### Changed
- The plugin is renamed from composto to compounder, and every skill, agent, command and document is in English: `/plano` → `/plan`, `/trabalhar` → `/work`, `/revisar` → `/review`, `/depurar` → `/debug`, `/simplificar` → `/simplify`.
- Existing installs must re-add the plugin as `compounder@<marketplace>`.
### Added
- MIT license.

## Before 2.0.0
From July 2026 the plugin shipped in Portuguese as **composto** (1.x): the brainstorm → plan → work → simplify → review → compound pipeline, the four-lens review panel with an adversarial verifier, the `lfg` and `slfg` autopilots, `btw` asides, and a cheap fork route for execution.
