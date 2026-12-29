#!/usr/bin/env bash
# Builds the project: the taskboard base app plus this case's config and story, on main.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
cp -R "$here/../files/taskboard/." .
cp -R "$here/files/." .
git init -q -b main && git add -A && git -c user.name=eval -c user.email=eval@example.com commit -q -m base
