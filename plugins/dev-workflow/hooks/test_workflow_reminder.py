#!/usr/bin/env python3
"""Self-check for workflow_reminder.py: python3 plugins/dev-workflow/hooks/test_workflow_reminder.py"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(HERE, "workflow_reminder.py")
SKILL = os.path.join(HERE, "..", "skills", "deliver-story")
FINISH = 'echo "workflow finished: deliver-story"'


def user(content, **kw):
    return {"type": "user", "message": {"content": content}, **kw}


def tool(name, **inp):
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": name, "input": inp}]}}


def run(entries, prompt="make the button blue"):
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl") as f:
        f.write("\n".join(json.dumps(e) for e in entries) + "\nnot json deliver-story\n")
        f.flush()
        p = subprocess.run([sys.executable, HOOK], input=json.dumps({"transcript_path": f.name, "prompt": prompt}), capture_output=True, text=True)
    assert p.returncode == 0 and not p.stderr, p
    return "deliver-story run is open" in p.stdout


typed = user("<command-name>/dev-workflow:deliver-story</command-name>\n<command-args>FR-7</command-args>")
done = tool("Bash", command=FINISH)
result = user([{"type": "tool_result", "content": f"<command-name>/deliver-story</command-name> {FINISH}"}])
cases = [
    ([], False),
    ([user("what does deliver-story do?")], False),  # talking about it is not starting it
    ([result], False),  # nor is reading a file that contains the marks
    ([typed], True),
    ([user([{"type": "text", "text": typed["message"]["content"]}])], True),
    ([tool("Skill", skill="dev-workflow:deliver-story")], True),
    ([tool("Skill", skill="assess-change")], False),
    ([typed, user("change the prototype"), tool("Edit", file_path="a.js"), user("still wrong")], True),  # stays open across messages
    ([typed, result], True),
    ([typed, tool("Bash", command="grep -rn 'workflow finished: deliver-story' .")], True),
    ([typed, done], False),
    ([typed, tool("Bash", command="git status && " + FINISH)], False),
    ([typed, done, typed], True),  # a second story
]
fails = [i for i, (entries, want) in enumerate(cases) if run(entries) != want]
assert not fails, fails
assert not run([typed], "/dev-workflow:handoff"), "a slash command brings its own instructions"
for bad in ("{", json.dumps({"transcript_path": "/nope", "prompt": "x"})):
    p = subprocess.run([sys.executable, HOOK], input=bad, capture_output=True, text=True)
    assert p.returncode == 0 and not p.stdout and not p.stderr, p
# the skill must name the same command and section as the hook
assert FINISH in open(os.path.join(SKILL, "SKILL.md"), encoding="utf-8").read()
assert "## When the human speaks mid-run" in open(os.path.join(SKILL, "references", "run-rules.md"), encoding="utf-8").read()
print(f"ok: {len(cases) + 5} checks")
