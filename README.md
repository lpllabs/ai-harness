# ai-harness

One set of AI skills and rules for Claude Code, Codex CLI and Gemini CLI, plus a launcher to switch between them in the terminal or the browser. Each CLI keeps its own full harness and runs on your own subscription.

Skills, agents and scripts exported from [ai-self-learning](https://github.com/longlephucwork/ai-self-learning): tasks this user's Claude Code learned from their own repeated work and approved, then exported for sharing. No session data or test fixtures are included.

## Contents

| Folder | What | Used by |
|---|---|---|
| `plugins/dev-workflow/` | Skills assess-change (from [software-change-assessment](https://github.com/longlephucwork/software-change-assessment)), deliver-story, front-desk (a switchboard between your sessions), octozoa (experimental), define-story, check-architecture, release, handoff; agents business-analyst (Sonnet), architect (Opus, lead), coder (Sonnet), tester (Sonnet), devops (Sonnet); hooks | Claude Code plugin; skills also in Codex and Gemini |
| `plugins/learning/` | Skills learning-roadmap-revision, learning-session-agenda-planning, study-quiz-and-next-steps | Claude Code plugin; skills also in Codex and Gemini |
| `harness/` | `sync.py` (shares skills and rules with Codex and Gemini), `AGENTS.md` (shared rules), `ai` (switch providers in tmux or the browser) | all three CLIs |
| [octozoa](https://github.com/lpllabs/octozoa) (separate repository) | The research behind the `octozoa` skill: the draft paper on Octozoa, a Living Core architecture, the research reports and three trial apps | reading; not installed |

Version 0.39.0. Since 0.39.0: when the config sets `e2e_dir`, the tester saves passed regression browser cases as scripts, replays them without AI, and repairs only an action that broke, never a check. Since 0.38.0: deliver-story can no longer code first and write the plan afterwards: code edits are stopped until every planning step is logged and the new `plan-ready` gate passes. Since 0.37.0: Once started, deliver-story stays in force until it is finished: what you say on the way (change the prototype, this is broken) goes through the workflow. At the end it lists every decision it took for you, first any that went against your own words. Since 0.36.0: You approve the pretend sample before anything is built, and only you can change it or the requirements. Since 0.35.1: deliver-story runs hands-off by default (`shift_right: disabled` in the config turns it off). Since 0.35.0: deliver-story has a hands-off run (`/dev-workflow:deliver-story <story> hands-off`): you try a pretend sample and confirm it before anything is built, then no questions on the way, every risk reported in chat when it is found, and one decision at the end (keep, change or drop) with pictures of what was built; its test gate now fails on a planned case that never ran. Since 0.34.0: check-architecture walks a fixed list of 88 criteria, each with a fixed severity and a link to its published page (`plugins/dev-workflow/skills/deliver-story/references/standards.md`), then researches what the list does not cover. Since 0.33.2: The repository moved to the `lpllabs` organization; the old address redirects. Since 0.33.1: The Octozoa research (paper, reports, trials) now lives in its own repository, [octozoa](https://github.com/lpllabs/octozoa). New experimental skill `/dev-workflow:octozoa <story>`: story delivery for apps built in **Octozoa**, a Living Core architecture: a small core with replaceable blocks. Each story becomes a new block for a named slot, passes a gate, and is switched in with the old block kept as the way back (`plugins/dev-workflow/skills/octozoa/`). Since 0.32.0: deliver-story has a new experimental option, off by default (`replaceable_parts: on` in the config, or `/deliver-story <story> parts`): build each new feature as a replaceable part, like a Lego brick: one folder, one entry, one off switch, and a check that proves the app still works without it (`plugins/dev-workflow/skills/deliver-story/references/replaceable-parts.md`). Since 0.31.0: Claude, Codex and Gemini push back on evidence, and record the risk when you confirm a drawback and go ahead. Since 0.30.0: Switch AI provider mid-work without losing your place: the handoff skill keeps the branch's state in `.handoff/<branch>.md` in the repo; see [Switch providers without losing your place](#switch-providers-without-losing-your-place). Since 0.29.0: the repo is now `ai-harness` with two plugins, `dev-workflow` and `learning`, installed separately; `ai web` opens the provider switcher in the browser. Since 0.28.0: The skills also run in Codex CLI and Gemini CLI (`harness/sync.py`), and `harness/ai` switches between Claude, Codex and Gemini in one tmux session; see [Use with Codex CLI and Gemini CLI](#use-with-codex-cli-and-gemini-cli). Since 0.27.0: the deliver-story tester spends far fewer tokens in the browser: it checks by curl where it can, reads pages as text (`read_page`/`find`/`get_page_text`) and acts by `ref`, batches steps, and takes screenshots only for visual checks, failure proof or a final evidence image (reduced `scale` or `zoom`); text is the default evidence and each run reports `Screenshots taken: n (why)`. Since 0.26.0: deliver-story's Gate 2 no longer merges locally or pushes `main`/`master`: it pushes the story branches, opens pull requests (docs PR last, linking the code PRs), waits for CI, and merges the PRs on the remote only when CI is green and you say merge (`references/parallel-runs.md` §5); the guard hook blocks pushes to `main`/`master` and `gh pr merge --auto` once deliver-story has run. Since 0.25.1: the define-story/check-architecture guard now lasts only for the turn the skill runs in: any new message from you, plain text or voice included, lifts it (no slash command needed), and read-only git (`status`, `log`, `diff`, `show`, `rev-parse`, `branch --show-current`) is never blocked. Since 0.25.0: define-story and check-architecture can no longer build what they define or review: a `PreToolUse` guard hook (`plugins/dev-workflow/hooks/no_build_guard.py`) blocks edits outside the story, requirements and tasks folders, git branch/commit/merge/push, and (for define-story) builds and tests, while one of them is the active skill; define-story stops after the story and hands off to `/deliver-story`. Since 0.24.0: The gate script (`check_gate.py`) now also checks test runs, acceptance, final review and wrap-up, and a `commit` gate runs before every commit; hybrid writes the test plan before any code; changes asked for at Gate 2 go back through fix, retest and review. Before building, deliver-story, define-story and check-architecture run a quick request check (`plugins/dev-workflow/skills/deliver-story/references/approach-check.md`): they stop on an unusual idea or one that breaks the constitution or standard architecture and build it only with your reason, and treat an exact how you dictate (library, algorithm, schema) as a suggestion the architect researches against other options. The architect, the review steps and the coder check an on-demand anti-pattern catalogue (`plugins/dev-workflow/skills/deliver-story/references/anti-patterns.md`, 62 rules read by trigger group). The coder and architect apply a lazy-first "smallest complete change" ladder adapted from [ponytail](https://github.com/DietrichGebert/ponytail) (MIT).

## Install

This repo is a Claude Code marketplace with two plugins; install the ones you want:

    /plugin marketplace add lpllabs/ai-harness
    /plugin install dev-workflow@ai-harness
    /plugin install learning@ai-harness

Coming from `my-claude-plugin`: once the GitHub repo is renamed to `ai-harness` (the commands above need the new name), remove the old plugin and its marketplace, then install the two above:

    /plugin uninstall my-claude-plugin@my-claude-plugin
    /plugin marketplace remove my-claude-plugin

Skills are now called as `/dev-workflow:<skill>` and `/learning:<skill>`.

Releases: a merge to `main` runs the tests and publishes the newest version in `CHANGELOG.md` as a GitHub release, if it has none yet (`.github/workflows/release.yml`).

For Codex CLI and Gemini CLI, see [Use with Codex CLI and Gemini CLI](#use-with-codex-cli-and-gemini-cli).

## Run one agent on demand

You don't need a full story run to use one role. These skills run a single role in your current session, talking to you directly (no coordinator, no other sessions), and write the same artifacts a story run would so `/deliver-story` can pick them up later:

| Skill | Role | Use it to | Output |
|---|---|---|---|
| `/dev-workflow:define-story <idea or id>` | business analyst | turn an idea or ticket into a story with business rules and Given/When/Then ACs | `requirements.md` |
| `/dev-workflow:check-architecture [scope] [focus]` | architect | check the application against 88 fixed criteria with fixed severities and links to the published standards, then research what they do not cover, and the project constitution | `architecture-review.md` |
| `/dev-workflow:release <version> [prepare\|deploy <env>]` | devops | verify and prepare a release, and deploy to PRD only on your explicit go per environment | `release-plan.md` |

`release` is manual only. It never deploys unless you ask for it, and each environment (production last, on its own) needs your go; credentials are never handled. Shared rules: `plugins/dev-workflow/skills/deliver-story/references/standalone.md`.

## Deliver a story with up to five agents

`/dev-workflow:deliver-story <story id>` (manual only: Claude never starts it on its own) runs one story from idea to a tested, accepted and deployed change. The session you run it in is the coordinator: it first assesses the change (story type and signals such as user-visible behavior, security, dependencies, config/infra, migrations) into a `scope.md` you confirm, then runs only the roles the story needs (architect and coder always; e.g. no business analyst for a technical story or vulnerability fix, no devops without release impact; a role can be added later). One session plays every role in turn (`solo`), with no extra sessions and no messaging (`/deliver-story <story> hybrid` adds an independent tester and a cold reviewer as two fresh subagents, for risky stories; about 1.5x the tokens):

- **Business analyst** turns the story into testable requirements (business rules, Given/When/Then acceptance criteria) and does the final business acceptance.
- **Architect** is the software architect and lead: chooses the approach (C4/UML, ADRs), sets measurable quality targets (performance, security, reliability, maintainability), owns the project constitution, reviews the coder's plan and code, and rules on every plan change.
- **Coder** plans and writes clean, tested code inside the design and constitution.
- **Tester** derives a risk-based test strategy and cases from the requirements, agrees with the coder which run as unit/API tests, and tests in the browser and with curl until everything passes; in the browser it reads pages as text (accessibility tree) and takes screenshots only for visual checks, failure proof or a final evidence image.
- **DevOps** reviews operability, prepares the release (checks, migrations, rollback) and, only when the config sets `deployment: enabled`, deploys each environment. Deployment is off by default.

The last step (wrap-up) has every agent write its pending docs and logs, writes a `run-log.md`, commits the whole story on the story branch once the changes are final, then asks you to review the diff, pushes the story branches and opens pull requests on your yes, waits for CI, and merges the PRs on the remote only when CI is green and you say merge; it never pushes `main`/`master` directly (deploy stays a separate ask), then closes all agents. Story documents live in the docs repo, never in a code repo, and each role updates living project docs there (coder: codebase; architect: architecture; analyst: business; tester: testing; devops: ops) that later stories read instead of rescanning the code.

### Scoping: which agents run

Before starting anyone, the coordinator assesses the change and writes `<tasks>/<STORY>/scope.md`: a profile (user-visible behavior, unclear behavior, UI/API change, security, dependency change, config/infra/CI, migration, behavior-must-stay-the-same) and a status per role, which you confirm in one question.

| Story type | Business analyst | Tester | DevOps |
|---|---|---|---|
| Feature | required | required | optional |
| Bug fix | optional (required if expected behavior is unclear) | required | optional |
| Technical (refactor, upgrade, performance) | skipped | required | optional |
| Vulnerability fix | skipped | required | required if a dependency or config changes |
| Infra/config | skipped | optional | required |

The architect and coder always run. DevOps becomes required when a dependency, config/infra/CI file or migration changes. When a role is skipped, its duty moves: the architect writes `requirements.md` as technical ACs and its final review counts as acceptance (no analyst); the coder runs the design's checks and logs them (no tester); the architect notes "no release impact" (no DevOps). If a skipped or optional role turns out to be needed, any agent sends `ROLE-REQUEST` to the architect, who logs a plan change and asks the coordinator to start it; roles are added, never dropped, mid-story. Set `scope: all` in the config to always run all five.

**Parallel stories.** Run several stories at once, one session per story. Each run works in its own git worktree per repo (`worktrees_dir`, default `.worktrees/<STORY>/<repo>`) on its story branch, uses its own port and data, and rebases the shared docs indexes at wrap-up, so runs never switch or edit each other's checkout. Rules: `plugins/dev-workflow/skills/deliver-story/references/parallel-runs.md`. Don't run the same story in two sessions at once. A session may start the other stories through the Skill tool when you ask it to.

**Hands-off (the default).** You conduct instead of answer. To be asked at every decision and gate, set `shift_right: disabled` in the project's config; `hands-off` after the story then turns it on for one run. The run first shows you a pretend sample of the result (worked examples, a screen with made-up data when there is one) with its worth-it advice, and builds nothing until you confirm it; only you can change that sample or the requirements afterwards. It asks nothing about how to build it, tells you in chat about every risk the moment it finds one (a risky story, an existing test that was changed, a decision without a clear majority, a second fix round, work that grew, a failed check) and goes on, and you review everything once at the end: the delivery summary lists the risks and the decisions to keep or revert, with the idea drawn from the final code so you review that and not the code. The pull requests are already open and CI has run (unless pushing deploys, which still asks), so you say keep, change or drop. It still stops for what only you may decide: credentials, money, irreversible data changes, weaker security. Detail: `shift_right: enabled` (the default) lets the architect settle open questions itself by research, choosing the option most sources recommend with the least effort; each is marked shifted right for your later review and can be reverted on request. With `shift_right: disabled`, decisions and the gates (design approval, merge, and deploy per environment when enabled) go to you; final changes are committed on the story branch, but nothing is merged, pushed or deployed without your OK.

The hands-off workflow as a model: you act in the orange steps, the run does the rest. Between the two green marks every message you send stays inside the workflow.

```mermaid
flowchart TB
  subgraph L["Shift left: you approve WHAT, before anything is built"]
    direction LR
    idea(["You: say the idea"]):::you --> begin(["START MARK<br/>workflow open"]):::mark --> advice["Is it worth it?<br/>advice with a score"]
    advice --> sample["Pretend sample<br/>a screen or worked examples"]
    sample --> try{{"You: try it"}}:::you
    try -- again --> sample
  end
  subgraph R["Shift right: the run decides HOW"]
    direction LR
    decide["Decide and model it<br/>inside the guardrails"] --> build["Build"]
    build --> check["Check<br/>tests, fresh eyes, guardrails"]
    check -- bugs --> build
    check --> hand["Hand over<br/>with the idea drawn from the code"]
  end
  try -- confirm --> decide
  subgraph M["Any time in between: you say something"]
    direction LR
    say{{"You: change this,<br/>this is broken"}}:::you --> route["Stay in the workflow<br/>find the current step,<br/>sort the message"]
  end
  route -- "other result: change the sample first" --> sample
  route -- bug --> build
  route -- build it another way --> decide
  route -- question --> answer["Answer, then go on<br/>from the same step"]
  try -- drop --> stop(["Nothing is built"])
  decide -- would change the sample or requirements --> try
  hand --> list["Decision list<br/>every choice the run made for you,<br/>first any against your own words"]:::list
  list --> review{{"You: review once<br/>result and decisions"}}:::you
  review -- keep --> merge(["Merge"])
  review -- change, or revert a decision --> decide
  review -- drop --> closed(["Pull requests closed"])
  merge --> finish(["END MARK<br/>workflow finished"]):::mark
  closed --> finish
  stop --> finish
  route -- leave the workflow --> finish
  decide -. risk .-> risks["Risk reports<br/>to read, not to answer"]:::risk
  build -. risk .-> risks
  check -. risk .-> risks
  classDef you fill:#ffd8a8,stroke:#e8590c,color:#1b2a41
  classDef mark fill:#b2f2bb,stroke:#2b8a3e,color:#1b2a41
  classDef list fill:#fff3bf,stroke:#e67700,color:#1b2a41
  classDef risk fill:#ffe3e3,stroke:#c0392b,color:#1b2a41
```

The principles behind it, in the owner's words: `plugins/dev-workflow/skills/deliver-story/references/principles.md`.

- Workflow, rules, state machine and a worked example: `plugins/dev-workflow/skills/deliver-story/SKILL.md`
- Templates (requirements, design, constitution, implementation and testing plans, test report, bugs, plan changes, release plan, messages, delivery summary, knowledge index and entry, per-project config): `plugins/dev-workflow/skills/deliver-story/templates/`
- Knowledge base: agents read `<tasks>/knowledge/INDEX.md` before researching and reuse entries that haven't expired; new research becomes an entry (expires after 3 months by default, `knowledge_ttl`), and each delivered story adds a summary row. It is committed on the story branch with the change.
- Sources: `plugins/dev-workflow/skills/deliver-story/references/sources.md`

Per project, fill `plugins/dev-workflow/skills/deliver-story/templates/workflow-config.md` once (as `.claude/deliver-story.md` or a `## Story delivery` section in `CLAUDE.md`): repos, docs and tasks folders, commands, app URLs, where seed accounts live, environments and deploy commands, loop limits.

## Switch providers without losing your place

The project's working state lives in the repo, not in any provider's chat, so you can move a branch from Claude to Codex or Gemini and back, or run them on different branches at the same time.

- Say "hand off" or "I'm switching to Codex" (or run `/dev-workflow:handoff`). The AI writes `.handoff/<branch>.md` (`feat/login` → `.handoff/feat-login.md`): goal, done, in progress, next steps, decisions, open questions, links.
- Open the same branch in another provider and say "continue". Claude is pointed to the note when the session starts (a `SessionStart` hook); Codex and Gemini read it by the shared rule in `harness/AGENTS.md`. While a note exists, each provider updates it before it stops.
- One note per branch, so parallel branches don't collide (except names that differ only by `/` and `-`, like `feat/a-b` and `feat-a/b`). One provider per branch at a time.
- Claude Code, Codex CLI and Gemini CLI get the skill and the rule automatically. In the web or desktop chat apps (claude.ai, ChatGPT/Codex web, Gemini), commit and push the note, then tell the AI to read `.handoff/<branch>.md` and continue.
- The note must not reach `main`: delete it in the branch's last commit before merging. If one is left there and the branch name is reused, Claude's session-start notice warns that the note is probably stale.

## Use with Codex CLI and Gemini CLI

Claude Code uses the plugin as installed above. To share the same skills and rules with Codex CLI and Gemini CLI, which run on your own subscriptions, clone this repo and run:

    python3 harness/sync.py

- Links each `plugins/*/skills/<name>` into `~/.agents/skills/`, where Codex and Gemini look for skills (Gemini: enable skills in its settings; older Codex versions read `~/.codex/skills` instead).
- Writes `~/.agents/AGENTS.md` from `harness/AGENTS.md` and links it as `~/.codex/AGENTS.md` and `~/.gemini/GEMINI.md`. It holds the concise-answers and evidence-based pushback rules and how to run these skills outside Claude Code: what `${CLAUDE_PLUGIN_ROOT}` means, plain-text questions where `AskUserQuestion` is missing, `solo` mode only, and the no-build rule the guard hook enforces in Claude Code.
- Safe to re-run after `git pull`. It never overwrites a file it did not create: it reports it as skipped so you can merge it by hand.

Not shared: the hooks, the subagents (`hybrid` mode) and the agents' model choices, which only exist in Claude Code.

**Switch providers:** put `harness/ai` on your `PATH` (needs tmux) and run `ai` in a project folder. It opens, or reattaches to, a tmux session named after the folder with one window per installed CLI (`claude`, `codex`, `gemini`), each with its own full harness. Click a tab in the status bar or press `Ctrl-b 0/1/2` to switch; `Ctrl-b d` detaches and leaves the CLIs running.

**In the browser:** `ai web` (needs [ttyd](https://github.com/tsl0922/ttyd) 1.7 or later: `brew install ttyd`, or `apt install ttyd` on Ubuntu 24.04+; Ubuntu 22.04's package is too old, use a release binary there) serves the same session at `http://127.0.0.1:7681` (`AI_PORT` changes the port) and prints a password (user `ai`); click or tap the tabs to switch. It works on a phone screen too: the page is sized for mobile and the tabs fit. Anyone who reaches the page can run commands as you, so it listens on localhost only, rejects other websites (Origin check) and asks for the password, which changes on every start. Use it on a machine only you log in to: other users of the same machine can read the password in the process list (`ps`). To open it from your phone or another computer, use Tailscale: `tailscale serve 7681` makes it reachable only by devices on your tailnet, and the password still applies (not yet tested together with the Origin check; if the page refuses to connect, use SSH and `ai` instead). The terminal, the browser and SSH all join the same session.

## Hooks

- `plugins/dev-workflow/hooks/hooks.json`: a `UserPromptSubmit` hook that adds an instruction to every message telling Claude to answer concisely and to the point, and one telling it to push back only on evidence and to record a risk you accept. To turn it off, disable the plugin or remove this file.
- `plugins/dev-workflow/hooks/workflow_reminder.py` (`UserPromptSubmit`): from the moment deliver-story starts in a session until Claude marks the run finished, every message you send carries a reminder that it belongs to the run. Say "leave the workflow" to end it early. It reads the session transcript, so it survives a resume and needs no marker file. Self-check: `python3 plugins/dev-workflow/hooks/test_workflow_reminder.py`.
- `plugins/dev-workflow/hooks/plan_first.py` (`PreToolUse` for edits, `PostToolUse` for Bash): while a deliver-story run is open and `check_gate.py plan-ready` has not passed, it refuses Edit/Write on code and names the missing step. A Bash command cannot be judged before it runs, so there it checks with git afterwards and tells Claude to set the changed code aside. It also refuses a call that does two roles' work, or a role's work before that hat was named and its file read. Documents, story files and anything named `sample*` or `*prototype*` stay free. Self-check: `python3 plugins/dev-workflow/hooks/test_plan_first.py`.
- `plugins/dev-workflow/hooks/no_build_guard.py` (registered in `plugins/dev-workflow/hooks/hooks.json` as a `PreToolUse` hook): while define-story or check-architecture runs in the current turn, it blocks Edit/Write outside story, requirements, tasks and (check-architecture) ADR folders, git branch creation/switch/commit/stash/worktree/merge/push (read-only git such as `status`, `log`, `diff`, `show`, `rev-parse`, `branch --show-current` stays allowed), `rm`/`mv`/`sed -i`, and for define-story build and test commands. It reads the session transcript, so no marker file can go stale; the guard ends with that turn: any new message from you (plain text, voice or a slash command) lifts it. Its block message names the plugin and says so. Once deliver-story has run in the session, it also blocks `git push` to `main`/`master` and `gh pr merge --auto`. Self-check: `python3 plugins/dev-workflow/hooks/test_no_build_guard.py`.
