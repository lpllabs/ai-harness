import os, re, subprocess, tempfile, unittest
from datetime import datetime, timezone
from pathlib import Path
from check_gate import check

BUGS = "| ID | Title | Severity | Status | Found in | Rounds |\n|---|---|---|---|---|---|\n| BUG-1 | x | minor | {} | RUN-1 | 0 |\n"
DECS = "| DEC | Q | By | Status | Choice |\n|---|---|---|---|---|\n| DEC-1 | q | a | {} | |\n"
SCOPE = "| Role | Status |\n|---|---|\n| business-analyst | {} |\n| tester | {} |\n| devops | {} |\n"
REPORT = "# R\n\n## RUN-1 (d)\n\n| Case | Result |\n|---|---|\n| T-1 | FAIL |\n\n## RUN-2 (d)\n\n| Case | Result |\n|---|---|\n| T-1 | {} |\n| X-1 | PASS |\n"
LOG = "# Handoff log\n" + "".join(f"2026-01-01T00:0{i}Z [S-1] {t} x\n" for i, t in enumerate(
    ["CODE-READY", "ALL-PASSED", "ACCEPTED", "DESIGN-OK final", "RELEASE-READY", "DELIVERED", "WRAPPED"]))


def story(**files):
    d = Path(tempfile.mkdtemp()) / "S-1"
    d.mkdir()
    for n, t in files.items():
        (d / n).write_text(t)
    return d


PLAN = "".join(f"2026-01-01T00:0{i}Z [S-1] {t} x\n" for i, t in enumerate(
    ["REQUIREMENTS-READY", "OPS-FEEDBACK", "DESIGN-READY", "BA-FEEDBACK", "GO", "IMPL-PLAN-READY", "DESIGN-OK", "TEST-PLAN-READY"]))


def planned(**over):
    return {**{f: "x" for f in ("requirements.md", "design.md", "implement-plan.md", "coder-log.md")}, "handoff-log.md": PLAN, **over}


def full(**over):
    f = {"scope.md": SCOPE.format("required", "required", "required"), "bugs.md": BUGS.format("closed"),
         "decisions.md": DECS.format("SHIFTED-RIGHT"), "delivery-summary.md": "DEC-1 keep or revert", "test-report.md": REPORT.format("PASS"),
         "testing-plan.md": "p", "handoff-log.md": LOG, "run-log.md": "r"}
    f.update(over)
    return story(**f)


