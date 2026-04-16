-- lua/onedark/palette.lua
-- OKLCH-derived hex color palette.
-- All hex values are to be filled in during the color-mapping phase.
-- Naming convention follows OneDark Pro's semantic color roles.
--
-- Oklch is used for computation; final values exported as sRGB hex strings.
-- Reference: https://oklch.com/

local M = {}

M.none = "NONE"

-- ── Base Greys (cold-toned, for UI structure) ────────────────────────────────
-- Four dark shades (background side) and four light shades (foreground side),
-- forming an implicit scale from darkest to lightest.

M.bg0 = "#181a1f" -- darkest — NormalFloat background ("black")
M.bg1 = "#282c34" -- main editor background — Normal bg
M.bg2 = "#2c313c" -- slightly raised — CursorLine
M.bg3 = "#333842" -- selection background — Visual

M.fg0 = "#7c858d" -- dimmest fg — Comment, subtle text
M.fg1 = "#98a7b2" -- medium fg — LineNr, StatusLine inactive
M.fg2 = "#a7b4be" -- main foreground — Normal fg, punctuation
M.fg3 = "#d5dbdf" -- brightest fg — "white", selected text

-- ── Accent Colors ─────────────────────────────────────────────────────────────
-- Hues taken from OneDark Pro; lightness/chroma adjusted in Oklch for
-- perceptual consistency. All accents should have similar lightness to fg2.

M.red     = "#f18c91" -- coral    → variables, tags, deleted diffs    (CAM16 J=62, M=35, H=17)
M.orange  = "#e69a4c" -- whiskey  → numbers, constants, attributes     (CAM16 J=62, M=35, H=64)
M.yellow  = "#d5a540" -- chalky   → types, classes, namespaces          (CAM16 J=62, M=35, H=82)
M.green   = "#8fbd6e" -- green    → strings, added diffs               (CAM16 J=62, M=35, H=133)
M.cyan    = "#4cc0ce" -- fountainBlue → operators, support functions   (CAM16 J=62, M=35, H=206)
M.blue    = "#71b4ed" -- malibu   → functions, methods, links          (CAM16 J=62, M=35, H=245)
M.purple  = "#cd95de" -- purple   → keywords, storage, selectors       (CAM16 J=62, M=35, H=318)

-- ── Diagnostic / Special ─────────────────────────────────────────────────────
M.error     = "#dd6570" -- bright red — error squiggles, DiagnosticError  (J=50, M=45)
M.warning   = "#e69a4c" -- orange    — DiagnosticWarn                      (=M.orange)
M.info      = "#71b4ed" -- blue      — DiagnosticInfo                      (=M.blue)
M.hint      = "#78bac2" -- cyan      — DiagnosticHint                      (J=62, M=25)
M.ok        = "#8fbd6e" -- green     — DiagnosticOk                        (=M.green)

M.cursor    = "#5baaf7" -- cursor color (bright blue, separate from malibu) (J=58, M=42)
M.deep_red  = "#cf6a63" -- deepRed — embedded language markers              (J=48, M=38)

-- ── Diff ─────────────────────────────────────────────────────────────────────
M.diff_add  = "#5d734d" -- added line background
M.diff_del  = "#8e5b5d" -- deleted line background
M.diff_mod  = "#836549" -- modified line background
M.diff_text = "#4c8289" -- changed text within a modified line

-- ── Terminal ANSI ─────────────────────────────────────────────────────────────
-- Normal (CAM16 J=55, M=35) — dimmer than syntax accents
-- Bright (CAM16 J=68, M=40) — brighter, slightly more vivid

M.ansi_black         = "#3b3f4a" -- bg-adjacent dark
M.ansi_red           = "#de7c82"
M.ansi_green         = "#80ac5f"
M.ansi_yellow        = "#d48a3d"
M.ansi_blue          = "#60a4dc"
M.ansi_cyan          = "#35afbd"
M.ansi_magenta       = "#bc85cc"
M.ansi_white         = "#a7b4be" -- =fg2

M.ansi_bright_black  = "#5a5f6e" -- slightly lighter than ansi_black
M.ansi_bright_red    = "#ff999e"
M.ansi_bright_green  = "#98cd6f"
M.ansi_bright_yellow = "#fca447"
M.ansi_bright_blue   = "#7ac2ff"
M.ansi_bright_cyan   = "#37d1e2"
M.ansi_bright_magenta = "#e09ef4"
M.ansi_bright_white  = "#d5dbdf" -- =fg3

return M
