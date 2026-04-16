-- lua/onedark/palette.lua
-- OneDark Pro Classic — original hex values, used for visual regression testing.
-- Swap back to OKLCH-derived values (main branch) once highlight mappings are verified.
--
-- Source: https://github.com/Binaryify/OneDark-Pro v3.19.0 Classic variant

local M = {}

M.none = "NONE"

-- ── Base Greys ───────────────────────────────────────────────────────────────
M.bg0 = "#1a1a1a" -- darkest background — NormalFloat ("black")         (was #181a1f H=268°)
M.bg1 = "#2c2c2c" -- main editor background — Normal bg                  (was #282c34 H=264°)
M.bg2 = "#313131" -- slightly raised — CursorLine                        (was #2c313c H=266°)
M.bg3 = "#383838" -- selection background — Visual                       (was #323842 H=263°)

M.fg0 = "#636363" -- dimmest fg — comment, subtle text                   (was #5c6370 H=265°)
M.fg1 = "#848484" -- medium fg — line numbers, inactive status           (was #7f848e H=266°)
M.fg2 = "#b2b2b2" -- main foreground — Normal fg, punctuation            (was #abb2bf H=264°)
M.fg3 = "#dadada" -- brightest fg — selected, bright white               (was #d7dae0 H=265°)

-- ── Accent Colors (OneDark Pro Classic named colors) ────────────────────────
M.red     = "#e06c75" -- coral        — variables, tags
M.orange  = "#d19a66" -- whiskey      — numbers, constants, attributes
M.yellow  = "#e5c07b" -- chalky       — types, classes, namespaces
M.green   = "#98c379" -- green        — strings, added diffs
M.cyan    = "#56b6c2" -- fountainBlue — operators, support functions
M.blue    = "#61afef" -- malibu       — functions, methods, links
M.purple  = "#c678dd" -- purple       — keywords, storage, selectors

-- ── Diagnostic / Special ─────────────────────────────────────────────────────
M.error     = "#e06c75" -- coral (diagnostic text)
M.warning   = "#d19a66" -- whiskey
M.info      = "#61afef" -- malibu
M.hint      = "#56b6c2" -- fountainBlue
M.ok        = "#98c379" -- green
M.cursor    = "#528bff" -- editorCursor.foreground
M.deep_red  = "#be5046" -- deepRed — embedded language markers

-- ── Diff ─────────────────────────────────────────────────────────────────────
M.diff_add  = "#1a4d30" -- added line background   (approx. diffEditor insert over bg1)
M.diff_del  = "#4b1c1e" -- deleted line background
M.diff_mod  = "#3d3018" -- modified line background
M.diff_text = "#00556a" -- changed text within modified line

-- ── Terminal ANSI (from VS Code OneDark Pro theme.json) ──────────────────────
M.ansi_black         = "#3f4451"
M.ansi_red           = "#e05561"
M.ansi_green         = "#8cc265"
M.ansi_yellow        = "#d18f52"
M.ansi_blue          = "#4aa5f0"
M.ansi_cyan          = "#42b3c2"
M.ansi_magenta       = "#c162de"
M.ansi_white         = "#d7dae0"

M.ansi_bright_black   = "#4f5666"
M.ansi_bright_red     = "#ff616e"
M.ansi_bright_green   = "#a5e075"
M.ansi_bright_yellow  = "#f0a45d"
M.ansi_bright_blue    = "#4dc4ff"
M.ansi_bright_cyan    = "#4cd1e0"
M.ansi_bright_magenta = "#de73ff"
M.ansi_bright_white   = "#e6e6e6"

return M
