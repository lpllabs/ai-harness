#!/usr/bin/env python3
"""No code before the plan: while a deliver-story run is open and its `check_gate.py plan-ready` has not passed,
refuse Edit/Write on code (PreToolUse) and report code that a Bash command changed (PostToolUse: a command's text
does not show reliably what it writes, git does). Documents, story files, samples and prototypes stay free.
Also one hat at a time, for the whole run: refuse a call that writes the planning files or logs the hand-off lines of two roles,
or of a role that was not put on first (`Hat: <role>` in chat, agents/<role>.md read).
The run's start, the hats and the gate's result are read from the transcript, so no marker file can go stale.
Exit 2 + stderr tells Claude why."""
import json, os, re, sys, time
from datetime import datetime
from pathlib import Path

from workflow_reminder import FINISH, mark

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "deliver-story", "scripts"))
from check_gate import changed_code, is_code, repo_top

GATE = re.compile(r"check_gate\.py[\"']?\s+plan-ready\b")
PATHS = re.compile(r"[\w.@+~-]*/[\w./@+-]*")
A, R, C, T, O = "business-analyst", "architect", "coder", "tester", "devops"
HATS = {"requirements.md": {A, R}, "design.md": {R}, "implement-plan.md": {C}, "testing-plan.md": {T},
        "REQUIREMENTS-READY": {A, R}, "BA-FEEDBACK": {A}, "OPS-FEEDBACK": {O}, "DESIGN-READY": {R}, "DESIGN-OK": {R}, "DESIGN-CHANGE": {R},
        "IMPL-PLAN-READY": {C}, "CODE-READY": {C}, "FIXED-RETEST": {C}, "TEST-PLAN-READY": {T}, "ALL-PASSED": {T}, "TEST-FAILED": {T},
        "ACCEPTED": {A, R}, "REJECTED": {A, R}, "RELEASE-READY": {O}, "DELIVERED": {R}}
FILES = "|".join(re.escape(k) for k in HATS if k.endswith(".md"))
TYPES = "|".join(k for k in HATS if not k.endswith(".md"))
# shortcut: sees shell redirects and tee, not files written by a script; judge the files' change times if runs start doing that.
WRITES = re.compile(rf"(?:>|\btee(?:\s+-a)?)\s*[\"']?(?:[^\s\"'<>|;&]*/)?({FILES})(?![\w.])")
LOGS = re.compile(rf"\] ({TYPES})(?![\w|-])")
HELPER = re.compile(r"(\w+)\s*\(\)\s*\{")


def logged(cmd):
    """Hand-off types a command logs: "[S-1] TYPE", or TYPE given first to a shell helper the command defines: log "TYPE ..."."""
    helpers = "|".join(HELPER.findall(cmd))
    return LOGS.findall(cmd) + (re.findall(rf"\b(?:{helpers}) [\"']?({TYPES})(?![\w|-])", cmd) if helpers else [])


HAT = re.compile(r"\bHat:[\s*`_]*(?:the )?(business[- ]analyst|analyst|architect|coder|tester|devops)", re.I)
WHY = ("dev-workflow guard (deliver-story): no code before the plan. Missing step: {step}. A brief, however detailed, is input for the "
       "hats and never replaces them: wear each hat in the order of references/solo-mode.md, log its line (REQUIREMENTS-READY, "
       "DESIGN-READY, GO, IMPL-PLAN-READY, DESIGN-OK, with a tester TEST-PLAN-READY), then run check_gate.py plan-ready <story folder>; "
       "once it passes, code is free. A resumed run only needs to run the gate again. "
       f"If the user wants to leave the workflow, run `{FINISH}`.")


