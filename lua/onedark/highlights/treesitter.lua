-- lua/onedark/highlights/treesitter.lua
-- Tree-sitter highlight groups (@-prefixed, Neovim 0.8+).
-- Groups that duplicate legacy syntax groups use `link` to avoid repetition.

local M = {}

---@param p table palette
---@param config table merged config
---@param set fun(ns:integer, name:string, attrs:table)
function M.apply(p, config, set)

  -- ── Variables ─────────────────────────────────────────────────────────────
  set(0, "@variable",               { fg = p.red })           -- vs: variable → red
  set(0, "@variable.builtin",       { fg = p.yellow })        -- vs: variable.language → yellow
  set(0, "@variable.parameter",     { fg = p.red, italic = true })
  set(0, "@variable.parameter.macro", { link = "@variable.parameter" }) -- macro parameters keep italics in Rust
  set(0, "@variable.parameter.builtin", { link = "@variable.builtin" })
  set(0, "@variable.member",        { fg = p.red })

  -- ── Constants ─────────────────────────────────────────────────────────────
  set(0, "@constant",               { link = "Constant" })
  set(0, "@constant.builtin",       { link = "Constant" })
  set(0, "@constant.macro",         { link = "Constant" })

  -- ── Strings / Characters ──────────────────────────────────────────────────
  set(0, "@string",                 { link = "String" })
  set(0, "@string.documentation",   { link = "String" })
  set(0, "@string.regexp",          { fg = p.red })           -- vs: later string.regexp rule → red
  set(0, "@string.escape",          { fg = p.cyan })
  set(0, "@string.special",         { link = "String" })
  set(0, "@string.special.symbol",  { fg = p.cyan })
  set(0, "@string.special.url",     { underline = true })
  set(0, "@character",              { link = "Character" })
  set(0, "@character.special",      { link = "SpecialChar" })

  -- ── Numbers / Booleans ───────────────────────────────────────────────────
  set(0, "@number",                 { link = "Number" })
  set(0, "@number.float",           { link = "Float" })
  set(0, "@boolean",                { link = "Boolean" })

  -- ── Types ─────────────────────────────────────────────────────────────────
  set(0, "@type",                   { link = "Type" })
  set(0, "@type.builtin",           { fg = p.yellow })
  set(0, "@type.qualifier",         { link = "StorageClass" })
  set(0, "@type.definition",        { fg = p.yellow })

  -- ── Attributes ────────────────────────────────────────────────────────────
  set(0, "@attribute",              { fg = p.orange })
  set(0, "@attribute.builtin",      { link = "@attribute" })
  set(0, "@attribute.name",         { fg = p.fg2 })          -- vs: meta.attribute.rust
  set(0, "@attribute.argument",     { link = "@attribute.name" })
  set(0, "@property",               { fg = p.red })

  -- ── Functions ─────────────────────────────────────────────────────────────
  set(0, "@function",               { link = "Function" })
  set(0, "@function.builtin",       { fg = p.cyan })
  set(0, "@function.call",          { fg = p.blue })
  set(0, "@function.macro",         { link = "Macro" })       -- TextMate; semantic macro names are orange
  set(0, "@function.macro.definition", { link = "@lsp.type.macro" }) -- user override: macro_rules!
  set(0, "@function.method",        { fg = p.blue })
  set(0, "@function.method.call",   { fg = p.blue })
  set(0, "@constructor",            { fg = p.yellow })

  -- ── Keywords ──────────────────────────────────────────────────────────────
  set(0, "@keyword",                { fg = p.purple, italic = config.italic_keywords })
  set(0, "@keyword.coroutine",      { fg = p.purple, italic = config.italic_keywords })
  set(0, "@keyword.function",       { fg = p.purple, italic = config.italic_keywords })
  set(0, "@keyword.operator",       { link = "@keyword" })    -- vs: keyword.operator.word → purple
  set(0, "@keyword.import",         { link = "@keyword" })
  set(0, "@keyword.type",           { link = "@keyword" })
  set(0, "@keyword.modifier",       { link = "@keyword" })
  set(0, "@keyword.repeat",         { fg = p.purple, italic = config.italic_keywords })
  set(0, "@keyword.return",         { link = "@keyword" })
  set(0, "@keyword.debug",          { link = "Debug" })
  set(0, "@keyword.exception",      { link = "@keyword" })
  set(0, "@keyword.conditional",    { fg = p.purple, italic = config.italic_keywords })
  set(0, "@keyword.conditional.ternary", { link = "@keyword" })
  set(0, "@keyword.directive",      { link = "PreProc" })
  set(0, "@keyword.directive.define", { link = "Define" })

  -- ── Punctuation ───────────────────────────────────────────────────────────
  set(0, "@punctuation.delimiter",  { fg = p.fg2 })
  set(0, "@punctuation.bracket",    { fg = p.fg2 })
  set(0, "@punctuation.special",    { fg = p.purple })        -- vs: punctuation.section.embedded → purple

  -- ── Comments ──────────────────────────────────────────────────────────────
  set(0, "@comment",                { link = "Comment" })
  set(0, "@comment.documentation",  { fg = p.fg0, italic = config.italic_comments })
  set(0, "@comment.error",          { link = "Comment" })
  set(0, "@comment.warning",        { link = "Comment" })
  set(0, "@comment.todo",           { link = "Comment" })
  set(0, "@comment.note",           { link = "Comment" })

  -- ── Markup (markdown, etc.) ───────────────────────────────────────────────
  set(0, "@markup.strong",          { fg = p.orange })        -- vs: markup.bold names the scope, not the style
  set(0, "@markup.italic",          { fg = p.purple, italic = true }) -- vs: markup.italic.markdown
  set(0, "@markup.strikethrough",   {})
  set(0, "@markup.underline",       { underline = true })
  set(0, "@markup.heading",         { fg = p.red })           -- vs: markup.heading
  set(0, "@markup.heading.1",       { link = "@markup.heading" })
  set(0, "@markup.heading.2",       { link = "@markup.heading" })
  set(0, "@markup.heading.3",       { link = "@markup.heading" })
  set(0, "@markup.heading.4",       { link = "@markup.heading" })
  set(0, "@markup.heading.5",       { link = "@markup.heading" })
  set(0, "@markup.heading.6",       { link = "@markup.heading" })
  set(0, "@markup.quote",           { fg = p.fg0 })           -- vs: markup.quote.markdown
  set(0, "@markup.math",            {})
  set(0, "@markup.link",            {})
  set(0, "@markup.link.label",      { fg = p.blue })          -- vs: string.other.link.title.markdown
  set(0, "@markup.link.url",        { fg = p.purple, underline = true }) -- vs: markup.underline.link.markdown
  set(0, "@markup.raw",             { fg = p.green })         -- vs: markup.inline.raw.markdown
  set(0, "@markup.raw.block",       { link = "@markup.raw" })
  set(0, "@markup.list",            { fg = p.yellow })        -- vs: punctuation.definition.list.begin.markdown
  set(0, "@markup.list.checked",    { link = "@markup.list" })
  set(0, "@markup.list.unchecked",  { link = "@markup.list" })

  -- ── Namespace / Module ────────────────────────────────────────────────────
  set(0, "@module",                 { fg = p.yellow })
  set(0, "@module.builtin",         { link = "@module" })
  set(0, "@label",                  { fg = p.red })

  -- ── HTML / XML Tags ───────────────────────────────────────────────────────
  set(0, "@tag",                    { fg = p.red })
  set(0, "@tag.builtin",            { fg = p.red })
  set(0, "@tag.attribute",          { fg = p.orange })
  set(0, "@tag.delimiter",          { fg = p.fg2 })

  -- ── Operators ─────────────────────────────────────────────────────────────
  set(0, "@operator",               { fg = p.fg2 })  -- vs: keyword.operator → #abb2bf
  set(0, "@operator.assignment",    { fg = p.cyan })        -- vs: keyword.operator.assignment
  set(0, "@operator.comparison",     { fg = p.cyan })        -- vs: keyword.operator.comparison
  set(0, "@operator.logical",        { fg = p.cyan })        -- vs: keyword.operator.logical
  set(0, "@operator.bitwise",        { fg = p.cyan })        -- vs: keyword.operator.bitwise

  -- ── Rust TextMate roles (before semantic highlighting) ───────────────────
  set(0, "@variable.parameter.rust", { link = "@variable" }) -- grammar uses variable.other; LSP adds italics
  set(0, "@constant.builtin.rust",   { link = "Type" })      -- vs: entity.name.type.{option,result}.rust
  set(0, "@type.builtin.rust",       { fg = p.purple })      -- vs: storage.type.{primitive,numeric}.rust
  set(0, "@attribute.rust",          { link = "Type" })      -- vs: entity.name.type.lifetime.rust
  set(0, "@attribute.builtin.rust",  { link = "@attribute.rust" })
  set(0, "@character.special.rust",  { link = "@variable" }) -- standalone `_`; also shared by range/wildcard
  set(0, "@keyword.debug.rust",      { link = "Macro" })     -- dbg! is a macro in TextMate
  set(0, "@punctuation.special.rust", { fg = p.fg2 })        -- vs: punctuation.definition.attribute.rust

end

return M
