<!--
Template: delivery summary (final report to the human).
Purpose: let the human decide in a few minutes whether to merge and deploy: what changed, proof it works, what's left.
Writer: architect, after ACCEPTED, DESIGN-OK final and RELEASE-READY; devops appends deploy results later in release-plan.md.
Readers: human, coordinator.
IDs: refers to AC-n, BR-n, NFR-n, C-n, T-n, BUG-n, PC-n, DEC-n, S-n, K:<slug>; never introduces new ones.
Delete these comments when filling it in.
-->
# <STORY> Delivery summary: <title>

**Verdict:** ready to merge and release | ready with waivers | blocked. One sentence on what the change does for users.

## Sample: shown and built

Only when a sample was confirmed (`sample.md`). One row per `SMP-n`; "none" under differences when the built result matches.

| SMP | Built as shown? | Difference (and its BUG-n or RK-n) |
|---|---|---|
| SMP-1 | yes | |

## As built: the idea in pictures

One Mermaid view per `V-n` of `design.md`, drawn from the final code, each element with its `file:line`. Mark every difference from the design's view and name its `RK-n`.

| V | Same as designed? | Difference (RK-n) |
|---|---|---|
| V-1 | yes | |

## Business acceptance (analyst)

| AC / BR | Met? | Proven by |
|---|---|---|
| AC-1 | yes | T-…, T-… |

## Quality (architect)

| NFR | Target | Measured | By |
|---|---|---|---|
| NFR-1 | | | T-… |
Architecture review: DESIGN-OK final <date>; constitution deviations: none | ART-n waived by human.

## What changed

- Branch `<story_branch>` in `<repo>` (committed at wrap-up): `git diff --stat` summary, steps C-1..C-n.
- Dependencies / config / migrations / infra: …
- Docs: requirements/story status, ADR-…, architecture pages, runbook, backlog (always updated), log (paths).

## Parts (switch off, replace, remove)

Only when replaceable parts are on. One row per `P-n` in `design.md`, or none.

| Part | Switch off | Replace or remove: folder, wiring | Data left behind | Removal check | Flag remove by |
|---|---|---|---|---|---|

## Testing

- Runs: <n> (limit <n>); cases planned / passed / waived (who, why); exploratory charters done.
- Bugs: BUG-… (one line each); none open.
- Plan changes: PC-… (one line each).
- Coder self-checks on the final code: build / typecheck / lint / unit / integration.

## Release (devops)

Strategy, environments, release checks, rollback summary: see `release-plan.md`. Deploy status: not deployed.

## Decisions made by the human

DEC-n: question → answer (date).

## Risks reported (review these)

Every `RK-n` from `handoff-log.md`, already said in chat when it was found. "none" when none.

| RK | Risk | Evidence | What the run did | Still open? |
|---|---|---|---|---|
| RK-n | | | | |

Findings not reproduced (not fixed): none | finding, what was run.

## Decisions shifted right (review these)

Only when `shift_right: enabled`. One row per decision, no ranges: first those `AGAINST YOUR WORDS`, then the main technology (AI model, library, service), then the rest. The same list goes into the pull request text and the chat. Say "keep DEC-n" or "revert DEC-n" for each; details and revert plans are in `decisions.md`.

| DEC | Question | Decider and choice | Sources / votes | Effort | Revert affects |
|---|---|---|---|---|---|
| DEC-n | | | | | |

## Knowledge

- Reused (no research needed): K:… (one line each: what it answered).
- Added or renewed this story: K:… (question, expires YYYY-MM-DD).
- Superseded or found expired: K:… → K:….
- Knowledge index updated: `<knowledge_dir>/INDEX.md` (story row added). It is committed with this change.

## Project docs
- Pages created / updated / deleted per role (from each `WRAPPED`): `<path>` (role, one line).
- Roles skipped or pages left unchanged, and why. Pages with a stale or `pending` stamp: none | list.
- Index updated: `<docs_index>`.

## Next steps for the human

1. Hands-off: the pull requests are open and CI has run; try the result and say keep, change or drop. Otherwise: review the diff and say whether to push and open pull requests (title: `<type>(<scope>): <summary> (<STORY>)`); once CI is green, say merge. The default branch is never pushed directly.
2. Only if the config has `deployment: enabled`: send `DEPLOY-GO <env>` through the coordinator for each environment, staging first. Otherwise deploy with your own process using `release-plan.md`.
3. Follow-ups out of scope; open risks (R-n); what to watch after release.
