require('mason-lspconfig').setup {
  automatic_installation = false,
}

require('neodev').setup()

local telescope = require('telescope.builtin')

vim.api.nvim_create_autocmd('LspAttach', {
  desc = 'LSP actions',
  group = vim.api.nvim_create_augroup('UserLspConfig', {}),
  callback = function(ev)
    local function opts(desc)
      return { desc = 'LSP: ' .. desc, buffer = ev.buf, noremap = true, silent = true }
    end

    local function search(func)
      return function()
        func { initial_mode = 'insert' }
      end
    end

    vim.keymap.set('n', '<leader>rn', vim.lsp.buf.rename, opts('[R]e[n]ame'))
    vim.keymap.set('n', '<leader>ca', vim.lsp.buf.code_action, opts('[C]ode [A]ction'))
    vim.keymap.set('n', 'gd', search(telescope.lsp_definitions), opts('[G]oto [D]efinition'))
    vim.keymap.set('n', 'gr', search(telescope.lsp_references), opts('[G]oto [R]eferences'))
    vim.keymap.set('n', 'gI', search(telescope.lsp_implementations), opts('[G]oto [I]mplementations'))
    vim.keymap.set('n', 'gD', vim.lsp.buf.declaration, opts('[G]oto [D]eclaration'))
    vim.keymap.set('n', 'K', vim.lsp.buf.hover, opts('Hover Documentation'))
    vim.keymap.set('n', '<C-k>', vim.lsp.buf.signature_help, opts('Signature Documentation'))
  end,
})

local servers = {
  -- Lua
  lua_ls = {
    Lua = {
      workspace = { checkThirdParty = false },
      telemetry = { enable = false },
    },
  },

  -- Dart
  dartls = {
    dart = {
      lineLength = 100
    }
  },

  -- Java
  jdtls = {},

  -- C
  clangd = {},

  -- Elixir
  elixirls = {
    elixirLS = {
      dialyzerEnabled = false
    }
  },

  -- Go
  gopls = {},

  -- Zig
  zls = {},

  -- Python
  pylsp = {
    pylsp = {
      plugins = {
        pycodestyle = {
          enabled = true,
          maxLineLength = 120,
        },
      },
    },
  },

  -- Haskell,
  hls = {},

  -- Starlark
  starpls = {},

  -- JetBrains LSP
  kotlin_lsp = {},
}

local capabilities = vim.lsp.protocol.make_client_capabilities()
capabilities = require('cmp_nvim_lsp').default_capabilities(capabilities)

for server, settings in pairs(servers) do
  -- cmd is a client option, not a server setting
  local cmd = settings.cmd
  settings.cmd = nil

  vim.lsp.config(server, { capabilities = capabilities, settings = settings, cmd = cmd })
  vim.lsp.enable(server)
end
