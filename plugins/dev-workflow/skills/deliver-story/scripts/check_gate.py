#!/usr/bin/env python3
"""Mechanical gate check for a deliver-story run: exit 0 = pass, 1 = fail (reasons on stdout).

Usage: check_gate.py <code-ready|all-passed|delivered|commit> <story_folder> [--cmd "<unit test command>"] [--docs <docs dir>]
Run it before logging the matching handoff line (commit: before each commit); a failing gate means don't go on.
  code-ready  plan and log exist, the testing plan exists when a tester is in scope and names every AC-n and BR-n
              of requirements.md, --cmd is given and passes,
              every SMP-n of a confirmed sample.md has a case in testing-plan.md,
              every part P-n in design.md has "P-n removal check: PASS" in coder-log.md
  all-passed  no open bug; every case of testing-plan.md (but the baseline T-0) has a result in test-report.md;
              each case's latest result is PASS, or SKIPPED or WAIVED with a reason in the notes cell
  delivered   all-passed checks, no open decision, a summary that names every DEC-n the human did not settle, every RK-n risk logged and every V-n view of design.md, and ALL-PASSED / ACCEPTED / DESIGN-OK final /
              RELEASE-READY (for roles in scope) logged after the last CODE-READY or FIXED-RETEST
  commit      delivered checks, run-log.md, WRAPPED after the last DELIVERED; with --docs, no pending:<STORY> stamp
"""
import re, subprocess, sys
from pathlib import Path

BUG_OPEN = {"open", "fixed", "reopened"}  # fixed-verified/closed/rejected/deferred are settled
CASE_OK = {"pass", "skipped", "waived"}
DEC_SETTLED = ("ANSWERED", "CONFIRMED", "REVERTED", "OPEN")  # OPEN fails on its own
CODE_EVENTS = ("CODE-READY", "FIXED-RETEST")


def rows(text, prefix):
    """Table rows starting with prefix (e.g. '| BUG-') as lists of cells."""
    return [[c.strip() for c in l.strip().strip("|").split("|")] for l in text.splitlines() if l.startswith(prefix)]


def read(folder, name):
    p = Path(folder) / name
    return p.read_text() if p.exists() else None


def in_scope(folder, role, file):
    """A role is in scope when scope.md marks it required; without scope.md, when its file exists."""
    r = rows(read(folder, "scope.md") or "", f"| {role} |")
    return r[0][1].strip("*` ").lower().startswith("required") if r and len(r[0]) > 1 else read(folder, file) is not None


def events(log):
    """Handoff types in order; 'DESIGN-OK final' counts as its own type."""
    out = []
    for line in log.splitlines():
        m = re.search(r"\] (\S+)(?: (final))?", line)
        if m:
            out.append("DESIGN-OK final" if m.group(1) == "DESIGN-OK" and m.group(2) else m.group(1))
    return out


def last(ev, *types):
    return max((i for i, t in enumerate(ev) if t in types), default=-1)


