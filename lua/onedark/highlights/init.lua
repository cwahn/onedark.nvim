-- lua/onedark/highlights/init.lua
-- Orchestrates loading of all highlight modules.

local M = {}

--- Apply all highlight groups.
---@param config table Merged user config
function M.apply(config)
  local p = require("onedark.palette")
  local set = vim.api.nvim_set_hl

  require("onedark.highlights.editor").apply(p, config, set)
  require("onedark.highlights.syntax").apply(p, config, set)
  require("onedark.highlights.treesitter").apply(p, config, set)
  require("onedark.highlights.lsp").apply(p, config, set)
  require("onedark.highlights.git").apply(p, config, set)
  require("onedark.highlights.plugins").apply(p, config, set)

  -- Apply user overrides last
  for group, attrs in pairs(config.overrides or {}) do
    set(0, group, attrs)
  end
end

return M