class Gate(unittest.TestCase):
    def test_code_ready(self):
        d = story(**planned())
        self.assertEqual(check("code-ready", d, "true"), [])
        self.assertEqual(len(check("code-ready", d, "false")), 1)
        self.assertEqual(len(check("code-ready", d, None)), 1)  # tests must run
        self.assertEqual(len(check("code-ready", story(), None)), 6)

    def test_code_ready_needs_test_plan_when_tester_in_scope(self):
        d = story(**planned(**{"scope.md": SCOPE.format("skipped", "required", "optional")}))
        self.assertEqual(check("code-ready", d, "true"), ["testing-plan.md missing"])

    def test_code_ready_needs_removal_check_per_part(self):
        parts = "| ID | Folder |\n|---|---|\n| P-1 | src/a |\n| P-2 | |\n"  # P-2: unfilled template row
        d = story(**planned(**{"design.md": parts}))
        self.assertEqual(len(check("code-ready", d, "true")), 1)
        (d / "coder-log.md").write_text("- P-1 removal check: PASS (`remove_part.py ...`)")
        self.assertEqual(check("code-ready", d, "true"), [])

    def test_scope_status_with_note(self):
        d = story(**planned(**{"scope.md": SCOPE.format("skipped", "**required** (regression focus)", "optional")}))
        self.assertEqual(check("code-ready", d, "true"), ["testing-plan.md missing"])

    def test_plan_ready_needs_every_planning_line_of_the_roles_in_scope(self):
        f = planned(**{"scope.md": SCOPE.format("required", "required", "required"), "testing-plan.md": "p"})
        self.assertEqual(check("plan-ready", story(**f)), [])
        for t in ("REQUIREMENTS-READY", "OPS-FEEDBACK", "DESIGN-READY", "BA-FEEDBACK", "GO", "IMPL-PLAN-READY", "DESIGN-OK", "TEST-PLAN-READY"):
            f["handoff-log.md"] = PLAN.replace(f"] {t} ", "] QUESTION ")
            for gate in ("plan-ready", "code-ready"):
                self.assertEqual(check(gate, story(**f), "true"), [f"no line with a UTC time in handoff-log.md for: {t}"])
        f["handoff-log.md"] = PLAN.replace("DESIGN-OK", "DESIGN-OK final")  # the final review is not the plan review
        self.assertEqual(len(check("plan-ready", story(**f))), 1)
        f.update({"scope.md": SCOPE.format("skipped", "skipped", "optional"), "handoff-log.md": "\n".join(
            l for l in PLAN.splitlines() if not re.search("BA-|OPS-|TEST-", l))})
        self.assertEqual(check("plan-ready", story(**f)), [])

    def test_plan_written_after_the_code_is_late(self):
        d = Path(tempfile.mkdtemp()) / "S-1"
        for repo in ("api", "docs"):
            (d / repo).mkdir(parents=True)
            subprocess.run(["git", "init", "-q", str(d / repo)], check=True)
        folder = d / "docs" / ".tasks" / "S-1"
        folder.mkdir(parents=True)
        for n, t in planned().items():
            (folder / n).write_text(t)
        code = d / "api" / "app.js"
        code.write_text("x")
        self.assertEqual(check("plan-ready", folder), [])  # code after the plan: a resumed run passes
        before = datetime(2026, 1, 1, 0, 5, tzinfo=timezone.utc).timestamp()  # after GO, before the plan review
        os.utime(code, (before, before))
        for gate in ("plan-ready", "code-ready"):
            fails = check(gate, folder, "true")
            self.assertEqual(len(fails), 1)
            self.assertIn("the plan is late", fails[0])
            self.assertIn("app.js", fails[0])
        (folder / "handoff-log.md").write_text(PLAN + "2026-01-01T00:09Z [S-1] RISK RK-1: code before plan: app.js; done: kept\n")
        self.assertEqual(check("plan-ready", folder), [])

    def test_all_passed_bugs(self):
        self.assertEqual(check("all-passed", story(**{"bugs.md": BUGS.format("fixed-verified")})), [])
        self.assertEqual(len(check("all-passed", story(**{"bugs.md": BUGS.format("open")}))), 1)

    def test_all_passed_reads_last_run(self):
        self.assertEqual(check("all-passed", full()), [])
        self.assertEqual(len(check("all-passed", full(**{"test-report.md": REPORT.format("BLOCKED")}))), 1)
        self.assertEqual(len(check("all-passed", full(**{"test-report.md": "# R\n"}))), 1)

    def test_all_passed_needs_every_planned_case_run(self):
        plan = "| T-0 | baseline |\n| T-1 | AC-1 |\n| T-2 | AC-2 |\n| ~~T-3~~ | struck |\n"
        self.assertEqual(check("all-passed", full(**{"testing-plan.md": plan})),
                         ["planned cases with no result in test-report.md: T-2"])

    def test_all_passed_takes_each_cases_latest_result(self):
        r = "# R\n\n## RUN-1 (d)\n| T-1 | PASS |\n| T-2 | FAIL |\n\n## RUN-2 (d)\n| T-1 | PASS |\n"  # T-2 never retested
        self.assertEqual(check("all-passed", full(**{"test-report.md": r})), ["cases not passed in their latest run: T-2"])

    def test_all_passed_skip_needs_a_reason(self):
        r = "# R\n\n## RUN-1 (d)\n| T-1 | SKIPPED | | e | |\n| T-2 | WAIVED | human: not this release | e | |\n"
        self.assertEqual(check("all-passed", full(**{"test-report.md": r})), ["skipped or waived without a reason: T-1"])

    def test_code_ready_needs_a_case_per_requirement(self):
        d = story(**planned(**{"scope.md": SCOPE.format("skipped", "required", "optional"),
                     "requirements.md": "IDs: AC-n\n### AC-1: a\n### AC-10: b\n| BR-2 | rule |\n", "testing-plan.md": "| T-1 | AC-10 |\n"}))
        self.assertEqual(check("code-ready", d, "true"), ["testing-plan.md has no case for: AC-1, BR-2"])

    def test_code_ready_needs_a_case_per_sample_example(self):
        f = planned(**{"scope.md": SCOPE.format("skipped", "required", "optional"),
             "testing-plan.md": "| T-1 | SMP-1 |", "sample.md": "- Status: confirmed 2026-01-01\n| SMP-1 | a | b |\n| SMP-2 | c | d |\n"})
        self.assertEqual(check("code-ready", story(**f), "true"), ["testing-plan.md has no case for: SMP-2"])
        f["sample.md"] = f["sample.md"].replace("confirmed", "shown")
        self.assertEqual(check("code-ready", story(**f), "true"), ["sample.md is shown but not confirmed by the human"])

    def test_delivered_needs_design_views_drawn_as_built(self):
        design = "| ID | View | Why |\n|---|---|---|\n| V-1 | order flow | carries the idea |\n| V-2 | | |\n"
        self.assertEqual(check("delivered", full(**{"design.md": design})),
                         ["design views not drawn as built in delivery-summary.md: V-1"])
        self.assertEqual(check("delivered", full(**{"design.md": design, "delivery-summary.md": "DEC-1, V-1 as built"})), [])

    def test_delivered_needs_logged_risks_in_summary(self):
        log = LOG.replace("2026-01-01T00:01Z", "2026-01-01T00:00Z [S-1] RISK RK-1: existing test edited\n2026-01-01T00:01Z")
        self.assertEqual(check("delivered", full(**{"handoff-log.md": log})), ["risks logged but not in delivery-summary.md: RK-1"])
        self.assertEqual(check("delivered", full(**{"handoff-log.md": log, "delivery-summary.md": "DEC-1\n| RK-1 | ... |"})), [])

    def test_delivered_needs_every_unreviewed_decision_in_summary(self):
        no_status = "| DEC | Choice | Why |\n|---|---|---|\n| DEC-1 | a | b |\n| DEC-10 | no model is trained | c |\n"
        self.assertEqual(check("delivered", full(**{"decisions.md": no_status})),
                         ["decisions the human has not reviewed, not in delivery-summary.md: DEC-10"])
        for settled in ("ANSWERED", "`CONFIRMED`", "REVERTED"):
            self.assertEqual(check("delivered", full(**{"decisions.md": DECS.format(settled), "delivery-summary.md": "s"})), [])

    def test_delivered(self):
        self.assertEqual(check("delivered", full()), [])
        self.assertEqual(len(check("delivered", full(**{"decisions.md": DECS.format("OPEN")}))), 1)
        no_accept = LOG.replace("ACCEPTED", "QUESTION")
        self.assertEqual(len(check("delivered", full(**{"handoff-log.md": no_accept}))), 1)

    def test_delivered_skipped_roles_not_required(self):
        log = LOG.replace("ACCEPTED", "QUESTION").replace("RELEASE-READY", "QUESTION")
        d = full(**{"scope.md": SCOPE.format("skipped", "required", "optional"), "handoff-log.md": log})
        self.assertEqual(check("delivered", d), [])

    def test_rework_after_review_needs_fresh_checks(self):
        log = LOG + "2026-01-01T01:00Z [S-1] FIXED-RETEST gate 2 change PC-3\n"
        self.assertEqual(len(check("delivered", full(**{"handoff-log.md": log}))), 4)

    def test_commit(self):
        self.assertEqual(check("commit", full()), [])
        self.assertEqual(len(check("commit", full(**{"handoff-log.md": LOG.replace("WRAPPED", "QUESTION")}))), 1)
        docs = Path(tempfile.mkdtemp())
        (docs / "p.md").write_text("verified: api@pending:S-1")
        self.assertEqual(len(check("commit", full(), docs=docs)), 1)


if __name__ == "__main__":
    unittest.main()
