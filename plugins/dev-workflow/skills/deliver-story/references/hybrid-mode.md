# Hybrid mode: solo for the work, two fresh subagents for the independent checks

Use when the run mode is `hybrid` (`/deliver-story <story> hybrid`, or `mode: hybrid` in the config). This session does what solo mode does (analyst, architect, coder and devops hats, one context, no messages) and runs only the two steps where independence matters as subagents: **testing** and **review**. Everything else is unchanged: `scope.md`, the story folder, ownership, IDs, gates, `check_gate.py`, loop limits, shift-right, the knowledge base, project docs.

Why: a subagent starts empty, so it can't be biased by how the code was written, but each run costs a cold read of its role file and the story files. Measured on FR-007: solo about 141k tokens, hybrid about 210k (1.5x); a variant with a subagent per role cost 3.6x and found nothing more. Two runs keep the independent tester and reviewer for a small extra read. Parallel writers are avoided on purpose: only this session writes code; the subagents write only their own files and review.

## Order

Follow the step table in `solo-mode.md`, with these changes:

| Solo step | Hybrid |
|---|---|
| 1-7 analyst, devops read, architect design, gate 1, coder plan, plan review | unchanged, in this session |
| 8 tester plan | the **tester subagent** writes `testing-plan.md` (part 1 below) after `DESIGN-OK`, before any code exists; then this session wears the analyst hat for `BA-FEEDBACK` on the plan and the coder hat reads the cases assigned to `coder` (coder step 2) |
| 8b plan gate | unchanged, in this session, after the tester's `TEST-PLAN-READY` and the `BA-FEEDBACK` |
| 9 coder implements | in this session (implements the coder-owned cases too, runs the "break it" pass and self-checks; the `code-ready` gate needs the testing plan). Meanwhile the **tester prepares** (part 1b below) |
| 10 tester runs, 11 acceptance and final review | the **tester (part 2) and reviewer subagents run together** (below), each on a **frozen copy** of the code (next section), and write only their own files |
| 10b fix loop | **one batched round**, started as soon as the first of the two reports: collect every bug and review finding from both, fix them all, then resume each subagent once for the changed parts |
| 12-15 release checks, delivery, docs, commit, gate 2 | unchanged, in this session; run `check_gate.py` before logging |

## Frozen copies: nobody waits for the other, nobody judges moving code

The tester and the reviewer never read or run the worktree the coder edits. They get a copy made by a script, so fixing can start while one of them is still busy:

```
python3 ${CLAUDE_PLUGIN_ROOT}/skills/deliver-story/scripts/freeze.py <story folder> <worktrees_dir>/<STORY>.test <code repo worktree> [...]
```

It holds the uncommitted work too, prints `code:<id>` and notes the id in `frozen.txt` in the story folder. Freeze the tester's copy after the plan gate (part 1b), at `CODE-READY` and at each `FIXED-RETEST`. Use `<STORY>.review` for a reviewer who starts earlier than the tester. Installed dependencies stay in a copy when it is frozen again; `<STORY>.test` has its own ports and data, apart from the coder's (`parallel-runs.md` §2), written in `scope.md`.

- **Freeze into a copy only when nobody is using it**: never while the tester or reviewer working in it has not replied.
- **Name the id**: the `CODE-READY` and `FIXED-RETEST` lines say which `code:<id>` they hand over, and every `ALL-PASSED` and `DESIGN-OK final` line names the `code:<id>` it judged. The `delivered` gate fails when one of them names an older copy or when the code changed after the last one was frozen, so a pass on old code never counts for new code.
- No frozen copy (the script failed): then wait for both replies before touching code.
- After the `delivered` gate passes, remove them: `git -C <repo> worktree remove --force <copy>`.

## The tester subagent (part 1: plan before code; part 2: run after `CODE-READY`)

Spawn `Agent` with `subagent_type: dev-workflow:tester` after the architect's `DESIGN-OK` on the implementation plan, before the coder writes code, so the plan cannot lean on the code. Prompt (short, no pasted documents):

