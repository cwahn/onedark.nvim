-- Entry point for the colorscheme.
-- Neovim looks for files under colors/ when `:colorscheme onedark` is run.
vim.cmd("highlight clear")
if vim.fn.exists("syntax_on") == 1 then
  vim.cmd("syntax reset")
end
vim.g.colors_name = "onedark"

require("onedark").apply()
