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
  set(0, "@lsp.type.event",            { link = "@variable" })
  set(0, "@lsp.type.function",         { fg = p.blue })
  set(0, "@lsp.type.interface",        { fg = p.yellow })
  set(0, "@lsp.type.keyword",          { fg = p.purple, italic = config.italic_keywords })
  set(0, "@lsp.type.macro",            { fg = p.orange })        -- vs: macro → orange
  set(0, "@lsp.type.method",           { fg = p.blue })
  set(0, "@lsp.type.modifier",         {})                    -- no VS Code fallback; keep syntax styling
  set(0, "@lsp.type.namespace",        { fg = p.yellow })
  set(0, "@lsp.type.number",           { link = "Number" })
  set(0, "@lsp.type.operator",         { fg = p.fg2 })             -- vs: keyword.operator → #abb2bf (not cyan)
  set(0, "@lsp.type.parameter",        { link = "@variable.parameter" })
  set(0, "@lsp.type.property",         { fg = p.red })
  set(0, "@lsp.type.regexp",           { link = "Constant" })   -- vs: constant.regexp → orange
  set(0, "@lsp.type.string",           { link = "String" })
  set(0, "@lsp.type.struct",           { fg = p.yellow })
  set(0, "@lsp.type.type",             { fg = p.yellow })
  set(0, "@lsp.type.typeParameter",    { fg = p.yellow })
  set(0, "@lsp.type.variable",         { link = "@variable" })

  -- ── LSP Semantic Token Modifiers ─────────────────────────────────────────
  -- ODP styles specific type/modifier pairs, not every token with the modifier.
  set(0, "@lsp.mod.deprecated",                 {})           -- disable Neovim's DiagnosticDeprecated link
  set(0, "@lsp.typemod.variable.readonly",       { fg = p.yellow }) -- vs: variable.other.constant → yellow
  set(0, "@lsp.typemod.variable.constant",       { fg = p.orange }) -- vs: semantic variable.constant
  set(0, "@lsp.typemod.variable.defaultLibrary", { fg = p.yellow }) -- vs: semantic variable.defaultLibrary
  set(0, "@lsp.typemod.function.defaultLibrary", { link = "@function.builtin" })

  -- ── Rust Analyzer – language-specific semantic tokens ────────────────────
  -- Map custom types to RA's scopes or to the VS Code semantic supertype.
  -- Unstyled types (e.g. escapeSequence and derive) keep their syntax styling.
  set(0, "@lsp.type.lifetime.rust",        { fg = p.fg2 })     -- vs: storage.modifier.lifetime.rust
  set(0, "@lsp.type.selfKeyword.rust",     { link = "@lsp.type.keyword" })
  set(0, "@lsp.type.selfTypeKeyword.rust", { link = "@lsp.type.keyword" })
  set(0, "@lsp.type.builtinType.rust",     { fg = p.yellow })  -- vs: support.type.primitive.rust
  set(0, "@lsp.type.typeAlias.rust",       { link = "Type" })
  set(0, "@lsp.type.union.rust",           { link = "Type" })
  set(0, "@lsp.type.constParameter.rust",  { link = "Constant" })
  set(0, "@lsp.type.const.rust",           { link = "@lsp.type.variable" })
  set(0, "@lsp.type.static.rust",          { link = "@lsp.type.variable" })
  set(0, "@lsp.type.boolean.rust",         { link = "Boolean" })
  set(0, "@lsp.type.character.rust",       { link = "String" })
  set(0, "@lsp.type.arithmetic.rust",      { link = "Operator" })
  set(0, "@lsp.type.bitwise.rust",         { link = "Operator" })
  set(0, "@lsp.type.comparison.rust",      { link = "Operator" })
  set(0, "@lsp.type.logical.rust",         { link = "Operator" })
  set(0, "@lsp.type.formatSpecifier.rust", { fg = p.purple }) -- vs: punctuation.section.embedded.rust
  set(0, "@lsp.type.macroBang.rust",       { link = "Macro" }) -- vs: entity.name.function.macro.rust
  set(0, "@lsp.type.procMacro.rust",       { link = "@lsp.type.macro" })
  set(0, "@lsp.type.toolModule.rust",      { link = "@lsp.type.decorator" })
  set(0, "@lsp.type.attribute.rust",       { fg = p.fg2 })    -- approximate unmatched meta.attribute with editor foreground
  set(0, "@lsp.type.builtinAttribute.rust", { link = "@lsp.type.attribute.rust" })

  set(0, "@lsp.typemod.const.constant.rust", { link = "@lsp.typemod.variable.constant" })
  set(0, "@lsp.mod.mutable.rust",           { underline = true }) -- vs: *.mutable → markup.underline

end

return M
