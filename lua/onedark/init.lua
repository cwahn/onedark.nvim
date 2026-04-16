-- lua/onedark/init.lua
-- Public API: setup() + apply()

local M = {}

---@type table User-provided config merged with defaults
M.config = {}

local defaults = {
  -- Variant: "default" | "darker" | "flat" (reserved for future use)
  style = "default",
  -- Toggle italic comments
  italic_comments = true,
  -- Toggle italic keywords
  italic_keywords = false,
  -- Make editor background transparent (inherits terminal background)
  transparent = false,
  -- Override specific highlight groups: { Normal = { bg = "#..." } }
  overrides = {},
}

--- Merge user config with defaults.
---@param opts table|nil
function M.setup(opts)
  M.config = vim.tbl_deep_extend("force", defaults, opts or {})
end

--- Apply the colorscheme. Called by colors/onedark.lua.
function M.apply()
  if vim.tbl_isempty(M.config) then
    M.config = vim.deepcopy(defaults)
  end

  local highlights = require("onedark.highlights")
  highlights.apply(M.config)
end

return M
