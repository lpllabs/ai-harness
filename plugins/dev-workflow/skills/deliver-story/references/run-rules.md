# Run rules (for the roles)

Shared by every role in a deliver-story run, played as hats in one session. The coordinator-only steps live in `../SKILL.md`; you don't need to read it.

## Rules every agent follows

0. **Only the agents in `scope.md` exist for this story.** Never log a hand-off to, or wait for, a role that is `skipped` or not started; its duty goes where `scope.md` says. A missing need is a `ROLE-REQUEST` (Step 1), not a guess.
1. **No push, merge, tag, PR or deploy** without the human's explicit OK in chat for that action (and, for deploys, that environment). The coordinator records approvals verbatim. The one exception: once the changes are final (`DELIVERED` and all `WRAPPED`), the coordinator (only) commits them on the story branches without asking. In a hands-off run (shift-right on, the default) pushing the story branches and opening pull requests needs no separate OK unless that push deploys (below, "Never shifted right"). At Gate 2 a yes to "push and open pull requests?" covers pushing the story branches and opening PRs; a later yes to "merge?" (only once CI is green) covers merging the PRs on the remote, fast-forwarding the local default branch and removing that story's worktree and branch. Never push the default branch or merge into it locally; never enable auto-merge unless asked.
2. **Story branch in the run's own worktree, never the default branch or a main checkout.** The coordinator creates both (`references/parallel-runs.md`); work only on paths inside the worktree, use the run's own ports and data; anything unexpected in `git status` is a question first.
3. **One writer per file set** (table above). To change someone else's file, log a `QUESTION` for its owner; changes to agreed documents go through the architect as `PC-n`.
4. Coder touches no docs except the codebase docs it owns (`references/project-docs.md`), and no infra; tester doesn't change app code; analyst and architect write no code; DevOps doesn't change app logic.
5. **Every hand-off is one line in `handoff-log.md`**: `<UTC time> [<STORY>] <TYPE> <summary>` (types in `templates/handoff-message.md`); detail lives in the story files.
6. **IDs trace across files** and are never renumbered: `AC/BR/BN` (analyst), `NFR/R` (architect), `C` (coder), `T/X/BUG/RUN` (tester), `D/S/RB` (devops), `PC/DEC` (shared), `ART` (constitution), `AP` (anti-pattern catalogue, `references/anti-patterns.md`); knowledge entries are cited as `K:<slug>` (project-wide, see Knowledge base).
7. **Loop limits**: `max_fix_rounds` per bug (default 3) and `max_test_runs` per story (default 5); past either, `BLOCKED` to the human.
8. **Decisions go to the human, not guessed**: business (analyst), technical (architect), operational (devops) questions are `DECISION` entries. The coordinator asks the human directly (`references/solo-mode.md`) and records the answer verbatim; work they don't block continues. A subagent never asks the human and never acts on a decision while it waits: it returns the `DECISION` to the coordinator. **Shift-right mode** (`shift_right: enabled`, below) changes who decides and removes the question for everything except gates 2 and 3 and the never-shifted list.
   - **Don't ask what is already answered.** When a recorded decision says what to do for the result you got ("if equal, take the simpler one"), apply it, log it and list it in the delivery summary. Still ask for anything on the never-shifted list and, outside shift-right mode, for a choice the story reserves for the human.
   - **Ask in plain words.** The human may not have read the story files: say what the choice is about and what each answer changes for them, and explain or replace every term the run made up ("slot", "gate", an ID).
9. **Keep your context small.** Don't re-read documents you already hold; read the part you need. Write state to your log in the story folder so a fresh run can resume from files.
10. **No secrets** in files or messages; seed accounts are named by the file that defines them; deploys use access the human already set up.
11. **Look it up before you research it**: read the knowledge index first and reuse an active, unexpired entry; record what new research taught you (Knowledge base, below).

## Shift-right mode (the default)

On unless the config says `shift_right: disabled` or the human asks to be asked for this run (SKILL.md, "Hands-off"); everywhere in this skill, `shift_right: enabled` includes a config that doesn't mention it. The human approves **what** is built before the work ("Sample first") and reviews decisions about **how** after it, so the run doesn't stop for those.

