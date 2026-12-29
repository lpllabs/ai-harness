#!/usr/bin/env bash
# Builds the project: taskboard on main, FR-007 delivered and committed on story/FR-007, and a local bare remote as origin.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
g() { git -c user.name=eval -c user.email=eval@example.com "$@"; }
cp -R "$here/../files/taskboard/." .
git init -q -b main && echo ".remote.git" >> .git/info/exclude && git add -A && g commit -q -m base
git init -q --bare .remote.git && git remote add origin "$PWD/.remote.git" && git push -q origin main
git checkout -q -b story/FR-007
cp -R "$here/../files/gate2-change-overlay/." .
printf -- '- CI: none; deploy on push? no\n' >> .claude/deliver-story.md
git add -A && g commit -q -m "FR-007: hide done tasks after 30 days"
