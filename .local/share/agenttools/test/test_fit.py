import unittest

import fit
from helpers import git, make_repo


class FitTest(unittest.TestCase):
    def test_temp_creates_and_checks_out(self):
        _, repo = make_repo()
        name = fit.temp(cwd=repo)
        self.assertRegex(name, r"^temp/[0-9a-f]{40}$")
        self.assertEqual(git(repo, "branch", "--show-current"), name)

    def test_feature_pushes_and_moves_local_branch_forward(self):
        root, repo = make_repo()
        sha = git(repo, "rev-parse", "HEAD")
        self.assertTrue(fit.feature(repo, sha))
        branch = fit.feature_name(sha)
        self.assertEqual(git(root / "origin.git", "rev-parse", branch), sha)
        self.assertTrue(fit.has_branch(branch, cwd=repo))
        git(repo, "commit", "-q", "--allow-empty", "-m", "more")
        sha2 = git(repo, "rev-parse", "HEAD")
        self.assertTrue(fit.feature(repo, sha2, branch=branch))
        self.assertEqual(git(repo, "rev-parse", branch), sha2)
