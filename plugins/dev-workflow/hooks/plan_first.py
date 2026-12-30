#!/usr/bin/env python3
"""No code before the plan: while a deliver-story run is open and its `check_gate.py plan-ready` has not passed,
refuse Edit/Write on code (PreToolUse) and report code that a Bash command changed (PostToolUse: a command's text
does not show reliably what it writes, git does). Documents, story files, samples and prototypes stay free.
The run's start and the gate's result are read from the transcript, so no marker file can go stale.
Exit 2 + stderr tells Claude why."""
import json, os, re, sys
from datetime import datetime
from pathlib import Path

from workflow_reminder import FINISH, mark

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "deliver-story", "scripts"))
from check_gate import changed_code, is_code, repo_top

GATE = re.compile(r"check_gate\.py[\"']?\s+plan-ready\b")
PATHS = re.compile(r"[\w.@+~-]*/[\w./@+-]*")
WHY = ("dev-workflow guard (deliver-story): no code before the plan. Missing step: {step}. A brief, however detailed, is input for the "
       "hats and never replaces them: wear each hat in the order of references/solo-mode.md, log its line (REQUIREMENTS-READY, "
       "DESIGN-READY, GO, IMPL-PLAN-READY, DESIGN-OK, with a tester TEST-PLAN-READY), then run check_gate.py plan-ready <story folder>; "
       "once it passes, code is free. A resumed run only needs to run the gate again. "
       f"If the user wants to leave the workflow, run `{FINISH}`.")


def unplanned(transcript_path):
    """(run start as a timestamp, the missing step) while a run is open without a passed plan-ready gate, else None."""
    since, step, calls = None, None, set()
    with open(transcript_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if "deliver-story" not in line and "plan-ready" not in line:
                continue
            try:
                d = json.loads(line)
            except ValueError:
                continue
            m = mark(d)
            if m is False:
                since = None
            elif m:
                since = datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00")).timestamp()
                step = "the plan-ready gate has not been run"
            content = (d.get("message") or {}).get("content")
            for b in (b for b in (content if isinstance(content, list) else []) if isinstance(b, dict)):
                if b.get("type") == "tool_use" and GATE.search(str((b.get("input") or {}).get("command", ""))):
                    calls.add(b.get("id"))
                elif b.get("type") == "tool_result" and b.get("tool_use_id") in calls:
                    out = b.get("content")
                    out = out if isinstance(out, str) else "\n".join(str(x.get("text", "")) for x in out or [] if isinstance(x, dict))
                    failed = re.findall(r"FAIL plan-ready: (.+)", out)
                    if failed:
                        step = "; ".join(failed)
                    elif "PASS plan-ready" in out:
                        step = None
    return (since, step) if since and step else None


def touched_repos(cmd, cwd):
    """Repos a command names: its folder, each path in it, and the repos directly inside a named folder."""
    tops = {repo_top(cwd)}
    for token in PATHS.findall(cmd):
        p = Path(cwd, os.path.expanduser(token))
        tops.add(repo_top(p))
        if p.is_dir():
            tops.update(c.parent for c in p.glob("*/.git"))
    return {t.resolve() for t in tops if t}


def check(event):
    state = unplanned(event["transcript_path"])
    if not state:
        return None
    since, step = state
    inp, cwd = event.get("tool_input") or {}, event.get("cwd") or os.getcwd()
    if event.get("tool_name") != "Bash":
        path = os.path.join(cwd, os.path.expanduser(inp.get("file_path") or inp.get("notebook_path") or ""))
        return f"Blocked: {path}. " + WHY.format(step=step) if is_code(path) else None
    early = sorted(str(p) for top in touched_repos(inp.get("command", ""), cwd) for p, t in changed_code(top).items() if t >= since)
    if early:
        return (f"Stop: code changed since this run started: {', '.join(early[:5])}{' ...' if len(early) > 5 else ''}. {WHY.format(step=step)} "
                "Set this code aside first (git stash push -u -- <files>), so the plan and the tests are not written from it. "
                "If the human or another session made the change, leave it alone and go on.")
    return None


if __name__ == "__main__":
    try:
        reason = check(json.load(sys.stdin))
    except Exception:
        sys.exit(0)  # a broken guard must not break every session
    if reason:
        print(reason, file=sys.stderr)
        sys.exit(2)
