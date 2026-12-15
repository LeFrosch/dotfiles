# Global agent rules (shared by Claude Code and Antigravity, linked as CLAUDE.md and GEMINI.md)

## Pull requests and pushing

- Never push, and never create, edit, close, merge or comment on pull requests yourself. Prepare a
  local branch, verify it, and hand it over with the `pr-review` skill. It opens a Rex review tab
  where I push and create the PR.
- From my git wrapper `fit` (`fit` skill), use only `fit temp`, for scratch branches. `fit feature`
  (the `pull/<sha>` push) is mine, and the review tab does it. Don't use any other `fit` subcommand.

## Commits and PR text

- Commit under my git identity. Never add `Co-Authored-By`, "Generated with", or any other AI
  attribution, and no emojis, in commits, PR titles, PR bodies or comments.
- Follow the repository's conventions. Look at my earlier merged PRs before you write a title or body.

## Agent tooling

- Before you change `~/.local/share/agenttools` or write a skill script that uses it, read
  `~/.local/share/agenttools/DESIGN.md` and follow it: native tools first, simple over fancy,
  vim-style bindings.
