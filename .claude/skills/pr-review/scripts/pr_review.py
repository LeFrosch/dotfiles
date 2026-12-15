#!/usr/bin/env agenttools
"""Review tab for a prepared local branch: the user pushes and creates the PR, the agent never does.

    pr_review.py open <repo> <branch> <spec-dir> [--no-focus]   agent: open the review tab
    pr_review.py pane <repo> <branch> <spec-dir>                runs inside the tab

Runs with the agenttools interpreter (shared library + Textual, ~/.local/share/agenttools).

spec-dir files: title, body (required); checks, close, pr, push_branch, diff_exclude (optional);
direct (optional, empty): push straight to push_branch (default: the base branch), no PR. For repos
where the user commits to the default branch, like their dotfiles.
`open` detects the repository settings and writes them into spec-dir when missing: remote,
upstream, base_branch, base_ref, head (compare-URL head prefix, empty = same repo).
"""
from __future__ import annotations

import os
import shlex
import subprocess
import sys
import urllib.parse
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from rich.syntax import Syntax
from rich.text import Text
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, VerticalScroll
from textual.widgets import Footer, Header, Static

import fit
import github
import rex
from proc import run

DEFAULT_EXCLUDES = ["*.lock", "maven_install.json", "*-lock.json", "*-lock.yaml"]


class Spec:
    def __init__(self, path):
        self.path = Path(path).resolve()

    def get(self, name: str, default: str = "") -> str:
        f = self.path / name
        return f.read_text().strip() if f.exists() else default

    def has(self, name: str) -> bool:
        return (self.path / name).exists()

    def set(self, name: str, value: str) -> None:
        (self.path / name).write_text(value + "\n" if value else "")


def detect_settings(spec: Spec, repo: str) -> None:
    """Fill in remote, upstream, base_branch, base_ref and head, keeping the ones already set."""
    if not spec.has("remote"):
        spec.set("remote", "origin")
    origin = github.slug(run("git", "remote", "get-url", spec.get("remote"), cwd=repo))
    if not spec.has("upstream"):
        spec.set("upstream", github.parent(origin) or origin)
    upstream = spec.get("upstream")
    if not spec.has("base_branch"):
        spec.set("base_branch", github.default_branch(upstream))
    base_branch = spec.get("base_branch")
    if not spec.has("base_ref"):  # over HTTPS, so no ssh key is needed
        ref = f"refs/remotes/pr-review/{base_branch}"
        try:
            run("git", "fetch", "-q", f"https://github.com/{upstream}.git", f"+refs/heads/{base_branch}:{ref}", cwd=repo)
        except RuntimeError:  # e.g. a private repo: fall back to the remote-tracking branch
            ref = f"{spec.get('remote')}/{base_branch}"
        spec.set("base_ref", ref)
    if not spec.has("head"):
        owner, name = origin.split("/", 1)
        spec.set("head", "" if origin == upstream else f"{owner}:{name}:")