```
You are the tester for story <STORY>. Read ${CLAUDE_PLUGIN_ROOT}/agents/tester.md.
Story folder: <tasks_dir>/<STORY>/   Config: <config path>   Scope: <tasks_dir>/<STORY>/scope.md
Hybrid mode: you are a subagent; don't use SendMessage, don't ask the human. Run every command under a timeout and stop servers you start. Cover the design's "Failure modes" section. Read "send X to Y" as: write the file, then append the one-line X entry to handoff-log.md.
Part 1 now: write testing-plan.md from requirements.md, sample.md when there is one (one case per SMP-n) and the NFRs and "Failure modes" in design.md only; do not open src/, implement-plan.md or any diff. Assign each case a level and owner (coder for unit/integration/API at code level, tester for curl/browser). Any AC or BR you cannot turn into a test case (vague, untestable, contradictory) is not guessed at: list it under "Untestable requirements" and log `PLAN-GAP`. Log TEST-PLAN-READY and stop; part 2 comes later.
Reply in at most 5 lines: the log line, the coder-owned cases, any PLAN-GAP.
```

Before coding, fold the plan in here: the analyst hat logs `BA-FEEDBACK` on `testing-plan.md` (a change goes back to the tester at part 2's start, listed in the resume message), and the coder hat logs a `QUESTION` for any coder-owned case it can't run at its level.

Part 1b, as soon as the `plan-ready` gate passes: freeze the code as it is before the change and resume the tester in the background with the message below; then start coding. Skip it when there is nothing to prepare (no app to start, no data, no scripts).

```
Part 1b, prepare while the code is written: <copy> is the code before the change, ports <...>, data <...>. Apply these plan changes first: <BA-FEEDBACK or "none">. Install, start the app, make the accounts and data your cases need, and write the scripts for your cases from testing-plan.md under evidence/, run against this copy where the old code allows it. Work only in this copy and the story folder; the coder's worktree stays closed to you. Judge nothing yet, log nothing. Stop what you started. Reply in at most 3 lines: what is ready, what is missing.
```

Part 2, after `CODE-READY`, a passing `code-ready` gate and a fresh frozen copy (once the tester has replied to part 1b): resume the same tester with `SendMessage` in the same message that starts the reviewer. If it can no longer be resumed, spawn a fresh tester with the part 1 prompt's first three lines and this part; it works from its own `testing-plan.md`.

```
Part 2: CODE-READY is logged. The code is frozen in <copy> as code:<id>, ports <...>; run everything there, the coder's worktree is changing. Apply these plan changes first: <BA-FEEDBACK or "none">. Then run the plan (curl or the browser as the config says, browser text first per your role: read_page/find, screenshots only for visual checks; local only; stop any server you start by PID), confirm the coder-owned cases in coder-log.md, write test-report.md, bugs.md, evidence/, and log ALL-PASSED or TEST-FAILED with code:<id>. Start cases that mostly wait (timeouts, random runs with a fixed length) first and in the background, each with its own port and data, and run the others meanwhile; shorten none. A case you only thought of after seeing the code is an exploratory X-n.
Update your testing docs page; return your docs-index row in the reply, don't edit docs_index.
Reply in at most 5 lines: the log line, bugs, files written.
```

## The reviewer subagent (architecture review in parallel, then acceptance)

Spawn `Agent` with `subagent_type: dev-workflow:architect` in the same message as the tester's part 2, after `CODE-READY`. It starts with part (b), the architecture review of the diff, while the tester runs; when the tester logs `ALL-PASSED` (and the `all-passed` gate passes) resume it with `SendMessage` for part (a), acceptance against `test-report.md`. It judges cold:

```
You are the independent reviewer for story <STORY>. Read ${CLAUDE_PLUGIN_ROOT}/agents/architect.md and business-analyst.md (acceptance part only).
Story folder: <tasks_dir>/<STORY>/   Config: <config path>
The code is frozen in <copy> as code:<id>; read and run it only there, the coder's worktree is changing.
Hybrid mode: you are a subagent; don't use SendMessage, don't ask the human, write no code. You run beside the tester: report every finding in one pass (not one at a time), including design drift from `design.md`, the "Failure modes" section, and whether each regression test would fail without the fix.
Read only requirements.md, design.md, decisions.md, the constitution, test-report.md, the triggered groups of references/anti-patterns.md, the fixed criteria of the areas the diff touches (`scripts/check_review.py list <AREA ...>`), <tasks_dir>/architecture-waivers.md if it exists and the story's whole diff: `git diff <base commit>` in the frozen copy. Do NOT open coder-log.md or implement-plan.md unless a finding needs them (one always does: compare the pre-existing tests the diff changed or deleted with coder-log.md "Existing tests changed"; a test changed without an AC-n or PC-n that requires it is a finding).
A behavior finding gives the command or test that shows it failing; mark one you could not run `unproven`.
First draw each V-n view of design.md again from the final code (file:line on every element) under "As built" in delivery-summary.md and mark every difference from the design's view. Assume it is wrong: look for the failing case first. (a) Acceptance: each AC/BR against test-report.md evidence, as a business user would judge. (b) Architecture review of the diff against design.md, NFRs and constitution.
Write findings in the "Quality (architect)" section of delivery-summary.md (numbered, citing AC/ART/NFR/STD/AP ids, with file:line for each STD or AP finding and the fixed severity and link of its STD row); log ACCEPTED/REJECTED and DESIGN-OK final/DESIGN-CHANGE, naming code:<id>, in handoff-log.md. Reply in at most 5 lines.
```

**Start the review earlier when the remaining self-checks are slow** (more than about two minutes of integration or browser suites): once the code is written, builds, and the unit tests and the "break it" pass are done, freeze it into `<STORY>.review` and start the reviewer, then run the slow suites. What changed between that copy and `CODE-READY` goes to the reviewer like a fix, and `DESIGN-OK final` always names the last code.

A `PLAN-GAP` for an untestable requirement comes back to this session: switch to the analyst hat, fix `requirements.md` (or raise a `DEC-n`), then resume the tester (part 1 again, for the changed requirements). This is the independent look at the requirements; no separate analyst run is needed.

A `REJECTED` or `DESIGN-CHANGE` joins the same batched fix (hat switch to coder); resume the reviewer once with `SendMessage` for the changed parts: the new copy and `code:<id>`, and the change itself (`git diff HEAD@{1}` in its copy, once frozen again). It reviews every line that changed, not only the findings.

## Few rounds, not many

The aim is one fix round, rarely two. What makes that work:

- **Design lists the failure modes** (`edge-cases.md`) and the coder attacks its own diff with them before `CODE-READY`, so the independent checks find the leftovers, not the first obvious cases.
- **Tester and reviewer run in parallel** on the same frozen `CODE-READY` code. **Start fixing with the first report**, in the coder's worktree; add the other's findings to the same batch when they come. Log `FIXED-RETEST` only when both have reported and everything from both is handled, never in between.
- **Prove a finding before fixing it.** Reviewers also reject correct code. Reproduce each bug and behavior finding first (run its command, or write the failing test); one that does not reproduce is not fixed: record it as `not reproduced` with what you ran in `delivery-summary.md`, and count it in `run-log.md`. A finding that cites a rule (`STD-`, `ART-`, `AP-`) with its `file:line` needs no reproduction.
- **Fix in one batch.** Do not fix and retest bug by bug. Group findings by root cause (one fix often closes several), fix, run unit tests once, freeze again, then resume both subagents in one message with the list of what changed. Retest and re-review the changed parts plus the regression set of every area touched. Use the time they need to draft the project docs pages (Wrap-up); before `WRAPPED`, check the drafts against the final code.
- **A second round is the limit** (a third goes to `BLOCKED`, or the remainder is a low-severity known limit recorded as a shifted-right `DEC-n` with the revert plan). A tester's "waived" is not a decision; you decide it in the architect hat.
- **Prove before you decide.** A shifted-right choice that changes runtime behavior (a limit, a cap, a timeout) gets one quick measurement before it is logged (a 10-line script against the running app), so it isn't reverted later. DEC-3 on SEC-3 (a drain cap) lost the 413 for 22 of 72 requests and was reverted; one measurement would have shown it.
- **Tests that hang cost more than any bug.** Run every test and server command under a timeout (`timeout 60`, or on macOS, which has none, `perl -e 'alarm 60; exec @ARGV' <cmd>`), and kill what you started. A leaked server fails fast, never waits.

## Notes

- The tester does not need the coder's test cases explained: the plan assigns "coder-owned" cases from the requirements; this session already ran its own unit tests at `CODE-READY`, and the tester re-runs `npm test` once.
- Subagents write only their own files; this session adds the docs-index rows they return.
- A subagent can't ask the human. Anything it cannot settle comes back in its reply; ask the human here, or with `shift_right: enabled` decide it here in the decider's hat (business: analyst, technical or operational: architect), record it `SHIFTED-RIGHT` as in `solo-mode.md` and resume the subagent with the outcome (a `PLAN-GAP` that would change what the human gets is asked; otherwise it becomes a shifted-right `DEC-n` that makes `requirements.md` testable). The tester and reviewer never decide for shift-right themselves: a decision made by the same run that judges the result is not independent.
