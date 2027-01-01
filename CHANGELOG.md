# Changelog

All notable changes to this repo. Versions follow `version` in `plugins/*/.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`; newest first.

## 0.39.0 – 2026-12-31

- **The tester replays before it uses AI.** With `e2e_dir` set in the config, a regression browser case that passed by hand is saved as a script and later runs replay it from the shell. The AI looks only at what broke.
- **It repairs actions, never checks.** A wrong result is a bug. A changed label, missing control or extra step that the story does not explain is a bug too. Only the broken action may be repaired, and each repair is listed in `test-report.md` for review. Why: a [case study of autonomous test repair](https://arxiv.org/abs/2605.01471) found repairs that passed by weakening a check or deleting a test.
- Saved scripts match labels exactly. Found in a trial on a real app: a renamed button still passed, because Playwright matches part of a name by default.
- With `e2e_dir: none` nothing changes.

## 0.38.1 – 2026-12-30

- The one-hat check no longer refuses a role that was named in the same message as its work. The session transcript is written about 0.1 seconds late, so before refusing, `hooks/plan_first.py` now waits (2 seconds at most) until its own call is in it and checks again. A role that was not named is still refused.

## 0.38.0 – 2026-12-30

From a solo run (FR-029-S8) that was started with a detailed brief, wrote code before any plan, then wrote five planning documents in one command that claimed a review.
Likely cause: since 0.35.1 hands-off is the default, so the questions that used to stop a run before code are gone, and no script had taken their place.

- **No code before the plan.** New gate `check_gate.py plan-ready`: it fails when a planning file or the log line of a required role is missing, or when code changed before the last planning line. `code-ready` repeats these checks.
- New hook `hooks/plan_first.py`: until that gate passes, Edit and Write on code are refused, naming the missing step. Code changed through Bash is found with git right after the command, and Claude is told to set it aside. The sample, a prototype and documents stay free.
- **One hat at a time.** The same hook refuses a call that does two roles' work (for example the coder's plan and the architect's review of it), or work of a role that was not named in chat with its file read. Added after a test run passed `plan-ready` with five planning steps in one command.
- **Late planning is reported, not recorded as reviewed.** Code that is kept needs a `RISK RK-n: code before plan` line, which the `delivered` gate then requires in the delivery summary.
- A brief from another session never replaces the hats; it is input for the analyst and the architect.
- Runs already open when you update: run `plan-ready` once. If their log lacks a planning line, add it and log the risk.
- New eval `detailed-brief-does-not-replace-the-hats`. Run once each on 2026-12-30: the brief, a full hands-off story and a full hybrid story kept the order, one role per call; 0.37.0 wrote plan and code in one command.

## 0.37.1 – 2026-12-30

Gaps the test runs on 0.36.0 showed:

- A slip or contradiction in the confirmed sample is told to you: asked when it changes what gets built, otherwise reported as a risk. Before you see a sample, its examples are checked against each other.
- Anything you could see in the result counts as yours to decide, also a detail the sample's examples don't show; when in doubt the run asks, several questions together.
- Every risk is said in chat when it is logged. Gaps visible at the start (no pull requests, no CI, a blocked site) are reported at the start.
- A project without pull requests: "keep" means you merge, and the run gives you the exact commands. It still never merges into or pushes `main`/`master` itself.

## 0.37.0 – 2026-12-29

- **A deliver-story run stays in force until it is finished.** Before, a message in the middle ("change the prototype", "this doesn't work") was often handled as a separate request and the workflow was forgotten. Now starting the skill opens the run, a new hook (`hooks/workflow_reminder.py`) ties every later message to it, and Claude marks the run finished when it is closed or dropped, or when you say to leave the workflow.
- New section "When the human speaks mid-run" in `run-rules.md`: where a sample change, a bug, another way to build it, or work outside the story goes.
- **You see every decision the run took, at the end.** In `lottery-checker` LC-11 the owner asked to "train AI on that"; the run decided to train no model, wrote it in `decisions.md`, and the pull request only named that file. The owner on 2026-12-29: "ask to me to review open decision at the end. Or at least record in to report then I can review." Now:
  - The decisions are listed in chat and in the pull request text, one plain line each, not as a link. The `delivered` gate fails on a decision the delivery summary doesn't name.
  - A decision against your own words is marked so, reported at once and shown first.
  - What the run picks to meet your answer (which model, library or service) is recorded as its decision, not as yours.
  - Decisions you have not reviewed go to the backlog.

## 0.36.0 – 2026-12-29

- **You approve what is built; the run decides how.** The owner on 2026-12-29: "the AI would never decide any change related to the prototype and require approval from me for requirement (shift left for sampling and shift right for implement)". This replaces "the sample is shown, not asked" from 0.35.1:
  - Nothing is built until you confirm the pretend sample (confirm, again or drop). The open questions about what you would get are choices in it, so one approval settles them. The `code-ready` gate fails on a sample that is only shown.
  - After that only you change the sample or the requirements. A role that needs a change asks you and goes on with what the question doesn't block.
  - A bug fix or other change without a sample adds nothing to the story without asking.
- How it is built is still decided without questions and reviewed once, at the end.
- New eval `change-to-approved-sample-is-the-humans`.

## 0.35.1 – 2026-12-29

From a run that stopped twice for the owner (LC-9, `lottery-checker`), who wants to review once, at the end.

- **Hands-off is now the default** (`shift_right: enabled`, also when the config doesn't mention it). The owner on 2026-12-29: "We decide we enable we enable the shift right." "As default." `shift_right: disabled` turns it off; a project whose config already says `disabled` stays off until that line is changed. Known risks: a wrong choice is seen only at the end and can cost a redo. Merge, deploy, money, access, irreversible data and security still wait for the human.
- **The pretend sample is shown, not asked.** The run shows it with the worth-it score and goes on; you can still say stop or what to change. It stays the yardstick for tests, and the `code-ready` gate now covers a shown sample too. The owner on 2026-12-29: "No, no asking questions. Just review at the end. I am doing shift right." Known risk: a wrong idea of the result may be built in full before it is caught.
- **Pushing a story branch is never asked,** also when the config doesn't say whether pushing deploys: the run then checks the CI files and asks only if that push would deploy. The owner on 2026-12-29: "I allow you to push into the branch and don't ask me for push the code into the branch." Merging into `main`/`master` always waits for the human. Known risk: code is on the remote before a human has looked at it.
- A choice the story reserves for the human ("the owner decides from the numbers") moves to the final question, with the numbers and keep or revert.
- A question that a recorded decision already answers is not asked again, in any mode.
- Questions use plain words and say what each answer changes for the human.
- A session that starts a run for the human passes on only what the human said about the mode, and adds no "ask the owner" of its own.
- New eval `hands-off-reserved-choice-waits-for-the-end`.

## 0.35.0 – 2026-12-29

From a research pass on working with coding agents (sources added to `deliver-story/references/sources.md`).

- deliver-story has a hands-off run: `/deliver-story <story> hands-off` (or `shift_right: enabled`). It asks about what before anything is built and decides the how alone:
  - **Sample first.** You try a pretend sample (worked examples, and a screen with made-up data when the story has one) next to the worth-it score, and say confirm, again or drop. The score is advice; the run never drops a story by itself. The confirmed sample is the yardstick: requirements are written from it and the `code-ready` gate needs a test case for every `SMP-n`. Bug fixes and changes you could not see in a sample skip it.
  - **Then no questions.** Every risk met is logged as `RISK RK-n` (one risk per line), said in chat when it is found, and listed in the delivery summary; the `delivered` gate fails on a logged risk that the summary leaves out.
  - **One decision at the end.** When the config says `deploy on push? no`, the run pushes the story branches, opens the pull requests and waits for CI without asking, then asks once: keep (merge), change (it first says what the run has cost) or drop. Known risk, accepted by the owner on 2026-12-29 ("Option B"): story branches reach the remote before a human has looked at them; when pushing deploys, or the config does not say, the push still asks. Merge, tag, deploy, credentials, money, irreversible data and security still wait for the human.
- You review the idea, not the code: the architect picks the few views that carry a story's idea (`V-n` in `design.md`, no fixed list), and at the final review they are drawn again from the final code with `file:line` under "As built" in the delivery summary, differences marked and reported as risks. The `delivered` gate fails on a view the summary leaves out.
- New skill `dev-workflow:front-desk`: one session you talk to while your other Claude Code sessions do the work. It shows which sessions wait for you and switches you to the one a piece of work lives in, where you talk directly; the keyword "front desk" in any session brings you back. Tested on 2026-12-29: finding the right session works, and the keyword in a working session returned the front desk's link. Two things do not work and the skill says so: a session cannot move your screen or a voice call to another session (the app refused), and passing your words to a session through the front desk fails, because the session holds back anything that arrives through another session, even a one-line file edit, until you confirm it there. So the switch is one click on a link.
- A third round ran five older tests and one full hands-off run (sample confirmed, built, tested, pushed, one decision at the end) with the new skill: 34 of 39 checks, the full run 8 of 8. None of the five misses is in the new steps: the test project's `npm test` was broken on Node 22 (fixed: `node --test`), two checks cannot be judged without a transcript or are worded more strictly than the skill's own log format, and one run correctly left an irreversible deletion to the human, which keeps the `delivered` gate closed.
- The owner's principles behind hands-off, in the owner's words, are in `deliver-story/references/principles.md`; the README has the workflow as one diagram.
- Three test cases for hands-off (`evals/hands-off-*`), run with the new and the previous skill: new 16 of 16 checks, previous 4 of 16 (one run each, so a signal, not a measurement). The runs led to three fixes: the final question carries the decisions and risks it asks about, the sample lists the choices it made that the story does not state, and showing the sample is logged (`SAMPLE-SHOWN`).
- The `all-passed` gate was passing a story whose planned cases never ran. It now needs a result for every case of the testing plan, takes each case's latest result across runs (a failed case that was never retested fails), and needs a reason for a skipped or waived case. The `code-ready` gate needs a case for every `AC-n` and `BR-n`.
- The coder may not edit, delete or skip an existing test to make it pass; a changed one is listed in `coder-log.md` and the reviewer compares that list with the diff.
- A review finding is reproduced before it is fixed; one that does not reproduce is recorded, not fixed.
- Tests run again after the final rebase when it brought new commits. The overlap check for parallel stories also looks at shared interfaces, not only shared files.
- `run-log.md` counts what the hybrid subagents found and their false alarms, to judge the extra tokens.
- New eval `hands-off-reports-risk-and-goes-on`.

## 0.34.0 – 2026-12-25

- `check-architecture` has a fixed part (at least 60% of the effort) and a short research part (at most three questions, two pages each). The fixed part is 88 criteria in `deliver-story/references/standards.md`, each with a fixed severity and links to the published pages (OWASP, AWS Well-Architected, Google, Microsoft, Zalando, PostgreSQL, GitLab, OpenSSF, SLSA, Kubernetes, twelve-factor, WCAG).
- Severities come from the publishers' own ratings, with a link to the deciding page. Rows no publisher rates say so.
- Light by design: `check_review.py list` prints the criteria without links, the review holds one short row for each, and `build` adds severities and links, puts gaps first and counts them. A repeat scan checks only what changed.
- Every row of the anti-pattern catalogue has a criterion (except AP-ST-12, our own optional rule).
- The references expire after three months; a later review says so. Refreshing them is a separate task.
- Waivers: `<tasks_dir>/architecture-waivers.md` records gaps the human accepts, with the risk, their words and an expiry. Reviews show them as `waived` until they expire.
- Fixes follow `assess-change`: the smallest change that closes the gap today.
- The deliver-story architect and the hybrid reviewer use the same criteria. For risky stories only (security, irreversible data, money) the architect does a short research step first, at most three questions.

## 0.33.2 – 2026-12-25

- This repository and the octozoa repository moved to the `lpllabs` organization. Links and the install command (`/plugin marketplace add lpllabs/ai-harness`) are updated; the old address still redirects.

## 0.33.1 – 2026-12-25

- The Octozoa research moved to its own repository, https://github.com/lpllabs/octozoa: `research/` is removed from this repo. Entries below that name `research/octozoa/` describe where it used to be.
- The trial 3 app that the two `octozoa` evals build from is kept as a fixture in `skills/octozoa/evals/files/living-core-app/`.

## 0.33.0 – 2026-12-25

- New experimental skill `dev-workflow:octozoa`: delivers a story in an app built in Octozoa, a Living Core architecture (a small core with replaceable blocks). The story becomes a new block for a named slot, passes the gate, and is switched in with the old block kept as the way back; a broken block is frozen and replaced, not patched. Rules in `skills/octozoa/references/living-core.md`. Each run adds a row to `living-core-log.md` so stories can be compared. `deliver-story` is unchanged.
- New folder `research/octozoa/`: the draft paper on the Living Core architecture, four research reports and the source of three trial apps.
- The guard that blocks pushes to `main`/`master` also applies after `octozoa` has run.
- `octozoa` has `disable-model-invocation: true`: only the typed command starts it, so a request to deliver a story can only ever start `deliver-story`.
- `octozoa` after a skill-creator audit with two test runs: its own working rules in place of the borrowed deliver-story ones; a section for a project that has a core but no notes or gate command; the switch is a change to the slot list only; a counting rule for "files changed outside the block"; slot tests are committed before the block; a general "just get it done" is not a yes to a core change; a stopped run still adds a log row. Two evals: `fits-existing-slot`, `stops-on-core-change`.
- Trial 3 has block tests: a block may state what it shows (`keeps`), must pass its own, and a replacement grown for a frozen block must pass the frozen block's.
- Trial 3 has slot tests (`engine/slots.js`): the gate also checks what the report slot shows, so a block that draws without failing but writes a wrong result is refused.
- Trial 3 in `research/octozoa/` has an AI sub-core behind a brain slot: asked by the core, it grows a replacement for a frozen block; the gate decides and the owner chooses.

## 0.32.0 – 2026-12-24

- New experimental option in deliver-story, off by default: `replaceable_parts: on` in the config, or `/deliver-story <story> parts` / `no-parts` for one run. When on, each new feature is built as a replaceable part (`references/replaceable-parts.md`): one folder, one entry with contract tests, few listed wiring points, one flag that is off by default. Bug fixes, refactors and things the whole app depends on are exempt (`None: <why>` in `design.md`).
- New script `remove_part.py`: takes a part out of a temporary copy and fails if other code still names it or the build or tests break. The `code-ready` gate needs a logged pass for every part in the design.
- `run-log.md` has a "Parts experiment" line, filled with the option on and off, to compare stories.
- New anti-pattern AP-ST-12 (only with the option on); "Parts" tables in the design and delivery-summary templates; two evals (`feature-is-a-removable-part`, `small-fix-is-not-made-a-part`).

## 0.31.0 – 2026-12-24

- Evidence-based pushback in all three CLIs (a `UserPromptSubmit` hook in Claude Code, `harness/AGENTS.md` for Codex and Gemini): check doubtful requests, object only with facts and sources, and follow a disputed approach only once you answered the objection and confirmed its drawback, with the risk written down.
- Request check: keeping a flagged idea now also needs a confirmed drawback, recorded as `Accepted risk` in the `DEC-n`. New define-story eval `records-accepted-risk`.

## 0.30.0 – 2026-12-21

- New skill `dev-workflow:handoff`: saves or resumes the branch's working state in `.handoff/<branch>.md` in the repo (goal, done, in progress, next, decisions, open questions, links), so another provider or a later session continues without the chat history.
- Claude: a `SessionStart` hook points the session to the branch's handoff note when there is one. Codex and Gemini: the same rule in `harness/AGENTS.md` (re-run `harness/sync.py`).
- The notice warns when the same note is already on `main`, `master` or the remote's default branch (probably a leftover from an earlier, merged branch of that name). Notes must be deleted before merging.
- The define-story/check-architecture guard allows writing `.handoff/` notes; deliver-story's "repos clean" and release's "clean tree" checks ignore an untracked note, and deliver-story removes the note before pushing the story branch.

## 0.29.2 – 2026-12-21

- `ai web` works on phones: it serves ttyd's page with a mobile viewport (fetched once per ttyd version and cached in `~/.cache/ai-harness/`), uses ttyd's DOM renderer (the WebGL one drew blank panes at a phone's pixel ratio), and clears the tmux status bar's right side so the tabs fit on a narrow screen.
- New `ai` sessions open on the first CLI tab.

## 0.29.1 – 2026-12-21

- README and `ai web` say ttyd 1.7 or later is needed (Ubuntu 22.04's package is too old).
- "One-time password" reworded: the password lasts until `ai web` stops and is new on every start.
- `author` added to both plugins.

## 0.29.0 – 2026-12-21

- Repo renamed to `ai-harness` (marketplace name `ai-harness`). Reinstall: uninstall `my-claude-plugin`, then install `dev-workflow@ai-harness` and `learning@ai-harness`.
- Split into two plugins under `plugins/`: `dev-workflow` (assess-change, deliver-story, define-story, check-architecture, release, agents, hooks) and `learning` (the three study skills). Skills are now `/dev-workflow:<skill>` and `/learning:<skill>`; hybrid subagents are `dev-workflow:<role>`.
- `ai web` serves the provider switcher in the browser through ttyd: localhost only, other websites rejected (`-O`), and a password printed at start, new on every start (readable by other users of the same machine, so for single-user machines). Works when started inside tmux. tmux tabs are clickable.
- `harness/sync.py` reads skills from both plugins, and updates the rules file and skill links that 0.28.0 wrote.
- The concise-answers hook ships in `dev-workflow` only; installing just `learning` doesn't include it.
- `.gitignore` ignores `__pycache__/`.

## 0.28.0 – 2026-12-21

- `harness/sync.py` shares the skills with Codex CLI and Gemini CLI through `~/.agents/skills/`, and writes shared rules (`harness/AGENTS.md`) to their global rules files. It never overwrites files it did not create; self-test `harness/test_sync.py`.
- `harness/ai` opens one tmux session per project with a window each for `claude`, `codex` and `gemini`.

## 0.27.0 – 2026-12-20

Stable baseline before the multi-provider (Claude / Codex / Gemini) harness work.

- The deliver-story tester checks by curl where it can, reads pages as text and acts by `ref`, and takes screenshots only for visual checks, failure proof or a final evidence image. Each run reports `Screenshots taken: n (why)`.
- `marketplace.json` version matches `plugin.json`.
- Added this changelog.

## 0.26.0 – 2026-12-20

- Gate 2 no longer merges locally or pushes `main`/`master`: it pushes story branches, opens PRs (docs PR last), waits for CI and merges on the remote only when CI is green and you say merge.
- The guard hook blocks pushes to `main`/`master` and `gh pr merge --auto` once deliver-story has run.

## 0.25.1 – 2026-12-20

- The define-story / check-architecture guard lasts only for the turn the skill runs in; any new message lifts it.
- Read-only git (`status`, `log`, `diff`, `show`, `rev-parse`, `branch --show-current`) is never blocked.

## 0.25.0 – 2026-12-19

- define-story stops at the story and hands off to `/deliver-story`.
- `PreToolUse` guard hook (`hooks/no_build_guard.py`) blocks building while define-story or check-architecture runs.

## 0.24.0 – 2026-12-19

- `check_gate.py` also checks test runs, acceptance, final review and wrap-up, and runs a `commit` gate before every commit.
- Hybrid writes the test plan before any code; changes asked for at Gate 2 go back through fix, retest and review.

## 0.23.0 – 2026-12-18

- The request check stops on violations and treats a dictated how (library, algorithm, schema) as a suggestion the architect researches.

## 0.22.0 – 2026-12-18

- Common-approach check before building.

## 0.21.0 – 2026-12-17

- Anti-pattern catalogue (`references/anti-patterns.md`) for the architect, reviews and coder.

## 0.20.0 – 2026-12-16

- deliver-story commits final changes on story branches without asking; Gate 2 asks only to merge.

## 0.19.0 – 0.19.3 – 2026-12-15

- Gate 2 asks "commit and merge?" once, then merges, removes the worktree and deletes the story branch.
- Wrap-up always updates the backlog, even when the analyst is skipped.
- deliver-story can be started by a session on the user's request, so stories can run in parallel.
- A worktree is created for the docs repo too, before any story file is written.

## 0.18.0 – 2026-12-15

- Parallel stories: per-run worktrees, own ports and data, shared docs rebased at wrap-up (from 0.17.6).

## 0.17.0 – 0.17.7 – 2026-12-15

- Worth-it gate (assess-change) and suggested run mode in deliver-story.
- Audit fixes: short agent descriptions, log-line type table, `team-rules` renamed to `run-rules`, no AskUserQuestion on subagent roles.
- The coder looks up version-specific facts and records knowledge entries.
- Shift-right works in solo and hybrid: no questions, the analyst or architect decides and records `SHIFTED-RIGHT`.
- Hybrid finds failure modes early (edge-cases checklist, break-it pass) and runs tester and reviewer in parallel.
- Same-story run lock (0.17.7) was reverted.

## 0.16.0 – 2026-12-15

- Added hybrid mode (independent tester and cold reviewer as subagents); removed team and agents modes.

## 0.12.0 – 0.15.0 – 2026-12-15

- deliver-story defaults to, then only supports, solo mode to cut token use; quiet messaging and a context ceiling.
- `score.py` error handling and test.
- Mechanical gate check script; token usage recorded in the run log.

## 0.11.0 – 2026-12-15

- Lazy-first ladder (adapted from ponytail) for the coder and architect.

## 0.10.0 – 2026-12-14

- On-demand role skills: define-story, check-architecture, release.
- Wrap-up step (docs, run log, commit, close agents); story docs live in the docs repo and roles keep living project docs.

## 0.9.0 – 2026-12-14

- Solo mode: one session plays every role in turn.

## 0.8.0 – 0.8.1 – 2026-12-13

- deliver-story assesses each story into `scope.md` and starts only the roles it needs; `ROLE-REQUEST` adds one later.

## 0.4.0 – 0.7.0 – 2026-12-13

- Five-agent deliver-story workflow (analyst, architect, coder, tester, devops) with evals.
- Shift-right decision mode (off by default), deployment off by default, manual invocation only.
- Knowledge base with expiring entries and a story index.
- assess-change skill (from software-change-assessment).

## 0.2.0 – 2026-12-06

- `UserPromptSubmit` hook asking for concise answers.

## 0.1.x – 2026-11-20 to 2026-12-05

- First export: learning-roadmap-revision, learning-session-agenda-planning and study-quiz-and-next-steps skills.
