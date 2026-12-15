---
name: pr-review
description: Hand a prepared local branch to the user for review in a Rex tab, where they push it and create or update the pull request themselves. Use whenever you would push, open a PR, or update an existing PR, in any GitHub repository. The agent never pushes and never creates PRs itself.
---

# Review tab: the user pushes and creates the PR

You never push and never create, edit, close, merge or comment on PRs. You prepare a local branch,
verify it, and open a review tab. The user reads the diff there, presses `p` to push with their own
credentials, and creates the PR in the browser. Treat any `gh` token as read-only.

## 1. Prepare the branch

- Work on a local branch. For scratch work, create it with `fit temp` (see the `fit` skill). A
  descriptive name like `fix-foo` is fine too. The branch name never reaches GitHub, because the tab
  pushes it as `pull/<sha>`, the user's `fit feature` naming.
- Commit under the user's git identity. Never add `Co-Authored-By`, "Generated with", or any other
  AI attribution, and no emojis, in commits, PR titles or PR bodies.
- Follow the repository's commit and PR conventions. Check the user's earlier merged PRs:
  `gh pr list -R <owner/repo> --author <user> --state merged`.
- Run the project's checks, such as tests and formatting, before you hand the branch over.

**Updating an open PR:** add commits on top of its branch. If it conflicts, merge the base branch in.
Don't rebase or force-push unless the user asks. The tab pushes fast-forward only.

**Repos without PRs:** in some repos the user commits straight to the default branch. There, commit
on that branch (not on a temp branch), and put an empty `direct` file into the spec. The tab then
pushes fast-forward to it. Known repos:

- `~/dotfiles` (LeFrosch/dotfiles, branch `main`). Commit messages: `[area] lowercase description`,
  for example `[nvim] added git workspace search`.

## 2. Write the spec

Put a spec dir inside the git dir, so it's never committed:

```sh
spec="$(git rev-parse --git-common-dir)/pr-review/<branch>"; mkdir -p "$spec"
```

| file | content |
|---|---|
| `title` | PR title (required; with `direct`, just the tab title) |
| `body` | PR body (required, except with `direct`) |
| `checks` | optional, one line each: `ok` / `fail` / `info`, what you checked, and when |
| `close` | optional, one PR number per line: PRs this one supersedes. The tab opens them so the user can close them. |
| `pr`, `push_branch` | only to update an open PR: its number and its head branch (for example `pull/<sha>`) |
| `diff_exclude` | optional pathspecs to hide from the diff pane. Default: lock files. |
| `direct` | optional, empty: the user pushes straight to the branch (default: the repo's default branch, or `push_branch`). The push is fast-forward only, with no PR and no `pull/<sha>`. |

The script detects the repository settings and writes them into the spec, where you can override
them: `remote` (push remote, default `origin`), `upstream` (the fork's parent, else the push remote),
`base_branch` (upstream default branch), `base_ref` (fetched over HTTPS), and `head` (compare-URL
prefix, empty when pushing to the upstream repo itself).

## 3. Open the tab

```sh
<this skill's dir>/scripts/pr_review.py open "$(git rev-parse --show-toplevel)" <branch> "$spec" [--no-focus]
```

(Claude Code: `~/.claude/skills/pr-review`, Antigravity: `~/.gemini/config/skills/pr-review`. Both
are the same files from `~/dotfiles`.) The script runs with the `agenttools` interpreter: the shared
library and Textual in `~/.local/share/agenttools`. If it reports a missing venv, run
`make -C ~/.local/share/agenttools`.

It opens a Rex tab with two panes. On the left is `git log -p` of the branch, without lock files, in
the user's own git pager. On the right is a small Textual app (light or dark like the system) with
the commits, files, checks and what will happen. Its footer shows only the keys that apply right now:

- `p`: push `<sha>` to `<remote>` as `pull/<sha>` (or the `push_branch`), the same as `fit feature`.
  The push runs in the real terminal, so ssh can ask for a passphrase. It refuses if the branch moved since the tab opened.
- `d`: the full diff, lock files included, in the pager. `q` goes back.
- `w`: after a push, open the pre-filled PR form in the browser (not with `direct`).
- `x`: open the superseded PRs so the user can close them.
- `q`: close the tab.

Don't type into the tab: no `rex send` or `send-key`. If the script finds no Rex session (exit code
2), give the user the `pr_review.py pane ...` command it printed, to run in their own
terminal.

Then tell the user in a few lines what the branch does, what you checked, and that the tab is open.
If you change the branch afterwards, the open tab won't push. Open a new tab.
