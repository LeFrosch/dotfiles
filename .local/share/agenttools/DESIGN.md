# agenttools design rules

Read this before you change the library (`srcs/`) or write a skill script that uses it.

1. **Native tools first.** Use the terminal tools that already exist (git, the user's pager, less,
   the browser) wherever they do the job. Write an interactive script with the TUI library (Textual)
   only when a new interaction is needed that no existing tool offers, like the push pane of the
   review tab.
2. **Simple and maintainable over fancy.** Build the smallest thing that works. No extra features,
   layers or configuration nobody asked for. Remove code rather than add it.
3. **Bindings matter.** The user lives in vim-style keys: `j`/`k` to scroll, `q` to quit. Native
   tools already respect the user's bindings and pager config, which is one more reason to prefer
   them. A TUI gets only a few single-key actions, and shows them in its footer.

What follows from that, so far:

- `srcs/` holds only shared building blocks (`proc`, `fit`, `rex`, `github`, `tui`). Skill-specific
  tools live in their skill's `scripts/` and start with `#!/usr/bin/env agenttools`.
- Textual apps derive from `tui.ToolApp`. It uses the terminal's own colors (ansi themes, light or
  dark like the system), binds `j`/`k` for movement, shows no toast notifications and has no
  command palette.
- Diffs and logs show in the user's git pager, in a separate pane, not inside a TUI.
- Python 3.9 standard library plus the pinned `requirements.txt`, one venv, `make` and `make test`.
  Tests cover the library only, not skill scripts.
- Agents never push. Pushing happens in the review tab on the user's keypress (`pr-review` skill).
