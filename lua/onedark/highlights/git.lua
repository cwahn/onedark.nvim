-- lua/onedark/highlights/git.lua
-- Built-in diff groups + gitsigns.nvim integration.

local M = {}

---@param p table palette
---@param config table merged config
---@param set fun(ns:integer, name:string, attrs:table)
function M.apply(p, config, set)

  -- ── Built-in Diff ─────────────────────────────────────────────────────────
  set(0, "DiffAdd",     { bg = p.diff_add })
  set(0, "DiffChange",  { bg = p.diff_mod })
  set(0, "DiffDelete",  { bg = p.diff_del })
  set(0, "DiffText",    { bg = p.diff_text })

  -- ── gitsigns.nvim ─────────────────────────────────────────────────────────
  -- Signs in the sign column
  set(0, "GitSignsAdd",             { fg = p.green })
  set(0, "GitSignsChange",          { fg = p.yellow })
  set(0, "GitSignsDelete",          { fg = p.red })
  set(0, "GitSignsUntracked",       { fg = p.fg0 })

  -- Line highlights (when line-blame or hunks are shown inline)
  set(0, "GitSignsAddLn",           { bg = p.diff_add })
  set(0, "GitSignsChangeLn",        { bg = p.diff_mod })
  set(0, "GitSignsDeleteLn",        { bg = p.diff_del })

  -- Word diff within changed lines
  set(0, "GitSignsAddWord",         { bg = p.diff_text })
  set(0, "GitSignsDeleteWord",      { bg = p.diff_del })

  -- Blame virtual text
  set(0, "GitSignsCurrentLineBlame",{ fg = p.fg0, italic = true })

end

return M