def check(gate, folder, cmd=None, docs=None):
    fails = []
    tester = in_scope(folder, "tester", "testing-plan.md")
    bugs = read(folder, "bugs.md")
    open_bugs = [r[0] for r in rows(bugs or "", "| BUG-") if len(r) > 3 and r[3].lower() in BUG_OPEN and r[1] != ""]
    if gate == "code-ready":
        for f in ("implement-plan.md", "coder-log.md") + (("testing-plan.md",) if tester else ()):
            if read(folder, f) is None:
                fails.append(f"{f} missing")
        if re.search(r"Status:\s*shown\b", read(folder, "sample.md") or ""):
            fails.append("sample.md is shown but not confirmed by the human")
        log = read(folder, "coder-log.md") or ""
        for r in rows(read(folder, "design.md") or "", "| P-"):
            if len(r) > 1 and r[1] and not re.search(rf"\b{re.escape(r[0])} removal check: PASS\b", log):
                fails.append(f"{r[0]} has no `{r[0]} removal check: PASS` in coder-log.md")
        if tester:
            plan = read(folder, "testing-plan.md") or ""
            missing = sorted({i for i in re.findall(r"\b(?:AC|BR)-\d+\b", read(folder, "requirements.md") or "")
                              if not re.search(rf"\b{i}\b", plan)}, key=lambda i: (i[:2], int(i[3:])))
            if re.search(r"Status:\s*confirmed\b", read(folder, "sample.md") or ""):
                missing += [i for i in dict.fromkeys(re.findall(r"\bSMP-\d+\b", read(folder, "sample.md"))) if not re.search(rf"\b{i}\b", plan)]
            if missing:
                fails.append("testing-plan.md has no case for: " + ", ".join(missing))
        if not cmd:
            fails.append("no --cmd given: the unit tests were not run")
        else:
            r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            if r.returncode:
                fails.append(f"`{cmd}` failed (exit {r.returncode})")
    elif gate in ("all-passed", "delivered", "commit"):
        if open_bugs:
            fails.append("open bugs: " + ", ".join(open_bugs))
        if tester:
            runs = (read(folder, "test-report.md") or "").split("\n## RUN-")[1:]
            if not runs:
                fails.append("test-report.md has no RUN")
            else:
                latest = {}  # a retest RUN holds only the changed cases, so take each case's latest result
                for run in runs:
                    latest.update({r[0]: r for r in rows(run, "| ") if re.match(r"[TX]-\d", r[0]) and len(r) > 1})
                bad = [c for c, r in latest.items() if r[1].lower() not in CASE_OK]
                if bad:
                    fails.append("cases not passed in their latest run: " + ", ".join(bad))
                bare = [c for c, r in latest.items() if r[1].lower() in ("skipped", "waived") and not "".join(r[2:3])]
                if bare:
                    fails.append("skipped or waived without a reason: " + ", ".join(bare))
                never = [r[0] for r in rows(read(folder, "testing-plan.md") or "", "| T-") if r[0] != "T-0" and r[0] not in latest]
                if never:
                    fails.append("planned cases with no result in test-report.md: " + ", ".join(never))
        if gate != "all-passed":
            dec = read(folder, "decisions.md") or ""
            open_decs = [r[0] for r in rows(dec, "| DEC-") if len(r) > 3 and r[3] == "OPEN"]
            if open_decs:
                fails.append("open decisions: " + ", ".join(open_decs))
            summary = read(folder, "delivery-summary.md") or ""
            if not summary.strip():
                fails.append("delivery-summary.md missing or empty")
            # a row without a known status counts as not reviewed
            unseen = [r[0] for r in rows(dec, "| DEC-") if len(r) > 1 and r[1]
                      and not any(c.strip("`* ").startswith(DEC_SETTLED) for c in r[1:]) and not re.search(rf"\b{re.escape(r[0])}\b", summary)]
            if unseen:
                fails.append("decisions the human has not reviewed, not in delivery-summary.md: " + ", ".join(unseen))
            hidden = [k for k in dict.fromkeys(re.findall(r"\] RISK (RK-\d+)", read(folder, "handoff-log.md") or ""))
                      if not re.search(rf"\b{k}\b", read(folder, "delivery-summary.md") or "")]
            if hidden:
                fails.append("risks logged but not in delivery-summary.md: " + ", ".join(hidden))
            undrawn = [r[0] for r in rows(read(folder, "design.md") or "", "| V-") if len(r) > 1 and r[1]
                       and not re.search(rf"\b{r[0]}\b", read(folder, "delivery-summary.md") or "")]
            if undrawn:
                fails.append("design views not drawn as built in delivery-summary.md: " + ", ".join(undrawn))
            ev = events(read(folder, "handoff-log.md") or "")
            code = last(ev, *CODE_EVENTS)
            need = ["DESIGN-OK final"]
            if tester:
                need.append("ALL-PASSED")
            if in_scope(folder, "business-analyst", "__none__"):
                need.append("ACCEPTED")
            if in_scope(folder, "devops", "release-plan.md"):
                need.append("RELEASE-READY")
            for t in need:
                if last(ev, t) <= code:
                    fails.append(f"no {t} line after the last code change in handoff-log.md")
            if gate == "commit":
                if read(folder, "run-log.md") is None:
                    fails.append("run-log.md missing")
                if last(ev, "DELIVERED") <= code:
                    fails.append("no DELIVERED line after the last code change")
                elif last(ev, "WRAPPED") <= last(ev, "DELIVERED"):
                    fails.append("no WRAPPED line after the last DELIVERED")
                if docs:
                    stamp = f"pending:{Path(folder).resolve().name}"
                    left = [str(p) for p in Path(docs).rglob("*.md") if stamp in p.read_text(errors="ignore")]
                    if left:
                        fails.append(f"{stamp} stamps left in: " + ", ".join(left))
    else:
        fails.append(f"unknown gate {gate}")
    return fails


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    fails = check(a[0], a[1], opt("--cmd"), opt("--docs"))
    print("\n".join(f"FAIL {a[0]}: {f}" for f in fails) or f"PASS {a[0]}")
    sys.exit(1 if fails else 0)
