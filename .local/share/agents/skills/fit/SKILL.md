---
name: fit
description: The user's git wrapper `fit` and its Python version in the agenttools library. Use `fit temp` to start a scratch branch. Explains the user's branch naming (`temp/<hash>` locally, `pull/<sha>` for PR branches from `fit feature`). Agents use only `temp`. `feature` pushes and is the user's.
---

# fit: temp and feature only

`fit` (`~/.local/bin/fit`, from `~/dotfiles`) wraps git. Use only these two subcommands. Leave its
other subcommands alone; they force or reset and discard work.

| command | what it does | who |
|---|---|---|
| `fit temp` | creates and checks out `temp/<40-char hash>` from HEAD | you, for every scratch branch |
| `fit feature` | pushes HEAD to `origin` as `pull/<sha>` and creates that local branch | **only the user**. The `pr-review` tab does it after they press `p`. |

The naming that follows from this:

- `temp/<hash>` is a local scratch branch. Nobody else sees it.
- `pull/<sha>` is a PR head branch on `origin` (a fork or the upstream repo). The sha is the commit
  it was first pushed at, and later commits on the PR keep the branch name.

## In Python: the agenttools library

Skill scripts use `fit` from the shared library (`~/.local/share/agenttools/srcs`), not the wrapper.
A script that starts with `#!/usr/bin/env agenttools` can import it:

```python
import fit
fit.temp(cwd=repo)                      # create and check out temp/<hash>; returns the name
fit.feature_name(sha)                   # "pull/<sha>"
fit.feature(repo, sha, remote="origin") # push + local branch, only after the user asked
```

To publish work, prepare the branch and use the `pr-review` skill.
