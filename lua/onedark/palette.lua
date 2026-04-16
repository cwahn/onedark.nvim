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

M.bg0 = "" -- darkest — NormalFloat background ("black")
M.bg1 = "" -- main editor background — Normal bg
M.bg2 = "" -- slightly raised — CursorLine
M.bg3 = "" -- selection background — Visual

M.fg0 = "" -- dimmest fg — Comment, subtle text
M.fg1 = "" -- medium fg — LineNr, StatusLine inactive
M.fg2 = "" -- main foreground — Normal fg, punctuation
M.fg3 = "" -- brightest fg — "white", selected text

-- ── Accent Colors ─────────────────────────────────────────────────────────────
-- Hues taken from OneDark Pro; lightness/chroma adjusted in Oklch for
-- perceptual consistency. All accents should have similar lightness to fg2.

M.red     = "" -- coral    (#e06c75) → variables, tags, deleted diffs
M.orange  = "" -- whiskey  (#d19a66) → numbers, constants, attributes
M.yellow  = "" -- chalky   (#e5c07b) → types, classes, namespaces
M.green   = "" -- green    (#98c379) → strings, added diffs
M.cyan    = "" -- fountainBlue (#56b6c2) → operators, support functions
M.blue    = "" -- malibu   (#61afef) → functions, methods, links
M.purple  = "" -- purple   (#c678dd) → keywords, storage, selectors

-- ── Diagnostic / Special ─────────────────────────────────────────────────────
M.error     = "" -- bright red — error squiggles, DiagnosticError
M.warning   = "" -- orange    — DiagnosticWarn
M.info      = "" -- blue      — DiagnosticInfo
M.hint      = "" -- cyan      — DiagnosticHint
M.ok        = "" -- green     — DiagnosticOk

M.cursor    = "" -- cursor color (bright blue, separate from malibu)
M.deep_red  = "" -- deepRed (#BE5046) — embedded language markers

-- ── Diff ─────────────────────────────────────────────────────────────────────
M.diff_add  = "" -- added line background
M.diff_del  = "" -- deleted line background
M.diff_mod  = "" -- modified line background
M.diff_text = "" -- changed text within a modified line

return M
