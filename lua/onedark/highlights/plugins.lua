-- lua/onedark/highlights/plugins.lua
-- Integration highlight groups for popular plugins.
-- Plugins to support:
--   [x] telescope.nvim        (transparent-aware)
--   [x] nvim-cmp
--   [x] gitsigns.nvim          → see git.lua
--   [x] nvim-tree / neo-tree  (transparent-aware)
--   [x] mini.statusline
--   [x] avante.nvim
--   [x] vim-illuminate
--   [x] indent-blankline / ibl
--   [x] which-key.nvim
--   [ ] flash.nvim              (future)

local M = {}

---@param p table palette
---@param config table merged config
---@param set fun(ns:integer, name:string, attrs:table)
function M.apply(p, config, set)
  M._telescope(p, config, set)
  M._nvim_cmp(p, set)
  M._nvim_tree(p, config, set)
  M._mini_statusline(p, set)
  M._avante(p, set)
  M._illuminate(p, set)
  M._ibl(p, set)
  M._which_key(p, set)
end

-- ── telescope.nvim ────────────────────────────────────────────────────────────
function M._telescope(p, config, set)
  local bg    = config.transparent and p.none or p.bg0
  local bg_in = config.transparent and p.none or p.bg1
  set(0, "TelescopeNormal",          { fg = p.fg2,   bg = bg })
  set(0, "TelescopeBorder",          { fg = p.fg0,   bg = bg })
  set(0, "TelescopeTitle",           { fg = p.blue,  bold = true })
  set(0, "TelescopePromptNormal",    { fg = p.fg2,   bg = bg_in })
  set(0, "TelescopePromptBorder",    { fg = p.fg0,   bg = bg_in })
  set(0, "TelescopePromptTitle",     { fg = p.blue,  bold = true })
  set(0, "TelescopePromptPrefix",    { fg = p.blue })
  set(0, "TelescopePromptCounter",   { fg = p.fg0 })
  set(0, "TelescopeResultsNormal",   { fg = p.fg2,   bg = bg })
  set(0, "TelescopeResultsBorder",   { fg = p.fg0,   bg = bg })
  set(0, "TelescopeResultsTitle",    { fg = p.fg0 })
  set(0, "TelescopeSelection",       { fg = p.fg3,   bg = p.bg2 })
  set(0, "TelescopeSelectionCaret",  { fg = p.blue,  bg = p.bg2 })
  set(0, "TelescopeMultiSelection",  { fg = p.yellow })
  set(0, "TelescopeMatching",        { fg = p.orange, bold = true })
  set(0, "TelescopePreviewNormal",   { fg = p.fg2,   bg = bg })
  set(0, "TelescopePreviewBorder",   { fg = p.fg0,   bg = bg })
  set(0, "TelescopePreviewTitle",    { fg = p.green, bold = true })
end

-- ── nvim-cmp ──────────────────────────────────────────────────────────────────
function M._nvim_cmp(p, set)
  set(0, "CmpItemAbbr",            { fg = p.fg2 })
  set(0, "CmpItemAbbrDeprecated",  { fg = p.fg0,    strikethrough = true })
  set(0, "CmpItemAbbrMatch",       { fg = p.blue,   bold = true })
  set(0, "CmpItemAbbrMatchFuzzy",  { fg = p.blue,   bold = true })
  set(0, "CmpItemMenu",            { fg = p.fg0,    italic = true })
  set(0, "CmpItemKind",            { fg = p.yellow })
  -- Per-kind colors
  set(0, "CmpItemKindText",        { fg = p.fg2 })
  set(0, "CmpItemKindMethod",      { fg = p.blue })
  set(0, "CmpItemKindFunction",    { fg = p.blue })
  set(0, "CmpItemKindConstructor", { fg = p.yellow })
  set(0, "CmpItemKindField",       { fg = p.red })
  set(0, "CmpItemKindVariable",    { fg = p.fg2 })
  set(0, "CmpItemKindClass",       { fg = p.yellow })
  set(0, "CmpItemKindInterface",   { fg = p.yellow })
  set(0, "CmpItemKindModule",      { fg = p.yellow })
  set(0, "CmpItemKindProperty",    { fg = p.red })
  set(0, "CmpItemKindUnit",        { fg = p.orange })
  set(0, "CmpItemKindValue",       { fg = p.orange })
  set(0, "CmpItemKindEnum",        { fg = p.yellow })
  set(0, "CmpItemKindKeyword",     { fg = p.purple })
  set(0, "CmpItemKindSnippet",     { fg = p.green })
  set(0, "CmpItemKindColor",       { fg = p.red })
  set(0, "CmpItemKindFile",        { fg = p.fg2 })
  set(0, "CmpItemKindReference",   { fg = p.orange })
  set(0, "CmpItemKindFolder",      { fg = p.blue })
  set(0, "CmpItemKindEnumMember",  { fg = p.cyan })
  set(0, "CmpItemKindConstant",    { fg = p.orange })
  set(0, "CmpItemKindStruct",      { fg = p.yellow })
  set(0, "CmpItemKindEvent",       { fg = p.orange })
  set(0, "CmpItemKindOperator",    { fg = p.cyan })
  set(0, "CmpItemKindTypeParameter", { fg = p.yellow })
