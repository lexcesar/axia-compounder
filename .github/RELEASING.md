# Releasing axia-compounder

Two branches matter. `main` is where work lands and where the site deploys from. `release` is what
users get: the Claude plugin directory follows it, and this repository's own marketplace fetches the
plugin from it (`git-subdir` source with `ref: release` in `.claude-plugin/marketplace.json`). A
commit reaches users only when it is merged into `release`. Every release also gets a `vX.Y.Z` tag
on that merge commit. To try unreleased work locally, run `claude --plugin-dir ./compounder`.

## Everyday change

1. Branch from `main` and open a PR into `main`. The **Check plugin** workflow runs the directory
   checks that work offline (`claude plugin validate --profile directory --strict`), a check for
   everything the directory has refused so far (`.github/scripts/check-directory-policy.py`), the
   changelog tests and a site stamp dry run. Text the directory refuses is
   rewritten or removed; `.github/directory-exceptions.json` stays empty.
2. If the PR touches `compounder/`, also run the directory's own Validate on the PR branch: in
   claude.ai/directory/manage, Submit new → Plugin bundle → Source, path `compounder`, Branch or tag
   = the PR branch → Validate, then Start over without saving. The portal runs checks the CLI does
   not, such as the name check. A clean Validate is not an approval: see **Refusals so far**.
3. Merge. Nothing reaches the directory yet.

## Release

1. One PR into `main` raises `version` in `compounder/.claude-plugin/plugin.json` and adds the
   matching `## [X.Y.Z] — YYYY-MM-DD` entry at the top of `CHANGELOG.md`. The site
   deploy refuses a version without its changelog entry.
2. Open a PR from `main` into `release` and merge it with a merge commit. The workflow fails the
   PR if the version did not change or its tag already exists.
3. Tag the merge commit and push the tag:
   `git fetch origin && git tag -a vX.Y.Z origin/release -m "axia-compounder X.Y.Z" && git push origin vX.Y.Z`
4. The directory picks up the new commit on `release` (push webhook, or **Check for new commits**
   on the plugin's page) and publishes it according to the plugin's publish setting.

One version per release, never one per fix: iterate on the PR branch until the portal's Validate
is clean, then release once.

## When the directory refuses a version

Never appeal and never reply to Anthropic. A refusal is a defect in the plugin:

1. Read the finding in the portal and open the text it points at.
2. Understand why it was refused: what the skill does, not only which word matched.
3. Fix the cause, record the refusal below, and extend the check so it fails here first.
4. Release a new version and submit it.

## Refusals so far

The directory checks its policy only after submission. Neither `claude plugin validate` nor the
portal's Validate runs that check, so both passed every version below. Add a row for each new
refusal, and extend `check-directory-policy.py` and its tests so the same one fails here first.

| Date | Version | What the portal said | What resolved it | What passed it before |
|---|---|---|---|---|
| 2026-11-09 | 2.7.4 (`21073db`) | "Hooks of type command accepted only from Verified organizations" (`LOCAL_CODE_HOOK_COMMAND`) | 2.7.5 removed the `btw` hook | CLI and Validate |
| 2026-11-09 | 2.7.4 (`21073db`) | "Files outside the allowed types accepted only from Verified organizations" | 2.7.5 moved the script to `tools/` | CLI and Validate |
| 2026-11-09 | 2.7.4 (`21073db`) | "Frontmatter keys outside the allowed list accepted only from Verified organizations" (`LOCAL_CODE_FRONTMATTER_KEY`) | 2.7.5 dropped `agent` from `work-fork` | CLI; Validate shows it only as a note |
| 2026-12-09 | 2.7.5 (`deec739`) | "Scan passed, but this version doesn't meet directory policy". The reason was not recorded; the submission's open finding was the name below | The rename in 3.0.0 | CLI; Validate showed a policy hold, "Name may be confused with an existing listing" |
| 2026-12-17 | 3.0.0 (`b6ec1fa`), first submission | "Name is too close to another name", matched `ankitkr3/compounded`; "Name isn't the one you submitted" | A new submission under the new name. Before a version is live, the name stays as submitted | CLI and Validate |
| 2026-12-17 | 3.0.0 (`b6ec1fa`), new submission | "Commands in the plugin's text" and "Files with commands or web addresses", both for "settings, credentials, hooks, or agents" in `CHANGELOG.md`, `README.md`, `agents/tests-reviewer.md`, `skills/compound/SKILL.md`, `skills/guardrails/SKILL.md` | 3.0.1 removed what the plugin doesn't need. The rest was appealed instead of fixed | CLI and Validate |
| 2026-12-17 | 3.0.1 (`583f554`) | The same two findings, now only for `README.md`, `skills/compound/SKILL.md`, `skills/guardrails/SKILL.md` and `skills/guardrails/reference.md`: the files in the exceptions list | The appeal was refused on 2026-12-28 (CASE-E9FC5D2B): the policy grants no exceptions, and no skill may write to instructions, memory or settings before a yes. 3.0.2 hands that text to the user and drops the names | CLI and Validate |

The last two are a word match. The portal lists at most five files: the five of 3.0.0 are the first
five, in alphabetical order, that named `CLAUDE.md`. `claude plugin validate` advises adding an
install line to the plugin's README; the directory refuses that line.
