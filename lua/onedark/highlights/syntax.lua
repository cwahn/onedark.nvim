-- lua/onedark/highlights/syntax.lua
-- Legacy Vim syntax highlight groups.
-- Treesitter groups in treesitter.lua link into these where possible.

local M = {}

---@param p table palette
---@param config table merged config
---@param set fun(ns:integer, name:string, attrs:table)
function M.apply(p, config, set)

  -- ── Comments ──────────────────────────────────────────────────────────────
  set(0, "Comment",        { fg = p.fg0,   italic = config.italic_comments })
  set(0, "SpecialComment", { fg = p.fg0,   italic = config.italic_comments })

  -- ── Constants ─────────────────────────────────────────────────────────────
  set(0, "Constant",       { fg = p.orange })
  set(0, "String",         { fg = p.green })
  set(0, "Character",      { fg = p.green })
  set(0, "Number",         { fg = p.orange })
  set(0, "Float",          { fg = p.orange })
  set(0, "Boolean",        { fg = p.orange })

  -- ── Identifiers ───────────────────────────────────────────────────────────
  set(0, "Identifier",     { fg = p.red })
  set(0, "Function",       { fg = p.blue })

  -- ── Statements ────────────────────────────────────────────────────────────
  set(0, "Statement",      { fg = p.purple, bold = true })
  set(0, "Conditional",    { fg = p.purple, italic = config.italic_keywords })
  set(0, "Repeat",         { fg = p.purple, italic = config.italic_keywords })
  set(0, "Label",          { fg = p.red })
  set(0, "Operator",       { fg = p.cyan })
  set(0, "Keyword",        { fg = p.purple, italic = config.italic_keywords })
  set(0, "Exception",      { fg = p.purple })

  -- ── Preprocessor ─────────────────────────────────────────────────────────
  set(0, "PreProc",        { fg = p.yellow })
  set(0, "Include",        { fg = p.blue })
  set(0, "Define",         { fg = p.purple })
  set(0, "Macro",          { fg = p.purple })
  set(0, "PreCondit",      { fg = p.yellow })

  -- ── Types ─────────────────────────────────────────────────────────────────
  set(0, "Type",           { fg = p.yellow })
  set(0, "StorageClass",   { fg = p.purple })
  set(0, "Structure",      { fg = p.yellow })
  set(0, "Typedef",        { fg = p.yellow })

  -- ── Special ───────────────────────────────────────────────────────────────
  set(0, "Special",        { fg = p.cyan })
  set(0, "SpecialChar",    { fg = p.orange })
  set(0, "Tag",            { fg = p.red })
  set(0, "Delimiter",      { fg = p.fg2 })
  set(0, "Debug",          { fg = p.red })

  -- ── Miscellaneous ─────────────────────────────────────────────────────────
  set(0, "Underlined",     { fg = p.blue, underline = true })
  set(0, "Ignore",         { fg = p.fg0 })
  set(0, "Error",          { fg = p.error, bold = true })
  set(0, "Todo",           { fg = p.bg1,  bg = p.yellow, bold = true })
  set(0, "Warning",        { fg = p.bg1,  bg = p.warning })

end

return M