end

-- ── nvim-tree / neo-tree ──────────────────────────────────────────────────────
function M._nvim_tree(p, config, set)
  local bg_side = config.transparent and p.none or p.bg0
  set(0, "NvimTreeNormal",          { fg = p.fg2,   bg = bg_side })
  set(0, "NvimTreeNormalFloat",     { fg = p.fg2,   bg = bg_side })
  set(0, "NvimTreeRootFolder",      { fg = p.blue,  bold = true })
  set(0, "NvimTreeFolderName",      { fg = p.blue })
  set(0, "NvimTreeFolderIcon",      { fg = p.blue })
  set(0, "NvimTreeOpenedFolderName",{ fg = p.blue,  italic = true })
  set(0, "NvimTreeEmptyFolderName", { fg = p.fg0 })
  set(0, "NvimTreeFileName",        { fg = p.fg2 })
  set(0, "NvimTreeOpenedFile",      { fg = p.fg2,   italic = true })
  set(0, "NvimTreeSpecialFile",     { fg = p.yellow, underline = true })
  set(0, "NvimTreeSymlink",         { fg = p.cyan })
  set(0, "NvimTreeExecFile",        { fg = p.green })
  set(0, "NvimTreeWindowPicker",    { fg = p.bg1,   bg = p.blue })
  -- Git decorations in nvim-tree
  set(0, "NvimTreeGitDirty",        { fg = p.yellow })
  set(0, "NvimTreeGitStaged",       { fg = p.green })
  set(0, "NvimTreeGitMerge",        { fg = p.red })
  set(0, "NvimTreeGitRenamed",      { fg = p.orange })
  set(0, "NvimTreeGitNew",          { fg = p.green })
  set(0, "NvimTreeGitDeleted",      { fg = p.red })
  set(0, "NvimTreeGitIgnored",      { fg = p.fg0 })

  -- neo-tree
  set(0, "NeoTreeNormal",           { fg = p.fg2,   bg = bg_side })
  set(0, "NeoTreeNormalNC",         { fg = p.fg2,   bg = bg_side })
  set(0, "NeoTreeRootName",         { fg = p.blue,  bold = true })
  set(0, "NeoTreeDirectoryName",    { fg = p.blue })
  set(0, "NeoTreeDirectoryIcon",    { fg = p.blue })
  set(0, "NeoTreeFileName",         { fg = p.fg2 })
  set(0, "NeoTreeFileNameOpened",   { fg = p.fg2,   italic = true })
  set(0, "NeoTreeSymbolicLinkTarget", { fg = p.cyan })
  set(0, "NeoTreeGitAdded",         { fg = p.green })
  set(0, "NeoTreeGitConflict",      { fg = p.red })
  set(0, "NeoTreeGitDeleted",       { fg = p.red })
  set(0, "NeoTreeGitIgnored",       { fg = p.fg0 })
  set(0, "NeoTreeGitModified",      { fg = p.yellow })
  set(0, "NeoTreeGitUnstaged",      { fg = p.orange })
  set(0, "NeoTreeGitUntracked",     { fg = p.orange })
  set(0, "NeoTreeGitStaged",        { fg = p.green })
  set(0, "NeoTreeFloatBorder",      { link = "FloatBorder" })
  set(0, "NeoTreeFloatTitle",       { link = "FloatTitle" })
end

