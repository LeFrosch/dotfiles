rex.bind("ctrl+w>h", "pane.focus.left")
rex.bind("ctrl+w>l", "pane.focus.right")
rex.bind("ctrl+w>j", "pane.focus.down")
rex.bind("ctrl+w>k", "pane.focus.up")

-- Enter Vim-style copy mode to scroll/search/yank history
rex.bind("ctrl+w>[", "pane.copy_mode.enter")

-- Press Ctrl+W twice to forward Ctrl+W to the terminal
rex.bind("ctrl+w>ctrl+w", "pane.send_key", { key = "ctrl+w" })
