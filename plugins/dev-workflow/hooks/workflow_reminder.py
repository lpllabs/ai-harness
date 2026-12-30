#!/usr/bin/env python3
"""UserPromptSubmit hook: while a deliver-story run is open, tie every new message to it.
Start mark: deliver-story typed or invoked. End mark: Claude runs the FINISH command.
Both are read from the transcript, like no_build_guard.py, so no marker file can go stale
and a resumed session still knows its run."""
import json, re, sys

from no_build_guard import CMD

FINISH = 'echo "workflow finished: deliver-story"'
FINISHED = re.compile(r"(?:^|[;&|\n])\s*" + re.escape(FINISH))
REMINDER = (
    "A deliver-story run is open in this session, and it stays open until it is marked finished. Treat this message as part of "
    "that run, not as a separate request: a change, a bug or a new wish goes through the workflow, never straight into the code. "
    "Find the current state in the story's handoff-log.md, follow \"When the human speaks mid-run\" in deliver-story's "
    "references/run-rules.md (re-read it and SKILL.md if they are no longer in your context), then go on with the run. "
    "If the message is clearly about something else, do that, then say in one line where the run stands. "
    f"When the run is closed or dropped, or the user says to leave the workflow, run exactly `{FINISH}`.")


def mark(entry):
    """True when this transcript entry opens a run, False when it finishes one, else None."""
    out = None
    content = (entry.get("message") or {}).get("content")
    blocks = content if isinstance(content, list) else [{"type": "text", "text": content or ""}]
    for b in (b for b in blocks if isinstance(b, dict)):
        inp = b.get("input") or {}
        if entry.get("type") == "user" and not entry.get("isMeta") and b.get("type") == "text":
            m = CMD.search(b.get("text") or "")
            if m and m.group(1) == "deliver-story":
                out = True
        elif entry.get("type") == "assistant" and b.get("type") == "tool_use":
            if b.get("name") == "Skill" and str(inp.get("skill", "")).split(":")[-1] == "deliver-story":
                out = True
            elif b.get("name") == "Bash" and FINISHED.search(str(inp.get("command", ""))):
                out = False
    return out


def run_open(transcript_path):
    is_open = False
    with open(transcript_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if "deliver-story" not in line:  # cheap skip: both marks contain it
                continue
            try:
                m = mark(json.loads(line))
            except ValueError:
                continue
            is_open = is_open if m is None else m
    return is_open


if __name__ == "__main__":
    try:
        event = json.load(sys.stdin)
        # a slash command brings its own instructions
        if not event.get("prompt", "").startswith("/") and run_open(event["transcript_path"]):
            print(REMINDER)
    except Exception:
        pass  # never break a session over a reminder
    sys.exit(0)
