import subprocess
import tempfile
from pathlib import Path


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def make_repo():
    """A repo with main (1 commit) and work (1 commit adding a.txt and x.lock), plus a bare origin."""
    root = Path(tempfile.mkdtemp(prefix="agent-tools-test."))
    git(root, "init", "-q", "--bare", "origin.git")
    repo = root / "repo"
    git(root, "init", "-q", "-b", "main", "repo")
    git(repo, "config", "user.email", "t@example.com")
    git(repo, "config", "user.name", "Test")
    git(repo, "commit", "-q", "--allow-empty", "-m", "init")
    git(repo, "remote", "add", "origin", str(root / "origin.git"))
    git(repo, "checkout", "-q", "-b", "work")
    (repo / "a.txt").write_text("hello\n")
    (repo / "x.lock").write_text("lock\n")
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "add a")
    return root, repo
