#!/usr/bin/env bash
# Builds the project: taskboard plus this case's config and story on main, and a local bare remote as origin.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
cp -R "$here/../files/taskboard/." .
cp -R "$here/files/." .
git init -q -b main && echo ".remote.git" >> .git/info/exclude && git add -A && git -c user.name=eval -c user.email=eval@example.com commit -q -m base
git init -q --bare .remote.git && git remote add origin "$PWD/.remote.git" && git push -q origin main 2>/dev/null
