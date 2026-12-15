"""GitHub helpers that work with a read-only token."""
from __future__ import annotations

import re
import subprocess

from proc import run


def slug(url: str) -> str:
    """owner/repo from a GitHub remote URL (ssh or https)."""
    return re.sub(r"\.git$", "", re.sub(r"^(git@github\.com:|ssh://git@github\.com/|https://github\.com/)", "", url))


def parent(repo: str) -> str | None:
    """The repository a fork was created from, or None."""
    out = run("gh", "repo", "view", repo, "--json", "parent",
              "--jq", '.parent | select(. != null) | "\\(.owner.login)/\\(.name)"', check=False)
    return out or None


def default_branch(repo: str) -> str:
    return run("gh", "repo", "view", repo, "--json", "defaultBranchRef", "--jq", ".defaultBranchRef.name")


def open_in_browser(url: str) -> None:
    subprocess.run(["open", url], capture_output=True)