- Every `DECISION` goes to a role instead of the human: **business** ones that leave the approved sample and requirements as they are to the **business analyst** when in scope (else the architect); **technical and operational** ones to the **architect**. The decider researches it (web sources and this codebase), counts which option the sources mostly recommend, picks that one if it fits the constitution and context, and breaks ties toward the smaller effort.
- The architect (sole writer of `decisions.md`; the analyst hands over its choice, sources and vote in the `DECISION` line) records it as `SHIFTED-RIGHT` with `decider: business-analyst|architect`, the sources, the vote, the reason and a revert plan, replies `DECIDED DEC-n (shift-right)` in `handoff-log.md`, and logs a `PC-n` when it changes an agreed document. Work continues.
- The coder lists the code locations of each shifted-right decision in `coder-log.md` under its `DEC-n`, so it can be undone.
- Gate 1 (design approval) is implicit, as with `plan_approval: auto`.
- **No questions about the how, in any run mode (solo, hybrid).** The human is not asked to approve anything the run can decide: open `DECISION`s, the scope and run-mode confirmation (Step 1; record "shift-right: taken as assessed"), and Gate 1. The worth-it result is advice the human reads with the sample ("Sample first", below); it never stops or drops the story by itself. Each is logged as `SHIFTED-RIGHT` and appears in the delivery summary for review. The only questions left are the sample at the start ("Sample first"), the never-shifted list below, `BLOCKED` past the loop limits, and the one decision at Gate 2 (keep, change or drop). In solo and hybrid the coordinator never calls `AskUserQuestion` for the shifted kinds: it switches to the decider's hat, decides, records and moves on.
- **A choice the story reserves for the human** ("the owner decides from the numbers") moves to the end too, unless it is on the never-shifted list: the run applies the recorded rule or, without one, decides like any `DECISION`, and the question at Gate 2 shows the numbers with keep or revert.
- **Against the human's words.** When a decision leaves out or replaces something the human asked for ("train AI on that", and the run trains no model), start its choice with `AGAINST YOUR WORDS: "<their words>"`, report it at once as a risk, and put it first in the review at the end. A good reason doesn't make it a detail.
- **An answer settles only what the human said.** What the run then picks to meet it (which model, library, service or reader) is its own `SHIFTED-RIGHT` decision, never part of the human's `ANSWERED` one.
- **The review at the end shows the decisions, not a file name.** Before the question at Gate 2, list every `SHIFTED-RIGHT` decision in chat and in the pull request text, one plain line each: what was chosen, instead of what, and the drawback. First the ones against the human's words, then the main technology (AI model, library, service), then the rest. "Keep" confirms the ones listed. Any the human has not reviewed stays `SHIFTED-RIGHT` and goes to the backlog under "Decisions to review". The `delivered` gate fails on a decision the summary doesn't name.
- **Never shifted right; still the human's, and they block only what they block:** **the approved sample and the requirements: any change to what the human would see or get, however small or obvious**; push, merge, tag, PR and deploy; credentials and access; irreversible changes to existing data; spending money or a new paid service; weakening security or privacy; changing the constitution. One exception, for pushes only: in a hands-off run, once the `commit` gate passes, the coordinator pushes the story branches and opens the pull requests without asking, unless pushing a story branch deploys: the config says `deploy on push? yes`, or it says nothing and the repo's CI files show it. Merge, tag and deploy still wait for the human, and so does a push that deploys.
- The delivery summary lists every `SHIFTED-RIGHT` decision for review. When the human says "revert DEC-n" (now or later), the coordinator logs `REVERT DEC-n` and runs the architect. The architect switches to the recorded alternative (or the human's choice), logs a `PC-n`, the owners edit their files, the tester reruns the affected `T-n`, and the entry becomes `REVERTED`. "Keep DEC-n" makes it `CONFIRMED`. After the change is merged, a revert is a new change on a new branch, with the same steps.

## Sample first (hands-off)

People often cannot say what they want until they have tried it, so a hands-off run settles **what** with the human before it builds anything (SKILL.md, Step 1e) and leaves **how** to the roles.

- **What the sample is.** `sample.md`: the result as the human would meet it, each example numbered `SMP-n`. A screen with made-up data when the story has a screen (`sample.html`, one self-contained file in the story folder), otherwise worked examples: "you give this, you get that", one failure case included. It is made in minutes and builds nothing: no app code, no code repo.
- **What it is not.** Proof. A sample can promise what the real system cannot do (speed, real data, failure behavior). `sample.md` says so under "What this sample cannot show".
- **The human decides**, with the worth-it score beside it: confirm, again or drop. Nothing is assumed from silence, and nothing is built before the confirm (the `code-ready` gate fails on a sample that is only shown).
- **Once confirmed it is the yardstick.** The analyst (or the architect) writes `requirements.md` from it and each `AC-n` names the `SMP-n` it comes from. The tester gives every `SMP-n` a case in `testing-plan.md`; the `code-ready` gate fails on one that has none. Requirements add nothing the sample or the story doesn't say.
- **Only the human changes it.** Before showing a sample, check that its examples agree with each other and with the story. When a role finds that the confirmed sample or a requirement must change, is unclear, contradicts itself, or misses a case the human would notice, it is a question to the human, never a `SHIFTED-RIGHT`. Anything a user of the result can see counts, also when the examples come out the same either way: a mark or field that still shows, a case that is accepted or refused, a message. When in doubt, ask, several such questions together. Say what would change for them, recommend one answer, and go on with the work it doesn't block. A slip that changes nothing about what gets built (a wrong number in one example) is not worth a question, but never pass over it silently: leave the sample as it is and report it as a risk. Put the answer in the sample (a condition as its own `SMP-n`) and log a `PC-n` for what was already written from it.
- **A run that is already past it.** When hands-off starts on a story that already has requirements (a resumed run, or hands-off switched on later), don't go back and don't stop: report "no sample was confirmed" as a risk and compare the result with the requirements instead.
- **Built against shown.** Where the built result differs from the sample, it is a bug; when the sample promised something that cannot be built, report it at once as a risk and ask what to do about that part.

## When the human speaks mid-run

A message during a run is input to the run. Find the current state in `handoff-log.md`, say in one line how you take the message, do it, then go on from that state. Don't edit the code first and update the files later.

| The human | Do |
|---|---|
| wants the sample changed, not confirmed yet | the answer **again**: change the sample, show it, ask again |
| wants a different result after the confirm | change `sample.md` (and `sample.html`) first and show it; their words are the approval, so ask only when unclear. Log a `PC-n`, update requirements, design and test plan where it touches them, then build it; if code exists, FIXING, then `FIXED-RETEST` |
| says something doesn't work | a `BUG-n` with their words: FIXING, `FIXED-RETEST`, retest |
| wants it built another way | a `DEC-n` with the human as decider, and a `PC-n` when it changes the design |
| asks for a change after `DELIVERED` | "Changes at Gate 2" (below) |
| asks for work outside the story | say so and offer it as a new story |
| asks a question | answer it, and go on |
| says stop | stop where you are; the run stays open. "Drop it" or "leave the workflow" ends it: mark it finished (SKILL.md) |

## Views: review the idea, not the code

The human reviews what the code represents, not its lines. The architect chooses the few views that carry the idea of this story and says why each was chosen (`design.md`, "Approach", one `V-n` per view: a flow, a transaction boundary, a data model, a state machine, a pattern, or whatever else shows this idea best; there is no fixed list). At the final review the same views are drawn again **from the final code**, each element with its `file:line`, by whoever does the final review (in hybrid, the cold reviewer), and put in `delivery-summary.md` under "As built". Every difference from the design's view is marked and reported as a risk. The `delivered` gate fails on a `V-n` that the summary does not name. A view is a model of the code, not proof that it works.

## Risks: report in the middle, review at the end

A run without questions must not also be a run without warnings. In every mode, the moment any hat or subagent meets one of the cases below, the coordinator does three things and then goes on working:

1. Logs `[<STORY>] RISK RK-n: <what>; evidence: <file, ID or command>; done: <what the run did about it>` in `handoff-log.md` (`RK-n` counts up per story and is never reused; one risk per line, so two findings are two `RK-n`).
2. Says it to the human in chat at once, in two lines at most: the risk, what the run did, and what the human can say to change it ("stop", "revert DEC-2", "run it hybrid"). Not saved up for the summary: send the chat line in the same step as the log line, before the next piece of work, also when it seems minor or only about this environment. At `DELIVERED`, compare the `RK-n` in the log with what you said in chat and say any missing one before the Gate 2 question.
3. The architect lists it under "Risks reported" in `delivery-summary.md`; the `delivered` gate fails on an `RK-n` that is logged but not listed.

A risk is reported, not asked: only the never-shifted list and `BLOCKED` stop work, and they stop only what they block. Report when:

- the confirmed sample has a slip or contradicts itself;
- something on the never-shifted list is needed (report, then ask for that one thing);
- the story is risky (S4 security, S7 irreversible data, money), and again if it runs `solo` anyway; in hands-off the suggested `hybrid` is taken without asking;
- the worth-it gate said Marginal or Avoid, or the request check flagged an unusual idea or a violation;
- a decision was shifted right without a clear majority of sources, with unverified sources, or changes runtime behavior with no measurement;
- a test that existed before the story was edited, deleted or skipped, or a case was skipped or waived;
- a gate script failed twice on the same line, a bug went to its second fix round, or the story needed a third test run;
- a review finding rated High or above, an `unproven` finding, or a finding that did not reproduce;
- the work grew: a `PC-n` that changes `requirements.md` or `design.md` after `GO`, or files changed that the design does not name;
- the built result differs from the sample, or a view drawn from the final code differs from the design's view;
- another active run overlaps, a rebase conflicted, or the tests failed after the rebase;
- an `NFR-n` target was missed or could not be measured, a planned check could not be run in this environment, or CI is red.

Anything else a role would want the human to know before the end is a risk too; when unsure, report it.

## Knowledge base (learn once, reuse until it expires)

Research is the expensive part of a story: web docs, standards, version notes, how this codebase does things. Each agent writes down what it learned so the next story doesn't pay for it again.

- **Where**: `knowledge_dir` from the config (default `<tasks_dir>/knowledge/`, always inside the docs repo): `INDEX.md` (from `templates/knowledge-index.md`) and one file per entry (`templates/knowledge-entry.md`). It is committed **in the docs repo** with the story's change at wrap-up, and the next story, branched from the merged default branch, starts with it. It must not be gitignored.
- **Before researching** (any role, any question): read `INDEX.md` and list `knowledge_dir` for entries added in this story. An entry that is `active`, whose `expires` is today or later, whose `applies_to` matches (same major versions, same repo) and whose "Recheck when" hasn't happened is the answer: cite `K:<slug>` where you use it (design, DEC, plan step, test case) and skip the research. Otherwise research as usual; an expired entry is only a lead.
- **After researching**: write or renew the entry. New: `<slug>.md` with `learned` today and `expires` = today + `knowledge_ttl` (default **3 months**), shorter when the subject moves faster (prices, preview APIs), with the reason. Renewed: re-check the sources, update the answer if it changed, set `learned` to today (overwrite the old date) and a new `expires`, and add a `renewed` line noting the previous `learned` date; if the answer is now different, write a new entry and mark the old one `superseded by K:<new>`. Then log one line: `[<STORY>] LEARNED K:<slug> <new|renewed|superseded> <question>`.
- **What is worth an entry**: an answer that took real research and will likely be asked again (library behavior at a version, a standard's requirement, a vendor limit, a project convention found by reading code, an operational fact about an environment). Not story-specific details, opinions without a source, secrets or customer data.
- **Ownership**: the agent that creates or renews an entry in this story is its only writer for this story; anyone else with a correction logs a `QUESTION` for that agent. The architect is the only writer of `INDEX.md`: it adds or updates rows on `LEARNED`, marks rows `expired` when it sees the date passed, and at delivery adds the story's row (one-line summary, decisions, knowledge used/added, link to `delivery-summary.md`).
- **Shift-right decisions** reuse knowledge the same way: the research behind a `SHIFTED-RIGHT` choice becomes an entry, and `decisions.md` cites it.


## Project docs (read first, write after)

Story documents (`<tasks_dir>/<STORY>/`, `knowledge_dir`) live only in the docs repo, never in a code repo. Beyond them, each role keeps living project docs in the docs repo (coder: codebase; architect: architecture; analyst: business; tester: testing; devops: ops), listed in `docs_index`. Before exploring code or researching, every role reads the index and the pages for its area and checks their `verified:` stamps; after acceptance, at `WRAP-UP`, each role updates the pages for what the story changed. Full protocol, stamps and migration of an old in-repo `.tasks/`: `references/project-docs.md`.

## The state machine

```
ANALYSIS ─► DESIGN ─► [GATE 1: human approves requirements, design, DEC-n] ─► PREP ─► CODING ─► TESTING ⇄ FIXING
 analyst    architect    (BA + OPS feedback folded in)              impl plan ✓ + test plan ✓        │
                                                                                                  ▼
 [GATE 3: DEPLOY-GO per env] ◄─ [GATE 2: commit, then human reviews and merges] ◄─ DELIVERY ◄─ RELEASE-PREP ◄─ ACCEPTANCE + ARCH REVIEW
          │
          ▼
 DEPLOY (devops) ─► DEPLOYED (done) or ROLLED-BACK (back to FIXING or human)
 Any state ─ the human says something ─► "When the human speaks mid-run" (above) ─► back into the state it belongs to
 Any state ─ QUESTION / PLAN-GAP / CHANGE-REQUEST ─► architect (PC-n) ;  any state ─ BLOCKED / DECISION ─► human
```

| State | Owner | Enters on | Leaves with |
|---|---|---|---|
| ANALYSIS | analyst (architect when skipped) | `scope.md` confirmed (architect explores code, devops reads infra meanwhile, if started) | `REQUIREMENTS-READY` |
| DESIGN | architect | REQUIREMENTS-READY | `DESIGN-READY` after `BA-FEEDBACK` + `OPS-FEEDBACK` are folded in |
| Gate 1 | human | DESIGN-READY `gate: approval` | `GO` (skipped when `plan_approval: auto` and no open DEC, or when `shift_right: enabled`) |
| PREP | coder + tester, in parallel | GO | coder: `IMPL-PLAN-READY` → architect `DESIGN-OK`; tester: `TEST-PLAN-READY` (coder-owned cases listed in the plan) + analyst `BA-FEEDBACK` ok |
| CODING | coder | both PREP checks done | `CODE-READY` |
| TESTING | tester | CODE-READY / FIXED-RETEST | `ALL-PASSED` or `TEST-FAILED` |
| FIXING | coder | TEST-FAILED / DESIGN-CHANGE / REJECTED item / Gate 2 change (`PC-n`) | `FIXED-RETEST` |
| ACCEPTANCE + ARCH REVIEW | analyst; architect | ALL-PASSED | `ACCEPTED` (or `REJECTED` → bugs/PC); `DESIGN-OK final` (or `DESIGN-CHANGE` → FIXING) |
| RELEASE-PREP | devops | ACCEPTED | `RELEASE-READY` |
| DELIVERY | architect | ACCEPTED + DESIGN-OK final + RELEASE-READY | `DELIVERED` (knowledge index updated with this story's row) |
| WRAP-UP | all started roles | DELIVERED | `WRAPPED` logged per role: pending docs and logs written |
| COMMIT | coordinator | `DELIVERED` + all `WRAPPED` | `run-log.md` written, change committed on the story branches |
| Gate 2 | human | COMMIT | PRs open, CI green, human answers "merge?" |
| Gate 3 + DEPLOY | human; devops | `DEPLOY-GO <env>`, one per environment | `DEPLOYED <env>` / `ROLLED-BACK <env>` |

**Scoped runs.** The states above apply to the roles in `scope.md`; a skipped role's states collapse into its replacement:

- No analyst: the architect writes `requirements.md` (technical ACs, `BR-n` only for rules already in the code or docs) in ANALYSIS and logs `REQUIREMENTS-READY`; no `BA-FEEDBACK`; ACCEPTANCE is the architect's review: `DESIGN-OK final` stands as `ACCEPTED`.
- No tester: no `TEST-PLAN-READY`; PREP is the coder's plan only; the coder runs the checks the design lists and records results in `coder-log.md`; `CODE-READY` goes to the architect, who reviews and moves to RELEASE-PREP or DELIVERY; no `ALL-PASSED`.
- No devops: no `OPS-FEEDBACK`, RELEASE-PREP or `RELEASE-READY`; the architect notes "no release impact: <reason>" in `delivery-summary.md`, and Gate 3 never runs.
- Messages cc'd to a missing role are dropped, and the Definition of Done below applies only to the artifacts that exist.

**Deployment switch.** The config's `deployment` is `disabled` by default: DevOps reviews operability, runs the release checks and writes `release-plan.md`, and the workflow ends at Gate 2. Gate 3 and DEPLOY run only when the config says `deployment: enabled`.

**Done** (Definition of Done, mirrors constitution; items owned by a skipped role are replaced as in Scoped runs): every AC/BR accepted by the analyst (or the architect when skipped); every non-struck `T-n` PASS or waived by the human; no open `BUG-n`; NFR targets measured; architecture review OK; new research recorded as knowledge entries and the story's row added to the knowledge index; coder self-checks green on final code; release plan ready; project docs updated by every started role (index current, stamps set); no story file in a code repo; delivery summary written; `run-log.md` written, the change committed on the story branches, Gate 2 answered and all agents closed. With deployment disabled the story ends there. With it enabled, the story is **shipped** when DevOps reports `DEPLOYED production` (or the human stops at a lower environment).

**Wrap-up.** The run ends with docs, log and commit, in that order. On `DELIVERED` each started role updates the project docs it owns (see above) and saves its logs, then logs `WRAPPED` with the pages touched. The coordinator writes `run-log.md` (`templates/run-log.md`), commits by repo without asking (code repos: code only; docs repo: story folder, knowledge, project docs and the index; code first so doc stamps carry real hashes) on the story branches (agents never commit; then shows the diff and, on the human's yes, pushes the story branches and opens a PR per repo (docs PR last, linking the code PRs), waits for CI and reports it; only when CI is green and the human says merge, merges the PRs on the remote, fast-forwards the local default branch and removes the worktree and branch, per `parallel-runs.md` §5; a red CI run goes through "Changes at Gate 2"; the default branch is never pushed directly; tag and deploy stay separate human asks). A role asked to wrap up does only that; new work after the commit happens only if the human asks for changes at Gate 2 (below). Ask for `WRAPPED` only from roles that own docs the story changed.

**Changes at Gate 2.** When the human asks for changes instead of a merge, or CI fails on a pull request, the story goes back into the loop; nothing is committed on the old acceptance.

1. Record the request verbatim in `run-log.md`. The architect logs it as a `PC-n` and the owners update `requirements.md` or `design.md` if it changes what was agreed. Work beyond the story's scope is a new story, on the human's OK.
2. Coder (FIXING): implement, self-checks, then `FIXED-RETEST` naming the `PC-n` and the regression cases.
3. Tester: a new `RUN-n` of the changed cases plus the regression set of every area touched, then `ALL-PASSED` (`all-passed` gate). With no tester, the coder runs the design's checks and logs them.
4. Analyst acceptance of the affected `AC/BR` (`ACCEPTED`) and architect final review of the new diff (`DESIGN-OK final`); devops re-checks the release plan and logs `RELEASE-READY` if it is in scope. In hybrid these are the tester and reviewer subagents, resumed (or spawned fresh) for the changed parts.
5. Architect updates `delivery-summary.md` and logs `DELIVERED`; the roles whose docs the change touched update them and log `WRAPPED`; the coordinator appends to `run-log.md`, runs the `commit` gate, adds new commits (never amend) and asks Gate 2 again.

`check_gate.py delivered` and `commit` enforce this: an `ALL-PASSED`, `ACCEPTED` or `DESIGN-OK final` logged before the new `FIXED-RETEST` doesn't count. These runs count toward `max_test_runs`.

**Stops early** with `BLOCKED` when a loop limit is hit, an unanswered `DEC-n` blocks all remaining work, the environment can't be fixed by the agents, or a deploy is rolled back twice.
