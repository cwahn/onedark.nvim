-- lua/onedark/highlights/editor.lua
-- Core editor UI highlight groups.

local M = {}

---@param p table palette
---@param config table merged config
---@param set fun(ns:integer, name:string, attrs:table)
function M.apply(p, config, set)

  -- ── Base ──────────────────────────────────────────────────────────────────
  local bg_main  = config.transparent and p.none or p.bg1
  local bg_dark  = config.transparent and p.none or p.bg0
  set(0, "Normal",          { fg = p.fg2,  bg = bg_main })
  set(0, "NormalFloat",     { fg = p.fg2,  bg = bg_dark })
  set(0, "NormalNC",        { fg = p.fg1,  bg = bg_main })

  -- ── Cursor / Line ─────────────────────────────────────────────────────────
  set(0, "Cursor",          { fg = p.bg1,  bg = p.cursor })
  set(0, "CursorIM",        { fg = p.bg1,  bg = p.cursor })
  set(0, "TermCursor",      { link = "Cursor" })
  set(0, "CursorLine",      { bg = p.bg3 })
  set(0, "CursorColumn",    { bg = p.bg3 })
  set(0, "ColorColumn",     { bg = p.bg3 })

  -- ── Line Numbers ──────────────────────────────────────────────────────────
  set(0, "LineNr",          { fg = p.fg0 })
  set(0, "CursorLineNr",    { fg = p.fg2,  bold = true })
  set(0, "LineNrAbove",     { fg = p.fg0 })
  set(0, "LineNrBelow",     { fg = p.fg0 })

  -- ── Selection ─────────────────────────────────────────────────────────────
  set(0, "Visual",          { bg = p.bg3 })
  set(0, "VisualNOS",       { bg = p.bg3 })

  -- ── Search ────────────────────────────────────────────────────────────────
  set(0, "Search",          { fg = p.bg1,  bg = p.yellow })
  set(0, "IncSearch",       { fg = p.bg1,  bg = p.orange })
  set(0, "Substitute",      { fg = p.bg1,  bg = p.red })
  set(0, "CurSearch",       { link = "IncSearch" })

  -- ── Window / Layout ───────────────────────────────────────────────────────
  set(0, "WinSeparator",    { fg = p.bg0 })
  set(0, "VertSplit",       { link = "WinSeparator" })  set(0, "WinBar",          { fg = p.fg0,  bg = p.none })
  set(0, "WinBarNC",        { fg = p.fg0,  bg = p.none })  set(0, "EndOfBuffer",     { fg = p.bg1 })
  set(0, "NonText",         { fg = p.fg0 })
  set(0, "Whitespace",      { fg = p.fg0 })
  set(0, "SpecialKey",      { fg = p.fg0 })
  set(0, "Conceal",         { fg = p.fg0 })

  -- ── Popup Menu (completion) ───────────────────────────────────────────────
  set(0, "Pmenu",           { fg = p.fg2,  bg = p.bg0 })
  set(0, "PmenuSel",        { fg = p.bg1,  bg = p.blue })
  set(0, "PmenuSbar",       { bg = p.bg2 })
  set(0, "PmenuThumb",      { bg = p.fg1 })

  -- ── Float Border ─────────────────────────────────────────────────────────
  local bg_float = config.transparent and p.none or p.bg0
  set(0, "FloatBorder",     { fg = p.fg0,  bg = bg_float })
  set(0, "FloatTitle",      { fg = p.blue, bg = bg_float, bold = true })

  -- ── Status Line ───────────────────────────────────────────────────────────
  set(0, "StatusLine",      { fg = p.fg2,  bg = p.bg3 })
  set(0, "StatusLineNC",    { fg = p.fg0,  bg = p.bg2 })

  -- ── Tab Line ──────────────────────────────────────────────────────────────
  set(0, "TabLine",         { fg = p.fg1,  bg = p.bg0 })
  set(0, "TabLineSel",      { fg = p.fg2,  bg = p.bg1, bold = true })
  set(0, "TabLineFill",     { bg = p.bg0 })

  -- ── Sign Column ───────────────────────────────────────────────────────────
  set(0, "SignColumn",      { fg = p.fg0,  bg = p.none })

  -- ── Fold ──────────────────────────────────────────────────────────────────
  set(0, "Folded",          { fg = p.fg0,  bg = p.bg2,  italic = true })
  set(0, "FoldColumn",      { fg = p.fg0,  bg = p.none })

  -- ── Match / Bracket ───────────────────────────────────────────────────────
  set(0, "MatchParen",      { fg = p.orange, bold = true, underline = true })

  -- ── Messages / Command line ───────────────────────────────────────────────
  set(0, "ModeMsg",         { fg = p.fg2,  bold = true })
  set(0, "MsgArea",         { fg = p.fg2 })
  set(0, "MoreMsg",         { fg = p.green })
  set(0, "WarningMsg",      { fg = p.warning })
  set(0, "ErrorMsg",        { fg = p.error })
  set(0, "Question",        { fg = p.blue })

  -- ── Wild Menu (command-mode completion) ───────────────────────────────────
  set(0, "WildMenu",        { fg = p.bg1,  bg = p.blue })

  -- ── Title ─────────────────────────────────────────────────────────────────
  set(0, "Title",           { fg = p.blue, bold = true })

  -- ── Directory ─────────────────────────────────────────────────────────────
  set(0, "Directory",       { fg = p.blue })

  -- ── Spell ─────────────────────────────────────────────────────────────────
  set(0, "SpellBad",        { sp = p.error,   undercurl = true })
  set(0, "SpellCap",        { sp = p.warning, undercurl = true })
  set(0, "SpellRare",       { sp = p.info,    undercurl = true })
  set(0, "SpellLocal",      { sp = p.hint,    undercurl = true })

  -- ── Quickfix / Location List ──────────────────────────────────────────────
  set(0, "QuickFixLine",    { bg = p.bg2 })

end

return M