-- ── mini.statusline ───────────────────────────────────────────────────────────
function M._mini_statusline(p, set)
  -- Mode sections (colored bg blocks)
  set(0, "MiniStatuslineModeNormal",  { fg = p.bg1, bg = p.green,  bold = true })
  set(0, "MiniStatuslineModeInsert",  { fg = p.bg1, bg = p.blue,   bold = true })
  set(0, "MiniStatuslineModeVisual",  { fg = p.bg1, bg = p.purple, bold = true })
  set(0, "MiniStatuslineModeReplace", { fg = p.bg1, bg = p.red,    bold = true })
  set(0, "MiniStatuslineModeCommand", { fg = p.bg1, bg = p.yellow, bold = true })
  set(0, "MiniStatuslineModeOther",   { fg = p.bg1, bg = p.cyan,   bold = true })
  -- Info sections (inherit StatusLine bg)
  set(0, "MiniStatuslineDevinfo",     { fg = p.fg1, bg = p.bg3 })
  set(0, "MiniStatuslineFilename",    { fg = p.fg2, bg = p.bg3 })
  set(0, "MiniStatuslineFileinfo",    { fg = p.fg1, bg = p.bg3 })
  set(0, "MiniStatuslineInactive",    { fg = p.fg0, bg = p.bg2 })
end

-- ── avante.nvim ───────────────────────────────────────────────────────────────
function M._avante(p, set)
  -- Section bars (WinBar-based) — dimmed, not intrusive
  set(0, "AvanteTitle",                 { fg = p.fg1,   bg = p.none,   bold = true })
  set(0, "AvanteReversedTitle",         { fg = p.fg0,   bg = p.none })
  set(0, "AvanteSubtitle",              { fg = p.fg0,   bg = p.none,   bold = true })
  set(0, "AvanteReversedSubtitle",      { fg = p.fg0,   bg = p.none })
  set(0, "AvanteThirdTitle",            { fg = p.fg0,   bg = p.none,   bold = true })
  set(0, "AvanteReversedThirdTitle",    { fg = p.fg0,   bg = p.none })
  set(0, "AvanteNormal",                { link = "NormalFloat" })
  set(0, "AvanteBorder",                { link = "FloatBorder" })
  set(0, "AvantePopupHint",             { fg = p.fg0,   italic = true })
  -- Conflict diff markers (inline code editing)
  set(0, "AvanteConflictCurrent",       { bg = p.diff_delete })
  set(0, "AvanteConflictIncoming",      { bg = p.diff_add })
  set(0, "AvanteConflictCurrentLabel",  { fg = p.bg1, bg = p.red,   bold = true })
  set(0, "AvanteConflictIncomingLabel", { fg = p.bg1, bg = p.green, bold = true })
  set(0, "AvanteConflictAncestor",      { bg = p.diff_change })
  set(0, "AvanteConflictAncestorLabel", { fg = p.bg1, bg = p.orange, bold = true })
end

-- ── vim-illuminate ─────────────────────────────────────────────────────────────
function M._illuminate(p, set)
  set(0, "IlluminatedWordText",  { bg = p.bg3 })
  set(0, "IlluminatedWordRead",  { bg = p.bg3 })
  set(0, "IlluminatedWordWrite", { bg = p.bg3, bold = true })
end

-- ── indent-blankline / ibl ─────────────────────────────────────────────────────
function M._ibl(p, set)
  set(0, "IblIndent",        { fg = p.bg3 })
  set(0, "IblScope",         { fg = p.fg0 })
  set(0, "IblWhitespace",    { fg = p.bg3 })
  -- legacy indent-blankline v2
  set(0, "IndentBlanklineChar",         { fg = p.bg3 })
  set(0, "IndentBlanklineContextChar",  { fg = p.fg0 })
end

-- ── which-key.nvim ─────────────────────────────────────────────────────────────
function M._which_key(p, set)
  set(0, "WhichKey",          { fg = p.blue })
  set(0, "WhichKeyGroup",     { fg = p.purple })
  set(0, "WhichKeySeparator", { fg = p.fg0 })
  set(0, "WhichKeyDesc",      { fg = p.fg2 })
  set(0, "WhichKeyFloat",     { bg = p.bg0 })
  set(0, "WhichKeyBorder",    { link = "FloatBorder" })
  set(0, "WhichKeyValue",     { fg = p.fg0, italic = true })
end

return M
