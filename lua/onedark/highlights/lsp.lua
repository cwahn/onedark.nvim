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
  local vt_bg = config.transparent and p.none or p.bg1
  set(0, "DiagnosticVirtualTextError", { fg = p.error,   bg = vt_bg })
  set(0, "DiagnosticVirtualTextWarn",  { fg = p.warning, bg = vt_bg })
  set(0, "DiagnosticVirtualTextInfo",  { fg = p.info,    bg = vt_bg })
  set(0, "DiagnosticVirtualTextHint",  { fg = p.hint,    bg = vt_bg })
  set(0, "DiagnosticVirtualTextOk",    { fg = p.ok,      bg = vt_bg })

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
  set(0, "LspInlayHint",               { fg = p.fg0,   bg = config.transparent and p.none or p.bg2, italic = true })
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
  set(0, "@lsp.type.macro",            { fg = p.orange })        -- vs: macro → orange
  set(0, "@lsp.type.method",           { fg = p.blue })
  set(0, "@lsp.type.modifier",         { fg = p.purple })
  set(0, "@lsp.type.namespace",        { fg = p.yellow })
  set(0, "@lsp.type.number",           { link = "Number" })
  set(0, "@lsp.type.operator",         { fg = p.fg2 })             -- vs: keyword.operator → #abb2bf (not cyan)
  set(0, "@lsp.type.parameter",        { link = "@variable" })     -- vs: variable.parameter → variable → red
  set(0, "@lsp.type.property",         { fg = p.red })
  set(0, "@lsp.type.regexp",           { fg = p.cyan })
  set(0, "@lsp.type.string",           { link = "String" })
  set(0, "@lsp.type.struct",           { fg = p.yellow })
  set(0, "@lsp.type.type",             { fg = p.yellow })
  set(0, "@lsp.type.typeParameter",    { fg = p.yellow })
  set(0, "@lsp.type.variable",         { link = "@variable" })   -- defer to TS (red)

  -- ── LSP Semantic Token Modifiers ─────────────────────────────────────────
  set(0, "@lsp.mod.declaration",       { bold = false })  -- removed: too noisy in Rust
  set(0, "@lsp.mod.defaultLibrary",    { italic = true })
  set(0, "@lsp.mod.deprecated",        { fg = p.fg0, strikethrough = true })
  set(0, "@lsp.mod.documentation",     { fg = p.fg0, italic = true })
  set(0, "@lsp.mod.readonly",          { fg = p.orange })
  set(0, "@lsp.mod.static",            { italic = true })
  set(0, "@lsp.mod.abstract",          { italic = true })

  -- ── Rust Analyzer – language-specific semantic tokens ────────────────────
  -- RA custom types have NO automatic Neovim fallback; must be explicit.
  set(0, "@lsp.type.lifetime.rust",          { fg = p.fg2 })                    -- vs: storage.modifier.lifetime.rust → #abb2bf
  set(0, "@lsp.type.selfKeyword.rust",       { fg = p.purple, italic = true }) -- vs: keyword → purple
  set(0, "@lsp.type.selfTypeKeyword.rust",   { fg = p.yellow, italic = true }) -- Self type
  set(0, "@lsp.type.builtinType.rust",       { fg = p.yellow, italic = true }) -- i32, bool, str, etc. → yellow (intentional)
  set(0, "@lsp.type.typeAlias.rust",         { fg = p.cyan })                  -- type aliases
  set(0, "@lsp.type.union.rust",             { fg = p.yellow })                -- union types
  set(0, "@lsp.type.constParameter.rust",    { fg = p.orange })                -- const generics
  set(0, "@lsp.type.formatSpecifier.rust",   { fg = p.purple })                  -- {} in format strings → purple
  set(0, "@lsp.type.escapeSequence.rust",    { fg = p.cyan })                  -- \n, \t etc.
  set(0, "@lsp.type.attribute.rust",         { fg = p.orange })                -- #[derive(...)] content
  set(0, "@lsp.type.attributeBracket.rust",  { fg = p.fg2 })                    -- # and [] delimiters around attribute
  set(0, "@lsp.typemod.attributeBracket.attribute.rust", { fg = p.fg2 })        -- override priority-127 link (attr context)
  set(0, "@lsp.type.derive.rust",            { fg = p.orange, italic = true }) -- derive macros
  set(0, "@lsp.type.macro.rust",             { fg = p.orange })                -- macros (override generic)
  set(0, "@lsp.type.macroBang.rust",         { fg = p.orange })                -- macro!
  set(0, "@lsp.type.procMacro.rust",         { fg = p.orange, italic = true }) -- proc macros
  set(0, "@lsp.type.unresolvedReference.rust", { fg = p.error, undercurl = true })

  -- Rust mutable / unsafe modifiers (RA-only, no VS Code auto-fallback)
  set(0, "@lsp.typemod.variable.mutable.rust",   { underline = true })         -- mut let
  set(0, "@lsp.typemod.parameter.mutable.rust",  { underline = true })         -- mut param
  set(0, "@lsp.typemod.self.mutable.rust",        { underline = true })         -- &mut self
  set(0, "@lsp.mod.unsafe",                       { fg = p.deep_red })          -- unsafe fn/block
  set(0, "@lsp.typemod.function.unsafe.rust",     { fg = p.deep_red })
  set(0, "@lsp.typemod.method.unsafe.rust",       { fg = p.deep_red })
  set(0, "@lsp.mod.controlFlow",                  { italic = true })            -- ?, return, break
  set(0, "@lsp.mod.library",                      { italic = true })            -- from external crate

end

return M
