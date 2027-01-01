#!/usr/bin/env python3
"""Frozen copy of a run's code (uncommitted changes included), so it can be tested and reviewed while the coder goes on.

Usage: freeze.py <story_folder> <copies_dir> <code repo> [<code repo> ...]
Writes <copies_dir>/<repo name> (a detached git worktree; ignored files such as node_modules stay when it is frozen again),
appends the code's id and repos to <story_folder>/frozen.txt and prints `code:<id>`. ALL-PASSED and DESIGN-OK final must name
that id, and the `delivered` gate fails when the code is no longer what was frozen last.
Never freeze into a copy that someone is still testing or reading. Keep copies_dir outside <worktrees_dir>/<STORY>/.
"""
import os, shutil, subprocess, sys, tempfile
from pathlib import Path

from check_gate import code_id


def git(repo, *args, env=None):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, env={**os.environ, **(env or {})})
    if r.returncode:
        sys.exit(f"freeze: git {args[0]} failed in {repo}: {r.stderr.strip()}")
    return r.stdout.strip()


def snapshot(repo):
    """A commit of the working tree that no branch points to; the repo's own index stays as it is."""
    with tempfile.TemporaryDirectory() as tmp:
        index = Path(tmp) / "index"
        own = Path(repo, git(repo, "rev-parse", "--git-path", "index"))
        if own.exists():
            shutil.copy(own, index)
        env = {"GIT_INDEX_FILE": str(index)}
        git(repo, "add", "-A", env=env)
        tree = git(repo, "write-tree", env=env)
    return git(repo, "-c", "user.name=freeze", "-c", "user.email=freeze@localhost", "commit-tree", tree, "-p", "HEAD", "-m", "frozen copy")


def freeze(folder, copies, repos):
    repos = [Path(r).resolve() for r in repos]
    dests = [Path(copies).resolve() / r.name for r in repos]
    if len(set(dests)) < len(dests):
        sys.exit("freeze: two repos have the same folder name")
    for repo, dest in zip(repos, dests):
        if dest.exists():
            common = [Path(p, git(p, "rev-parse", "--git-common-dir")).resolve() for p in (repo, dest)]
            on_branch = subprocess.run(["git", "-C", str(dest), "symbolic-ref", "-q", "HEAD"], capture_output=True).returncode == 0
            if dest == repo or common[0] != common[1] or on_branch or Path(git(dest, "rev-parse", "--show-toplevel")).resolve() != dest:
                sys.exit(f"freeze: {dest} is not a frozen copy of {repo}, left alone")  # the clean below would delete work
    for repo, dest in zip(repos, dests):
        commit = snapshot(repo)
        if dest.exists():
            git(dest, "checkout", "-q", "-f", "--detach", commit)
            git(dest, "clean", "-fdq")
        else:
            git(repo, "worktree", "add", "-q", "--detach", str(dest), commit)
    now = code_id(repos)
    if code_id(dests) != now:
        sys.exit("freeze: the code changed while it was copied; stop editing and freeze again")
    with open(Path(folder) / "frozen.txt", "a") as f:
        f.write("\t".join([now, *(os.path.relpath(r, Path(folder).resolve()) for r in repos)]) + "\n")
    return now


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    print("code:" + freeze(sys.argv[1], sys.argv[2], sys.argv[3:]))
