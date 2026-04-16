# Neovim Colorscheme Development Guide

> Source: `runtime/doc/dev_theme.txt` — Nvim Reference Manual
> License: CC-By 3.0 https://creativecommons.org/licenses/by/3.0/

---

## Design Principles

- Be "Neovim branded" — mostly "green-blue" feel plus one or two colors reserved for very occasional user attention.
- Orient for `termguicolors` (true colors) with extra minimal fallback for `notermguicolors` (16 colors).
- Be accessible: high enough contrast ratio (WCAG 2.0).
  - At least **7** for `hl-Normal`
  - At least **4.5** for common cases (`hl-Visual`, `Comment` with `cursorline`, colored syntax, `Diff*`, `hl-Search`)
- Be suitable for both dark and light backgrounds via exchange of dark/light palettes.
- Be usable: provide enough visual feedback for common objects.

---

## Palettes

- Two separate palettes: **dark** and **light**. Both export as `NvimDark*` and `NvimLight*` respectively.
- The dark palette is used for background in dark scheme and foreground in light scheme — and vice versa.
- **Actual computation of palettes should be done in a perceptually uniform color space. Oklch is a good choice.**
- Each palette contains:
  - **Four shades of colored "cold" greys** for general UI:
    - Dark ones (darkest→lightest): background for `hl-NormalFloat` ("black"), `hl-Normal` (bg), `hl-CursorLine`, `hl-Visual`
    - Light ones (darkest→lightest): `Comment`, `hl-StatusLine`/`hl-TabLine`, `hl-Normal` (fg), "white"
  - **Six colors** for terminal colors: red, yellow, green, cyan, blue, magenta
    - Should have similar lightness and chroma to be visually coherent
    - Lightness should be close to the palette's basic grey (used for `hl-Normal`)
    - Should have sufficiently different hues to be visually separable

### 16-color fallback
- Greys are replaced with terminal foreground/background
- Non-grey colors fall back to ANSI terminal colors in order:
  - red (1,9), green (2,10), yellow (3,11), blue (4,12), magenta (5,13), cyan (6,14)
  - Colors 1–6 for light background, 9–14 for dark background (for contrast)

---

## Highlight Group Assignments

| Color    | Usage                                                                                      |
|----------|--------------------------------------------------------------------------------------------|
| Grey     | General UI (per their design intent)                                                       |
| Bold     | Keywords (`Statement` group) — improves accessibility for color-deficient users            |
| Green    | Strings, `hl-DiffAdd` (bg), `hl-DiagnosticOk`, minor text UI                             |
| Cyan     | Main syntax: function usage (`Function`), `hl-DiffText`, `hl-DiagnosticInfo`, minor UI   |
| Red      | High user attention: errors, `hl-ErrorMsg`, `hl-DiffDelete`, `hl-DiagnosticError`         |
| Yellow   | Mild attention (sparse): `hl-DiagnosticWarn`, `hl-WarningMsg`                             |
| Blue     | `hl-DiagnosticHint` and additional important syntax (e.g. `Identifier`) — use sparingly  |
| Magenta  | Use very carefully, if at all                                                              |

### 16-color mode rules
- Only use background+one non-background color in any fg/bg combination
- Use 0 (black) or 15 (bright white) as foreground for non-grey backgrounds

---

## Key Neovim Lua API

```lua
-- Set a highlight group
vim.api.nvim_set_hl(0, "GroupName", {
  fg = "#rrggbb",
  bg = "#rrggbb",
  bold = true,
  italic = true,
  underline = true,
  sp = "#rrggbb",  -- special color (underline color)
  link = "OtherGroup",
})

-- Colorscheme bootstrap pattern
vim.cmd("highlight clear")
if vim.fn.exists("syntax_on") then
  vim.cmd("syntax reset")
end
vim.g.colors_name = "my-colorscheme"
```

---

## Standard Highlight Groups (important subset)

### Editor UI
- `Normal` — default text and background
- `NormalFloat` — floating windows
- `NormalNC` — non-current windows
- `CursorLine` / `CursorColumn`
- `Visual` — visual selection
- `StatusLine` / `StatusLineNC`
- `TabLine` / `TabLineSel` / `TabLineFill`
- `WinSeparator`
- `LineNr` / `CursorLineNr`
- `SignColumn`
- `Folded` / `FoldColumn`
- `ColorColumn`
- `Pmenu` / `PmenuSel` / `PmenuSbar` / `PmenuThumb`
- `Search` / `IncSearch` / `Substitute`

### Syntax
- `Comment`
- `String`
- `Number` / `Float`
- `Boolean`
- `Constant`
- `Identifier`
- `Function`
- `Statement` / `Keyword` / `Conditional` / `Repeat` / `Operator`
- `Type` / `StorageClass` / `Structure` / `Typedef`
- `PreProc` / `Include` / `Define` / `Macro`
- `Special` / `SpecialChar` / `Delimiter`
- `Underlined`
- `Error`
- `Todo`

### Diff
- `DiffAdd` / `DiffChange` / `DiffDelete` / `DiffText`

### Diagnostics
- `DiagnosticError` / `DiagnosticWarn` / `DiagnosticInfo` / `DiagnosticHint` / `DiagnosticOk`
- `DiagnosticUnderlineError` etc.

### Treesitter (links to above by default, but can customize)
- `@comment` `@string` `@number` `@boolean` `@constant` `@constant.builtin`
- `@variable` `@variable.builtin` `@variable.parameter`
- `@function` `@function.builtin` `@function.call` `@method` `@method.call`
- `@keyword` `@keyword.function` `@keyword.return` `@keyword.operator`
- `@operator` `@punctuation.bracket` `@punctuation.delimiter` `@punctuation.special`
- `@type` `@type.builtin` `@type.qualifier` `@type.definition`
- `@namespace` `@module`
- `@property` `@field` `@attribute`
- `@tag` `@tag.attribute` `@tag.delimiter`
- `@text.literal` `@text.reference` `@text.title` `@text.uri` `@text.emphasis` `@text.strong`
- `@constructor`
- `@include` `@conditional` `@repeat` `@exception`
- `@label`
- `@storageclass`
- `@structure`

### LSP Semantic Tokens
- `@lsp.type.class` `@lsp.type.comment` `@lsp.type.decorator`
- `@lsp.type.enum` `@lsp.type.enumMember` `@lsp.type.event`
- `@lsp.type.function` `@lsp.type.interface` `@lsp.type.keyword`
- `@lsp.type.macro` `@lsp.type.method` `@lsp.type.modifier`
- `@lsp.type.namespace` `@lsp.type.number` `@lsp.type.operator`
- `@lsp.type.parameter` `@lsp.type.property` `@lsp.type.regexp`
- `@lsp.type.string` `@lsp.type.struct` `@lsp.type.type`
- `@lsp.type.typeParameter` `@lsp.type.variable`