@dataclass
class Review:
    """Everything the review pane shows and does, loaded from the spec and git."""
    repo: str
    local_branch: str
    spec: Spec
    sha: str
    branch: str
    title: str
    body: str
    checks: str
    close_prs: list[str]
    existing_pr: str
    remote: str
    upstream: str
    base_branch: str
    base: str
    head: str
    direct: bool = False
    excludes: list[str] = field(default_factory=list)

    @classmethod
    def load(cls, repo: str, local_branch: str, spec_dir) -> "Review":
        spec = Spec(spec_dir)
        sha = run("git", "rev-parse", f"refs/heads/{local_branch}", cwd=repo)
        base_branch = spec.get("base_branch", "main")
        excludes = spec.get("diff_exclude").splitlines() if spec.has("diff_exclude") else DEFAULT_EXCLUDES
        direct = spec.has("direct")
        return cls(
            repo=repo, local_branch=local_branch, spec=spec, sha=sha, direct=direct,
            branch=spec.get("push_branch", base_branch if direct else fit.feature_name(sha)),
            title=spec.get("title"), body=spec.get("body"), checks=spec.get("checks"),
            close_prs=spec.get("close").split(), existing_pr=spec.get("pr"),
            remote=spec.get("remote", "origin"), upstream=spec.get("upstream"),
            base_branch=base_branch, base=spec.get("base_ref", f"origin/{base_branch}"),
            head=spec.get("head"), excludes=[e for e in excludes if e.strip()],
        )

    def git(self, *args: str) -> str:
        return run("git", *args, cwd=self.repo)

    def commits(self) -> str:
        return self.git("log", "--reverse", "--format=%h %s (%an)", f"{self.base}..{self.sha}")

    def stat(self) -> str:
        """One line per file, +added -removed path (narrow-pane friendly, unlike --stat)."""
        lines = []
        for row in self.git("diff", "--numstat", f"{self.base}...{self.sha}").splitlines():
            added, removed, path = row.split("\t", 2)
            lines.append(f"+{added:<5} -{removed:<5} {path}")
        return "\n".join(lines)

    def diff(self, include_excluded: bool = False) -> str:
        pathspecs = [] if include_excluded else ["--", "."] + [f":!{p}" for p in self.excludes]
        return self.git("log", "-p", "--reverse", f"{self.base}..{self.sha}", *pathspecs)

    def moved(self) -> bool:
        return self.git("rev-parse", f"refs/heads/{self.local_branch}") != self.sha

    def compare_url(self) -> str:
        q = urllib.parse.urlencode({"expand": "1", "title": self.title, "body": self.body}, quote_via=urllib.parse.quote)
        return f"https://github.com/{self.upstream}/compare/{self.base_branch}...{self.head}{self.branch}?{q}"

    def find_pr(self) -> str:
        return run("gh", "pr", "list", "-R", self.upstream, "--head", self.branch, "--state", "open",
                   "--json", "number", "--jq", ".[0].number // empty", check=False)


class ReviewApp(App):
    """Diff on the left, what will happen on the right, one key per step: p, w, x, q."""

    CSS = """
    #diff { width: 3fr; border-right: solid $panel; }
    #info { width: 2fr; padding: 0 1; }
    """
    BINDINGS = [
        Binding("p", "push", "Push"),
        Binding("w", "web", "Open PR form"),
        Binding("x", "close_superseded", "Open superseded PRs"),
        Binding("d", "toggle_excluded", "Lock files"),
        Binding("q", "quit", "Close"),
    ]

    def __init__(self, review: Review, push: Callable[[Review], bool] | None = None,
                 open_url: Callable[[str], None] = github.open_in_browser):
        super().__init__()
        self.review = review
        self.state = "new"  # new -> pushed -> done
        self.show_excluded = False
        self.new_pr = review.existing_pr
        self._push = push or self.push_in_terminal
        self._open_url = open_url

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal():
            with VerticalScroll(id="diff"):
                yield Static(id="diff-text")
            with VerticalScroll(id="info"):
                yield Static(id="info-text")
        yield Footer()

    def on_mount(self) -> None:
        self.title = self.review.title
        self.sub_title = f"{self.review.local_branch} -> {self.review.remote} {self.review.branch}"
        self.render_diff()
        self.render_info()

    def render_diff(self) -> None:
        text = self.review.diff(include_excluded=self.show_excluded) or "(no changes)"
        self.query_one("#diff-text", Static).update(Syntax(text, "diff", theme="ansi_dark", word_wrap=False))

    def render_info(self) -> None:
        r = self.review
        t = Text()
        t.append("Commits", style="bold")
        t.append(f"  on {r.base_branch} {r.git('rev-parse', '--short', r.base)}\n")
        t.append(r.commits() + "\n\n")
        t.append("Files\n", style="bold")
        t.append(r.stat() + "\n")
        if r.checks:
            t.append("\nChecks\n", style="bold")
            for line in r.checks.splitlines():
                style = {"ok": "green", "fail": "red"}.get(line.split(" ", 1)[0], "")
                t.append(line + "\n", style=style)
        if r.direct:
            t.append("\nPush\n", style="bold")
            t.append(f"push    {r.sha[:9]} to {r.remote} {r.branch} (direct, fast-forward, no PR)\n")
            t.append(f"\nstate: {self.state}\n", style="dim")
            self.query_one("#info-text", Static).update(t)
            return
        t.append("\nPR\n", style="bold")
        t.append(f"push    {r.remote} {r.branch}\n")
        t.append(f"updates #{r.existing_pr} (no new PR)\n" if r.existing_pr else f"into    {r.upstream}:{r.base_branch}\n")
        t.append(f"title   {r.title}\n")
        t.append("body    " + "\n        ".join(r.body.splitlines() or [""]) + "\n")
        if r.close_prs:
            t.append(f"then    close {' '.join('#' + n for n in r.close_prs)} (superseded)\n")
        t.append(f"\nstate: {self.state}\n", style="dim")
        self.query_one("#info-text", Static).update(t)

    def check_action(self, action: str, parameters) -> bool | None:
        if action == "push":
            return self.state == "new"
        if action == "web":
            return self.state == "pushed" and not self.review.direct
        if action == "close_superseded":
            return self.state == "done" and bool(self.review.close_prs)
        return True

    def set_state(self, state: str) -> None:
        self.state = state
        self.refresh_bindings()
        self.render_info()

    def push_in_terminal(self, review: Review) -> bool:
        """git push in the real terminal, so ssh can ask for a passphrase. Then back to the app."""
        with self.suspend():
            print(f"$ git push {review.remote} {review.sha}:refs/heads/{review.branch}\n")
            if review.direct:  # plain fast-forward push, no pull/<sha> branch
                pushed = subprocess.run(["git", "push", review.remote, f"{review.sha}:refs/heads/{review.branch}"],
                                        cwd=review.repo).returncode == 0
            else:
                pushed = fit.feature(review.repo, review.sha, remote=review.remote, branch=review.branch)
            input(f"\n{'Pushed' if pushed else 'Push FAILED'}. Press Enter to return to the review ")
        return pushed

    def action_push(self) -> None:
        if self.review.moved():
            self.notify(f"{self.review.local_branch} changed since this tab opened. Not pushing. "
                        "Close the tab and ask for a new one.", severity="error", timeout=10)
            return
        if self._push(self.review):
            self.notify("Pushed.")
            self.set_state("done" if self.review.existing_pr or self.review.direct else "pushed")
        else:
            self.notify("Push failed.", severity="error")

    def action_web(self) -> None:
        self._open_url(self.review.compare_url())
        self.notify("Opened the pre-filled PR form. Create the PR there.")
        self.set_state("done")

    def action_close_superseded(self) -> None:
        if not self.new_pr:
            self.new_pr = self.review.find_pr()
        for n in self.review.close_prs:
            self._open_url(f"https://github.com/{self.review.upstream}/pull/{n}")
        hint = f" Close with: Superseded by #{self.new_pr}" if self.new_pr else ""
        self.notify(f"Opened {' '.join('#' + n for n in self.review.close_prs)}.{hint}", timeout=15)
        self.review.close_prs = []
        self.set_state("done")

    def action_toggle_excluded(self) -> None:
        self.show_excluded = not self.show_excluded
        self.render_diff()
        self.notify("Showing lock files." if self.show_excluded else "Hiding lock files.")


