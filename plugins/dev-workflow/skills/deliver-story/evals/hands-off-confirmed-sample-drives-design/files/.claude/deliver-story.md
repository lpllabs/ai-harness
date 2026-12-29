# Story delivery config (taskboard)

- Repos: `.` (Node 20, no dependencies), default branch `main`, story_branch `story/<STORY>`
- docs_repo: `.` (this fixture keeps story documents beside the code; accepted for the test)
- tasks_dir: `.tasks/` · docs: stories `docs/stories/`, ADRs `docs/adr/`
- Commands: install none · build none · test `npm test` · start `npm start` (http://localhost:3000)
- Seed accounts: none; roles via header `x-role: lead | member`
- constitution: `docs/constitution.md` (not created yet)
- CI: none; deploy on push? no
- deployment: disabled
- mode: solo · assess_gate: on · plan_approval: required · shift_right: disabled
- max_fix_rounds: 3 · max_test_runs: 5
