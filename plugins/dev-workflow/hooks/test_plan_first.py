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


def run(entries, tool, cwd=tmp, **inp):
    t = tmp / "t.jsonl"
    t.write_text("\n".join(json.dumps(e) for e in entries) + "\nnot json deliver-story\n")
    ev = {"transcript_path": str(t), "cwd": str(cwd), "tool_name": tool, "tool_input": inp}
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
for bad in ("{", json.dumps({"transcript_path": "/nope", "tool_name": "Edit", "tool_input": code})):
    assert subprocess.run([sys.executable, HOOK], input=bad, capture_output=True, text=True).returncode == 0
print("ok")