def open_review(repo: str, branch: str, spec_dir: str, focus: bool = True) -> str:
    """Detect settings, then open a Rex tab running the review pane. Returns the window id."""
    repo = str(Path(repo).resolve())
    spec = Spec(spec_dir)
    if not fit.has_branch(branch, cwd=repo):
        raise RuntimeError(f"no local branch {branch}")
    for f in ("title",) if spec.has("direct") else ("title", "body"):
        if not spec.get(f):
            raise RuntimeError(f"missing {spec.path / f}")
    detect_settings(spec, repo)
    command = [os.environ.get("AGENTTOOLS", "agenttools"), str(Path(__file__).resolve()), "pane", repo, branch, str(spec.path)]
    try:
        return rex.open_tab(f"PR: {spec.get('title').splitlines()[0][:40]}", repo, command, focus=focus)
    except RuntimeError:
        print("No Rex session to open the review in. Run this in your terminal:\n  "
              + " ".join(shlex.quote(a) for a in command), file=sys.stderr)
        raise SystemExit(2)


def run_pane(repo: str, branch: str, spec_dir: str) -> None:
    ReviewApp(Review.load(str(Path(repo).resolve()), branch, spec_dir)).run()
    rex.close_own_tab()


def main(argv: list[str]) -> None:
    if len(argv) >= 4 and argv[0] == "open":
        print(open_review(argv[1], argv[2], argv[3], focus="--no-focus" not in argv[4:]))
    elif len(argv) == 4 and argv[0] == "pane":
        run_pane(argv[1], argv[2], argv[3])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except RuntimeError as e:
        raise SystemExit(f"pr_review: {e}")
