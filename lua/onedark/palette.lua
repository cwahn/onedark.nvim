-- lua/onedark/palette.lua
-- Color palette for cwahn-onedark.nvim.
-- Base greys: OneDark Pro Classic exact values (H≈265°, slight cool-blue cast),
-- except fg0/fg1, which are lightened in OKLCH (C and H kept) to WCAG 3.5:1 / 4:1 on bg1.
-- Accent colors: OneDark Pro Classic named colors.
--
-- Reference: https://github.com/Binaryify/OneDark-Pro v3.19.0 Classic variant

local M = {}

M.none = "NONE"

-- ── Base Greys (OneDark Pro Classic — slight cool-blue hue, H≈265°) ─────────
M.bg0 = "#181a1f" -- darkest background — NormalFloat ("black")
M.bg1 = "#282c34" -- main editor background — Normal bg
M.bg2 = "#2c313c" -- slightly raised — CursorLine
M.bg3 = "#323842" -- selection background — Visual

M.fg0 = "#78808e" -- dimmest fg — comment, line numbers, subtle text (WCAG 3.52:1 on bg1; OKLCH L 0.598 C 0.023 H 262)
M.fg1 = "#848993" -- medium fg — inactive window text, tabline (WCAG 3.99:1 on bg1; OKLCH L 0.629 C 0.016 H 264)
M.fg2 = "#abb2bf" -- main foreground — Normal fg, punctuation
M.fg3 = "#d7dae0" -- brightest fg — selected, bright white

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
