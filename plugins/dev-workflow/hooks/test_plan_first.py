#!/usr/bin/env python3
"""Self-check for plan_first.py: python3 plugins/dev-workflow/hooks/test_plan_first.py"""
import json, os, subprocess, sys, tempfile, time
from datetime import datetime, timezone
from pathlib import Path

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plan_first.py")
tmp = Path(tempfile.mkdtemp()).resolve()
wt = tmp / ".worktrees" / "S-1"
for repo in ("api", "docs", "ui-prototype"):
    (wt / repo).mkdir(parents=True)
    git = lambda *a: subprocess.run(["git", "-C", str(wt / repo), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)
    git("init", "-q")
    (wt / repo / "app.js").write_text("1\n")
    git("add", "-A"); git("commit", "-qm", "x")
api, docs, proto = wt / "api", wt / "docs", wt / "ui-prototype"
(docs / "work" / "S-1").mkdir(parents=True)
(docs / "work" / "S-1" / "scope.md").write_text("s")


def at(offset):
    return datetime.fromtimestamp(time.time() + offset, timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def use(name, id="t", **inp):
    return {"type": "assistant", "timestamp": at(-60), "message": {"content": [{"type": "tool_use", "id": id, "name": name, "input": inp}]}}


def gate(out, cmd="python3 /p/check_gate.py plan-ready work/S-1"):
    return [use("Bash", "g", command=cmd), {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "g", "content": out}]}}]


def run(entries, tool, cwd=tmp, event="", extra={}, **inp):
    t = tmp / "t.jsonl"
    t.write_text("\n".join(json.dumps(e) for e in entries) + "\nnot json deliver-story\n")
    ev = {"transcript_path": str(t), "cwd": str(cwd), "tool_name": tool, "tool_input": inp,
          "hook_event_name": event or ("PostToolUse" if tool == "Bash" else "PreToolUse"), **extra}
    p = subprocess.run([sys.executable, HOOK], input=json.dumps(ev), capture_output=True, text=True)
    assert p.returncode in (0, 2) and bool(p.stderr) == (p.returncode == 2), p
    return p.stderr


started = [use("Skill", skill="dev-workflow:deliver-story", args="a detailed brief: change app.js")]
typed = [{"type": "user", "timestamp": at(-60), "message": {"content": "<command-name>/dev-workflow:deliver-story</command-name>"}}]
code = {"file_path": str(api / "app.js")}
# Edit and Write
assert run([], "Edit", **code) == "", "no run: free"
for start in (started, typed):
    assert "plan-ready gate has not been run" in run(start, "Edit", **code)
assert "GO, DESIGN-OK" in run(started + gate("FAIL plan-ready: no line for: GO, DESIGN-OK"), "Edit", **code), "names the missing step"
assert run(started + gate("PASS plan-ready"), "Edit", **code) == ""
assert run(started + gate([{"type": "text", "text": "PASS plan-ready"}]), "Edit", **code) == ""
assert run(started + gate("PASS plan-ready", cmd="echo PASS plan-ready"), "Edit", **code), "only the gate's own output counts"
assert run(started + gate("PASS plan-ready") + started, "Edit", **code), "a second story needs its own plan"
assert run(started + [use("Bash", command='echo "workflow finished: deliver-story"')], "Edit", **code) == ""
for free in (docs / "work/S-1/sample.html", docs / "work/S-1/evidence/measure.js", docs / "adr/7.md", proto / "app.js", tmp / "scratch.py"):
    assert run(started, "Write", file_path=str(free)) == "", free
# Bash: judged by what changed on disk
assert run(started, "Bash", command=f"cat {api}/app.js") == "", "reading is free"
(proto / "app.js").write_text("sample\n")
(docs / "work/S-1/design.md").write_text("changes api/app.js\n")
assert run(started, "Bash", command=f"cd {proto} && python3 edit.py && ls {docs}/work") == "", "sample and story files are free"
(api / "app.js").write_text("2\n")
(api / "new.js").write_text("3\n")
for cmd, cwd in ((f"python3 - <<'X'\nopen('{api}/app.js','w').write('2')\nX", tmp), (f"W={wt}; echo 2 > $W/api/app.js", tmp),
                 ("cd ../api && sed -i s/1/2/ app.js", docs), ("echo 2 > app.js", api)):
    out = run(started, "Bash", cwd=cwd, command=cmd)
    assert "app.js" in out and "new.js" in out and "Missing step" in out, (cmd, out)
