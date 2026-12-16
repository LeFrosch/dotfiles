local colors = require('gruvbox').palette

require('gruvbox').setup {
  transparent_mode = true,
  overrides = {
    -- Dialog
    NormalDialog = {
      link = 'GruvboxFg0',
    },
    FloatBorder = {
      link = 'GruvboxFg2',
    },

    -- Mason
    MasonNormal = {
      link = 'NormalDialog',
    },

    -- Telescope
    TelescopeNormal = {
      link = 'NormalDialog',
    },
    TelescopeBorder = {
      link = 'FloatBorder',
    },
    TelescopeResultsBorder = {
      link = 'FloatBorder',
    },
    TelescopePromptBorder = {
      link = 'FloatBorder',
    },
    TelescopePreviewBorder = {
      link = 'FloatBorder',
    },
    TelescopePreviewDirectory = {
      link = 'GruvboxBlue',
    },

    -- Popups
    NormalPopup = {
      bg = colors.dark1,
      fg = colors.light0,
    },

    -- Hover Documentation
    NormalFloat = {
      link = 'NormalPopup',
    },

    -- Go
    ['@constructor.go'] = {
      link = '@function.call.go'
    }
  }
}

local function apply_colorscheme()
  vim.cmd.colorscheme(vim.o.background == 'light' and 'wildcharm' or 'gruvbox')
end

vim.api.nvim_create_autocmd('OptionSet', {
  pattern = 'background',
  callback = apply_colorscheme,
})

apply_colorscheme()
