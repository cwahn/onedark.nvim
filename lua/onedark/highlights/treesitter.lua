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
  set(0, "@variable.builtin",       { fg = p.red,    italic = true })
  set(0, "@variable.parameter",     { fg = p.red })            -- vs: variable.parameter → variable → red
  set(0, "@variable.parameter.builtin", { fg = p.red, italic = true })
  set(0, "@variable.member",        { fg = p.red })

  -- ── Constants ─────────────────────────────────────────────────────────────
  set(0, "@constant",               { link = "Constant" })
  set(0, "@constant.builtin",       { fg = p.orange, italic = true })
  set(0, "@constant.macro",         { fg = p.purple })

  -- ── Strings / Characters ──────────────────────────────────────────────────
  set(0, "@string",                 { link = "String" })
  set(0, "@string.documentation",   { fg = p.green,  italic = true })
  set(0, "@string.regexp",          { fg = p.cyan })
  set(0, "@string.escape",          { fg = p.cyan })
  set(0, "@string.special",         { fg = p.cyan })
  set(0, "@string.special.symbol",  { fg = p.cyan })
  set(0, "@string.special.url",     { fg = p.blue,   underline = true })
  set(0, "@character",              { link = "Character" })
  set(0, "@character.special",      { link = "SpecialChar" })

  -- ── Numbers / Booleans ───────────────────────────────────────────────────
  set(0, "@number",                 { link = "Number" })
  set(0, "@number.float",           { link = "Float" })
  set(0, "@boolean",                { link = "Boolean" })

  -- ── Types ─────────────────────────────────────────────────────────────────
  set(0, "@type",                   { link = "Type" })
  set(0, "@type.builtin",           { fg = p.yellow, italic = true })
  set(0, "@type.qualifier",         { link = "StorageClass" })
  set(0, "@type.definition",        { fg = p.yellow })

  -- ── Attributes ────────────────────────────────────────────────────────────
  set(0, "@attribute",              { fg = p.orange })
  set(0, "@attribute.builtin",      { fg = p.orange, italic = true })
  set(0, "@property",               { fg = p.red })

  -- ── Functions ─────────────────────────────────────────────────────────────
  set(0, "@function",               { link = "Function" })
  set(0, "@function.builtin",       { fg = p.cyan })
  set(0, "@function.call",          { fg = p.blue })
  set(0, "@function.macro",         { fg = p.orange })         -- vs: macro → orange
  set(0, "@function.method",        { fg = p.blue })
  set(0, "@function.method.call",   { fg = p.blue })
  set(0, "@constructor",            { fg = p.yellow })

  -- ── Keywords ──────────────────────────────────────────────────────────────
  set(0, "@keyword",                { fg = p.purple, italic = config.italic_keywords })
  set(0, "@keyword.coroutine",      { fg = p.purple, italic = config.italic_keywords })
  set(0, "@keyword.function",       { fg = p.purple, italic = config.italic_keywords })
  set(0, "@keyword.operator",       { fg = p.purple })
  set(0, "@keyword.import",         { fg = p.blue })
  set(0, "@keyword.type",           { fg = p.purple })
  set(0, "@keyword.modifier",       { fg = p.purple })
  set(0, "@keyword.repeat",         { fg = p.purple, italic = config.italic_keywords })
  set(0, "@keyword.return",         { fg = p.purple })
  set(0, "@keyword.debug",          { fg = p.red })
  set(0, "@keyword.exception",      { fg = p.purple })
  set(0, "@keyword.conditional",    { fg = p.purple, italic = config.italic_keywords })
  set(0, "@keyword.conditional.ternary", { fg = p.cyan })
  set(0, "@keyword.directive",      { fg = p.yellow })
  set(0, "@keyword.directive.define", { fg = p.purple })

  -- ── Punctuation ───────────────────────────────────────────────────────────
  set(0, "@punctuation.delimiter",  { fg = p.fg2 })
  set(0, "@punctuation.bracket",    { fg = p.fg2 })
  set(0, "@punctuation.special",    { fg = p.cyan })

  -- ── Comments ──────────────────────────────────────────────────────────────
  set(0, "@comment",                { link = "Comment" })
  set(0, "@comment.documentation",  { fg = p.fg0, italic = config.italic_comments })
  set(0, "@comment.error",          { fg = p.error,   bold = true, italic = true })
  set(0, "@comment.warning",        { fg = p.warning, bold = true, italic = true })
  set(0, "@comment.todo",           { fg = p.yellow,  bold = true, italic = true })
  set(0, "@comment.note",           { fg = p.info,    bold = true, italic = true })

  -- ── Markup (markdown, etc.) ───────────────────────────────────────────────
  set(0, "@markup.strong",          { bold = true })
  set(0, "@markup.italic",          { italic = true })
  set(0, "@markup.strikethrough",   { strikethrough = true })
  set(0, "@markup.underline",       { underline = true })
  set(0, "@markup.heading",         { fg = p.red,    bold = true })
  set(0, "@markup.heading.1",       { fg = p.red,    bold = true })
  set(0, "@markup.heading.2",       { fg = p.orange, bold = true })
  set(0, "@markup.heading.3",       { fg = p.yellow, bold = true })
  set(0, "@markup.heading.4",       { fg = p.green,  bold = true })
  set(0, "@markup.heading.5",       { fg = p.blue,   bold = true })
  set(0, "@markup.heading.6",       { fg = p.purple, bold = true })
  set(0, "@markup.quote",           { fg = p.fg0,   italic = true })
  set(0, "@markup.math",            { fg = p.cyan })
  set(0, "@markup.link",            { fg = p.blue,   underline = true })
  set(0, "@markup.link.label",      { fg = p.blue })
  set(0, "@markup.link.url",        { fg = p.blue,   underline = true })
  set(0, "@markup.raw",             { fg = p.green })
  set(0, "@markup.raw.block",       { fg = p.green })
  set(0, "@markup.list",            { fg = p.yellow })
  set(0, "@markup.list.checked",    { fg = p.green })
  set(0, "@markup.list.unchecked",  { fg = p.fg1 })

  -- ── Namespace / Module ────────────────────────────────────────────────────
  set(0, "@module",                 { fg = p.yellow })
  set(0, "@module.builtin",         { fg = p.yellow, italic = true })
  set(0, "@label",                  { fg = p.red })

  -- ── HTML / XML Tags ───────────────────────────────────────────────────────
  set(0, "@tag",                    { fg = p.red })
  set(0, "@tag.builtin",            { fg = p.red })
  set(0, "@tag.attribute",          { fg = p.orange })
  set(0, "@tag.delimiter",          { fg = p.fg2 })

  -- ── Operators ─────────────────────────────────────────────────────────────
  set(0, "@operator",               { fg = p.fg2 })  -- vs: keyword.operator → #abb2bf

end

return M
