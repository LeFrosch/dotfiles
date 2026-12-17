local M = {}

M.agent = vim.g.prompt_agent

-- settings
function M.setup()
  if not M.agent then
    return
  end

  vim.o.wrap = true
  vim.o.linebreak = true

  vim.api.nvim_create_autocmd('VimEnter', {
    callback = function()
      vim.bo.filetype = 'markdown'
    end,
  })
end

-- mentions
local function mention(entry)
  local path = vim.fn.fnamemodify(entry.path or entry.filename or entry.value, ':.')
  if entry.lnum then
    path = path .. '#L' .. entry.lnum
  end
  if path:find('%s') then
    path = '"' .. path .. '"'
  end
  return '@' .. path
end

local function insert_selected_mentions(prompt_bufnr)
  local action_state = require('telescope.actions.state')

  local entries = action_state.get_current_picker(prompt_bufnr):get_multi_selection()
  if #entries == 0 then
    entries = { action_state.get_selected_entry() }
  end
  require('telescope.actions').close(prompt_bufnr)

  if #entries == 0 then
    return
  end

  local mentions = {}
  for _, entry in ipairs(entries) do
    local text = mention(entry)
    if not vim.tbl_contains(mentions, text) then
      table.insert(mentions, text)
    end
  end
  vim.api.nvim_put({ table.concat(mentions, ' ') .. ' ' }, 'c', true, true)
end

function M.mention_picker(picker)
  if not M.agent then
    return picker
  end

  return function(opts)
    opts.attach_mappings = function()
      require('telescope.actions').select_default:replace(insert_selected_mentions)
      return true
    end
    picker(opts)
  end
end

return M
