"""The parts of the `fit` git wrapper (~/.local/bin/fit) that agents and tools use.

temp:    new scratch branch temp/<40-char hash>, like `fit temp`
feature: push a commit as pull/<sha> and keep a local branch of that name, like `fit feature`.
         It pushes, so only call it after the user asked (the pr-review tab after `p`).
"""
from __future__ import annotations

import hashlib
import subprocess
import time

from proc import ok, run


def has_branch(name: str, cwd=None) -> bool:
    return ok("git", "rev-parse", "--verify", "--quiet", f"refs/heads/{name}", cwd=cwd)


def temp_name() -> str:
    return "temp/" + hashlib.sha256(str(time.time_ns()).encode()).hexdigest()[:40]


def temp(cwd=None, start: str = "HEAD", checkout: bool = True) -> str:
    """Create temp/<hash> at start, check it out unless checkout=False, return its name."""
    name = temp_name()
    if checkout:
        run("git", "checkout", "-q", "-b", name, start, cwd=cwd)
    else:
        run("git", "branch", name, start, cwd=cwd)
    return name


def feature_name(sha: str) -> str:
    return f"pull/{sha}"


def feature(cwd, sha: str, remote: str = "origin", branch: str | None = None) -> bool:
    """Push sha to remote as branch (default pull/<sha>) and keep a local branch of the same name.

    The local branch is created, or moved forward only. git's output goes to the terminal.
    """
    branch = branch or feature_name(sha)
    if subprocess.run(["git", "push", remote, f"{sha}:refs/heads/{branch}"], cwd=cwd).returncode:
        return False
    if not has_branch(branch, cwd=cwd):
        ok("git", "branch", branch, sha, cwd=cwd)
    elif ok("git", "merge-base", "--is-ancestor", f"refs/heads/{branch}", sha, cwd=cwd):
        ok("git", "branch", "-f", branch, sha, cwd=cwd)
    return True