def run_state(transcript_path):
    """While a run is open: its start as a timestamp, the missing step before code (None once plan-ready passed), the hat
    named last in chat and the roles whose file was read. Else None."""
    since, step, calls, hat, known = None, None, set(), None, set()
    with open(transcript_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if not any(k in line for k in ("deliver-story", "plan-ready", "Hat:", "agents")):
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
                if d.get("type") == "assistant" and b.get("type") == "text":
                    for name in HAT.findall(b.get("text") or ""):
                        hat = A if "analyst" in name.lower() else name.lower()
                if b.get("type") == "tool_use" and "agents" in (used := json.dumps(b.get("input"))):
                    known |= {r for r in (A, R, C, T, O) if r in used or re.search(r"agents/?[^/]*\*", used)}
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
    return (since, step, hat, known) if since else None


def touched_repos(cmd, cwd):
    """Repos a command names: its folder, each path in it, and the repos directly inside a named folder."""
    tops = {repo_top(cwd)}
    for token in PATHS.findall(cmd):
        p = Path(cwd, os.path.expanduser(token))
        tops.add(repo_top(p))
        if p.is_dir():
            tops.update(c.parent for c in p.glob("*/.git"))
    return {t.resolve() for t in tops if t}


def hat_problem(tool, inp, hat, known):
    if tool == "Bash":
        cmd = inp.get("command", "")
        work = WRITES.findall(cmd) + (logged(cmd) if re.search(r"(?:>>|\btee\s+-a)\s*[\"']?\S*handoff-log\.md", cmd) else [])
    else:
        name = os.path.basename(inp.get("file_path") or "")
        new = (inp.get("new_string") or "").replace(inp.get("old_string") or "\0", "")
        work = [name] if name in HATS else LOGS.findall(new) if name == "handoff-log.md" else []
    if not work:
        return None
    work = list(dict.fromkeys(work))
    hats = set.intersection(*(HATS[w] for w in work))
    if not hats:
        problem = f"this one call does the work of several roles ({', '.join(work)}). Split it: one role per call"
    elif hat not in hats:
        problem = f"{', '.join(work)} belongs to the {' or '.join(sorted(hats))}, but the hat named last in chat is {hat or 'none'}"
    elif hat not in known:
        problem = f"agents/{hat}.md was not read yet"
    else:
        return None
    return (f"Blocked: {problem}. dev-workflow guard (deliver-story), one hat at a time: say `Hat: <role>` in chat, read "
            "${CLAUDE_PLUGIN_ROOT}/agents/<role>.md the first time, do that role's step from the files, log its line, then switch "
            "(references/solo-mode.md, \"The hat switch\"). A review (DESIGN-OK, BA-FEEDBACK) is its own step: read the file again and look for what is wrong.")


def check(event):
    state = run_state(event["transcript_path"])
    if not state:
        return None
    since, step, hat, known = state
    inp, cwd = event.get("tool_input") or {}, event.get("cwd") or os.getcwd()
    if event.get("hook_event_name") != "PostToolUse":
        problem = None if event.get("agent_id") else hat_problem(event.get("tool_name"), inp, hat, known)  # a subagent has one role
        if problem or event.get("tool_name") == "Bash":
            return problem
    if not step:
        return None
    if event.get("tool_name") != "Bash":
        path = os.path.join(cwd, os.path.expanduser(inp.get("file_path") or inp.get("notebook_path") or ""))
        return f"Blocked: {path}. " + WHY.format(step=step) if is_code(path) else None
    early = sorted(str(p) for top in touched_repos(inp.get("command", ""), cwd) for p, t in changed_code(top).items() if t >= since)
    if early:
        return (f"Stop: code changed since this run started: {', '.join(early[:5])}{' ...' if len(early) > 5 else ''}. {WHY.format(step=step)} "
                "Set this code aside first (git stash push -u -- <files>), so the plan and the tests are not written from it. "
                "If the human or another session made the change, leave it alone and go on.")
    return None


def caught_up(event, limit=2):
    """The transcript is written with a delay (about 0.1 s measured): wait until it holds this very call, so a hat named
    just before it, in the same message, is there too."""
    end = time.time() + limit
    while event["tool_use_id"] not in Path(event["transcript_path"]).read_text(encoding="utf-8", errors="replace") and time.time() < end:
        time.sleep(0.05)


if __name__ == "__main__":
    try:
        event = json.load(sys.stdin)
        reason = check(event)
        if reason and event.get("tool_use_id") and event.get("hook_event_name") == "PreToolUse" and not event.get("agent_id"):
            caught_up(event)
            reason = check(event)
    except Exception:
        sys.exit(0)  # a broken guard must not break every session
    if reason:
        print(reason, file=sys.stderr)
        sys.exit(2)
