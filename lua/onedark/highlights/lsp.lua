-- lua/onedark/highlights/lsp.lua
-- LSP semantic token groups (@lsp.type.*) and Diagnostic highlights.

local M = {}

---@param p table palette
---@param config table merged config
---@param set fun(ns:integer, name:string, attrs:table)
function M.apply(p, config, set)

  -- ── Diagnostics (signs + virtual text) ───────────────────────────────────
  set(0, "DiagnosticError",            { fg = p.error })
  set(0, "DiagnosticWarn",             { fg = p.warning })
  set(0, "DiagnosticInfo",             { fg = p.info })
  set(0, "DiagnosticHint",             { fg = p.hint })
  set(0, "DiagnosticOk",               { fg = p.ok })

  -- Virtual text
  set(0, "DiagnosticVirtualTextError", { fg = p.error,   bg = p.bg1 })
  set(0, "DiagnosticVirtualTextWarn",  { fg = p.warning, bg = p.bg1 })
  set(0, "DiagnosticVirtualTextInfo",  { fg = p.info,    bg = p.bg1 })
  set(0, "DiagnosticVirtualTextHint",  { fg = p.hint,    bg = p.bg1 })
  set(0, "DiagnosticVirtualTextOk",    { fg = p.ok,      bg = p.bg1 })

  -- Underlines
  set(0, "DiagnosticUnderlineError",   { sp = p.error,   undercurl = true })
  set(0, "DiagnosticUnderlineWarn",    { sp = p.warning, undercurl = true })
  set(0, "DiagnosticUnderlineInfo",    { sp = p.info,    undercurl = true })
  set(0, "DiagnosticUnderlineHint",    { sp = p.hint,    undercurl = true })
  set(0, "DiagnosticUnderlineOk",      { sp = p.ok,      undercurl = true })

  -- Signs
  set(0, "DiagnosticSignError",        { link = "DiagnosticError" })
  set(0, "DiagnosticSignWarn",         { link = "DiagnosticWarn" })
  set(0, "DiagnosticSignInfo",         { link = "DiagnosticInfo" })
  set(0, "DiagnosticSignHint",         { link = "DiagnosticHint" })

  -- Floating window
  set(0, "DiagnosticFloatingError",    { link = "DiagnosticError" })
  set(0, "DiagnosticFloatingWarn",     { link = "DiagnosticWarn" })
  set(0, "DiagnosticFloatingInfo",     { link = "DiagnosticInfo" })
  set(0, "DiagnosticFloatingHint",     { link = "DiagnosticHint" })

  -- ── LSP References ────────────────────────────────────────────────────────
  set(0, "LspReferenceText",           { bg = p.bg3 })
  set(0, "LspReferenceRead",           { bg = p.bg3 })
  set(0, "LspReferenceWrite",          { bg = p.bg3, bold = true })
  set(0, "LspSignatureActiveParameter",{ fg = p.orange, bold = true, underline = true })
  set(0, "LspInlayHint",               { fg = p.fg0,   bg = p.bg2,  italic = true })
  set(0, "LspCodeLens",                { fg = p.fg0,   italic = true })
  set(0, "LspCodeLensSeparator",       { fg = p.fg0 })

  -- ── LSP Semantic Token Types ──────────────────────────────────────────────
  -- These complement Tree-sitter. Explicitly override where LSP is more precise.
  set(0, "@lsp.type.class",            { fg = p.yellow })
  set(0, "@lsp.type.comment",          { link = "Comment" })
  set(0, "@lsp.type.decorator",        { fg = p.blue })
  set(0, "@lsp.type.enum",             { fg = p.yellow })
  set(0, "@lsp.type.enumMember",       { fg = p.cyan })
  set(0, "@lsp.type.event",            { fg = p.orange })
  set(0, "@lsp.type.function",         { fg = p.blue })
  set(0, "@lsp.type.interface",        { fg = p.yellow })
  set(0, "@lsp.type.keyword",          { fg = p.purple, italic = config.italic_keywords })
  set(0, "@lsp.type.macro",            { fg = p.purple })
  set(0, "@lsp.type.method",           { fg = p.blue })
  set(0, "@lsp.type.modifier",         { fg = p.purple })
  set(0, "@lsp.type.namespace",        { fg = p.yellow })
  set(0, "@lsp.type.number",           { link = "Number" })
  set(0, "@lsp.type.operator",         { link = "Operator" })
  set(0, "@lsp.type.parameter",        { fg = p.orange })
  set(0, "@lsp.type.property",         { fg = p.red })
  set(0, "@lsp.type.regexp",           { fg = p.cyan })
  set(0, "@lsp.type.string",           { link = "String" })
  set(0, "@lsp.type.struct",           { fg = p.yellow })
  set(0, "@lsp.type.type",             { fg = p.yellow })
  set(0, "@lsp.type.typeParameter",    { fg = p.yellow })
  set(0, "@lsp.type.variable",         { fg = p.fg2 })

  -- ── LSP Semantic Token Modifiers ─────────────────────────────────────────
  set(0, "@lsp.mod.declaration",       { bold = true })
  set(0, "@lsp.mod.defaultLibrary",    { italic = true })
  set(0, "@lsp.mod.deprecated",        { fg = p.fg0, strikethrough = true })
  set(0, "@lsp.mod.documentation",     { fg = p.fg0, italic = true })
  set(0, "@lsp.mod.readonly",          { fg = p.orange })
  set(0, "@lsp.mod.static",            { italic = true })
  set(0, "@lsp.mod.abstract",          { italic = true })

end

return M