assert run(started + gate("PASS plan-ready"), "Bash", cwd=api, command="echo 2 > app.js") == ""
for f in ("app.js", "new.js"):
    os.utime(api / f, (time.time() - 3600,) * 2)
assert run(started, "Bash", cwd=api, command="ls") == "", "changes from before the run are not this run's"
# one hat at a time
def say(text):
    return {"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}


def pre(entries, cmd, **kw):
    return run(started + entries, "Bash", event="PreToolUse", command=cmd, **kw)


ARCH = [say("Requirements done. **Hat: architect**, for the design"), use("Read", file_path="/p/agents/architect.md")]
design = "cat > .tasks/S-1/design.md <<'E'\nsee implement-plan.md, then CODE-READY\nE\necho \"$(date -u) [S-1] DESIGN-READY a\" >> .tasks/S-1/handoff-log.md"
assert pre(ARCH, design) == ""
assert "was not read" in pre(ARCH[:1], design)
assert "last in chat is none" in pre(ARCH[1:], design)
assert "last in chat is coder" in pre(ARCH + [say("Hat: coder")], design)
assert "several roles (design.md, testing-plan.md)" in pre(ARCH, "cat > design.md <<E\nE\ncat >$S/testing-plan.md <<E\nE")
helper = 'log(){ echo "$(date -u) [S-1] $1" >> $S/handoff-log.md; }\n'
assert "several roles" in pre(ARCH, helper + 'log "IMPL-PLAN-READY C-1"\nlog "DESIGN-OK C-1"')
assert pre(ARCH, helper + 'log "DESIGN-OK C-1; no IMPL-PLAN-READY issue"') == ""
assert pre([say("Hat: architect"), use("Bash", command="cd /p/agents; cat architect.md")], design) == ""
assert pre([say("Hat: business analyst"), use("Bash", command="cat /p/agents/*.md")], helper + "log REQUIREMENTS-READY AC-1") == ""
assert pre([], helper + "log GO shift-right") == "", "the coordinator's lines need no hat"
for free in ("grep -E 'DESIGN-OK|CODE-READY' handoff-log.md", "cp $T/design.md $T/testing-plan.md .tasks/S-1/", "cat design.md implement-plan.md > /tmp/x"):
    assert pre([], free) == "", free
assert pre([], design, extra={"agent_id": "a1"}) == "", "a subagent has one role"
planning = str(docs / "work/S-1/testing-plan.md")
assert "belongs to the tester" in run(started + ARCH, "Write", file_path=planning)
assert run(started + [say("Hat: tester"), use("Read", file_path="/p/agents/tester.md")], "Write", file_path=planning) == ""
assert "belongs to the coder" in run(started + ARCH + gate("PASS plan-ready"), "Edit", file_path=str(docs / "work/S-1/handoff-log.md"),
                                     old_string="[S-1] DESIGN-OK a", new_string="[S-1] DESIGN-OK a\nT [S-1] CODE-READY b"), "also after the plan"
# the transcript lags: the hat and the call itself arrive while the hook already runs
def lagging(late):
    t = tmp / "lag.jsonl"
    t.write_text("\n".join(json.dumps(e) for e in started + ARCH[1:]) + "\n")
    ev = {"transcript_path": str(t), "cwd": str(tmp), "tool_name": "Bash", "tool_input": {"command": design}, "hook_event_name": "PreToolUse", "tool_use_id": "toolu_9"}
    p = subprocess.Popen([sys.executable, HOOK], stdin=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    p.stdin.write(json.dumps(ev)); p.stdin.close()
    time.sleep(0.5)
    with open(t, "a") as f:
        f.write("\n".join(json.dumps(e) for e in late + [use("Bash", "toolu_9", command=design)]) + "\n")
    return p.wait()


assert lagging([say("Hat: architect")]) == 0, "named in the same message as the work"
assert lagging([]) == 2, "never named: still refused"
for bad in ("{", json.dumps({"transcript_path": "/nope", "tool_name": "Edit", "tool_input": code})):
    assert subprocess.run([sys.executable, HOOK], input=bad, capture_output=True, text=True).returncode == 0
print("ok")
