#!/usr/bin/env python3
"""
OneDark Pro (Classic/Default) — Comprehensive OKLCH Analysis

Complete analysis of the default OneDark Pro theme, covering:
  1. Syntax accent colors (the 7 named hues)
  2. Grey/neutral ramp (fg, comments, line numbers)
  3. Background ramp (all bg shades from darkest to lightest)
  4. UI chrome colors (borders, widgets, badges, buttons)
  5. Terminal ANSI palette (normal + bright)
  6. Diagnostic / error colors
  7. Diff / gutter colors
  8. Selection / highlight overlays (alpha-blended onto editor bg)

Every color is tagged with:
  - variant: "classic" (only default/classic analyzed here)
  - category: syntax-accent, neutral, background, ui-chrome, ansi-normal,
              ansi-bright, diagnostic, diff, selection, highlight
  - semantic role

Output:
  - Full console report with per-category tables and statistics
  - scripts/output/oklch_full_analysis.png  (multi-panel figure)
  - scripts/output/oklch_full_data.csv
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from sklearn.cluster import KMeans
import colour

# ═══════════════════════════════════════════════════════════════════════════════
# DATA: Every color from OneDark-Pro.json (Classic/Default variant)
# ═══════════════════════════════════════════════════════════════════════════════

COLORS = [
    # ── Syntax accent colors (7 named hues) ──────────────────────────────────
    ("chalky",       "#e5c07b", "syntax-accent", "yellow — types, classes, constants"),
    ("coral",        "#e06c75", "syntax-accent", "red — variables, tags, headings"),
    ("fountainBlue", "#56b6c2", "syntax-accent", "cyan — operators, support fns, regex"),
    ("green",        "#98c379", "syntax-accent", "green — strings, inserted diffs"),
    ("malibu",       "#61afef", "syntax-accent", "blue — functions, methods, links"),
    ("purple",       "#c678dd", "syntax-accent", "purple — keywords, storage, selectors"),
    ("whiskey",      "#d19a66", "syntax-accent", "orange — numbers, constants, attrs"),

    # ── Neutral / foreground ramp ────────────────────────────────────────────
    ("fg: lightWhite (normal text)",  "#abb2bf", "neutral", "main foreground"),
    ("fg: d7dae0 (activityBar fg)",   "#d7dae0", "neutral", "bright foreground / activity bar"),
    ("fg: dcdcdc (active tab fg)",    "#dcdcdc", "neutral", "active tab foreground"),
    ("fg: f0f0f0 (list focus fg)",    "#f0f0f0", "neutral", "list focus foreground"),
    ("fg: 9da5b4 (statusbar fg)",     "#9da5b4", "neutral", "statusbar / titlebar foreground"),
    ("fg: c0bdbd (btn secondary fg)", "#c0bdbd", "neutral", "button secondary foreground"),
    ("comment: lightDark",            "#7f848e", "neutral", "comments (italic)"),
    ("comment: dark",                 "#5c6370", "neutral", "dimmed comments, quotes"),
    ("lineNr: inactive",              "#495162", "neutral", "inactive line numbers"),
    ("lineNr: active",                "#abb2bf", "neutral", "active line number (=fg)"),
    ("gitDecor: ignored",             "#636b78", "neutral", "git ignored resource"),
    ("whitespace",                    "#ffffff1d", "neutral", "whitespace markers (alpha)"),
    ("indentGuide",                   "#3b4048", "neutral", "indent guide"),
    ("indentGuide: active",           "#c8c8c8", "neutral", "active indent guide (before alpha)"),

    # ── Background ramp (darkest → lightest) ─────────────────────────────────
    ("bg: editorGroup (darkest)",     "#181a1f", "background", "deepest bg / borders"),
    ("bg: input",                     "#1d1f23", "background", "input field bg"),
    ("bg: sidebar / tabs / status",   "#21252b", "background", "secondary panels"),
    ("bg: scrollbar shadow",          "#23252c", "background", "shadow"),
    ("bg: editor (main)",             "#282c34", "background", "main editor background"),
    ("bg: cursorLine",                "#2c313c", "background", "cursor line highlight"),
    ("bg: textBlockQuote",            "#2e3440", "background", "block quote bg"),
    ("bg: btn secondary",             "#30333d", "background", "secondary button bg"),
    ("bg: listHover / tab hover",     "#323842", "background", "hover state bg"),
    ("bg: list active / suggest sel", "#2c313a", "background", "active selection bg"),
    ("bg: sideBarSection header",     "#282c34", "background", "section header (=editor)"),
    ("bg: focusBorder",               "#3e4452", "background", "focus borders, panel border"),
    ("bg: button",                    "#404754", "background", "button bg"),
    ("bg: actionBar toggled",         "#525761", "background", "toggled action"),
    ("bg: bracketMatch",              "#515a6b", "background", "bracket match bg"),

    # ── Selection / highlight overlays (alpha-blended on #282c34) ────────────
    ("sel: visual (67769660)",         "#677696", "selection", "visual selection (60/255 alpha)"),
    ("sel: selectionHighlight",        "#ffd33d", "selection", "selection highlight (44 alpha)"),
    ("sel: findMatch",                 "#d19a66", "selection", "find match (44 alpha)"),
    ("sel: findMatchBorder",           "#ffffff", "selection", "find match border (5a alpha)"),
    ("sel: findMatchHighlight",        "#ffffff", "selection", "find match highlight (22 alpha)"),
    ("sel: wordHighlight",             "#d2e0ff", "selection", "word highlight (2f alpha)"),
    ("sel: wordHighlightStrong",       "#abb2bf", "selection", "word highlight strong (26 alpha)"),

    # ── UI chrome (badges, links, accents) ───────────────────────────────────
    ("ui: badge bg (activityBarBadge)", "#4d78cc", "ui-chrome", "activity bar badge"),
    ("ui: badge fg",                    "#f8fafd", "ui-chrome", "badge foreground"),
    ("ui: textLink",                    "#61afef", "ui-chrome", "text links (=malibu)"),
    ("ui: textPreformat",              "#d19a66", "ui-chrome", "preformatted text (=whiskey)"),
    ("ui: statusbar debug bg",         "#cc6633", "ui-chrome", "debug statusbar"),
    ("ui: statusbar remote bg",        "#4d78cc", "ui-chrome", "remote statusbar"),
    ("ui: hoverWidget highlightFg",    "#61afef", "ui-chrome", "hover widget highlight"),
    ("ui: listHighlight fg",           "#ecebeb", "ui-chrome", "list highlight fg"),
    ("ui: listWarning fg",             "#d19a66", "ui-chrome", "list warning (=whiskey)"),
    ("ui: tab activeBorder",           "#b4b4b4", "ui-chrome", "active tab bottom border"),
    ("ui: settings headerFg",          "#ffffff", "ui-chrome", "settings header"),
    ("ui: descriptionFg",             "#abb2bf", "ui-chrome", "description foreground"),
    ("ui: inlayHint bg",              "#2c313c", "ui-chrome", "inlay hint bg"),
    ("ui: inlayHint fg",              "#abb2bf", "ui-chrome", "inlay hint fg"),

    # ── Terminal ANSI (normal) ───────────────────────────────────────────────
    ("ansi: black",    "#3f4451", "ansi-normal", "ANSI black"),
    ("ansi: red",      "#e05561", "ansi-normal", "ANSI red"),
    ("ansi: green",    "#8cc265", "ansi-normal", "ANSI green"),
    ("ansi: yellow",   "#d18f52", "ansi-normal", "ANSI yellow"),
    ("ansi: blue",     "#4aa5f0", "ansi-normal", "ANSI blue"),
    ("ansi: cyan",     "#42b3c2", "ansi-normal", "ANSI cyan"),
    ("ansi: magenta",  "#c162de", "ansi-normal", "ANSI magenta"),
    ("ansi: white",    "#d7dae0", "ansi-normal", "ANSI white"),

    # ── Terminal ANSI (bright) ───────────────────────────────────────────────
    ("ansi-br: black",   "#4f5666", "ansi-bright", "ANSI bright black"),
    ("ansi-br: red",     "#ff616e", "ansi-bright", "ANSI bright red"),
    ("ansi-br: green",   "#a5e075", "ansi-bright", "ANSI bright green"),
    ("ansi-br: yellow",  "#f0a45d", "ansi-bright", "ANSI bright yellow"),
    ("ansi-br: blue",    "#4dc4ff", "ansi-bright", "ANSI bright blue"),
    ("ansi-br: cyan",    "#4cd1e0", "ansi-bright", "ANSI bright cyan"),
    ("ansi-br: magenta", "#de73ff", "ansi-bright", "ANSI bright magenta"),
    ("ansi-br: white",   "#e6e6e6", "ansi-bright", "ANSI bright white"),

    # ── Diagnostic colors ────────────────────────────────────────────────────
    ("diag: error token",    "#f44747", "diagnostic", "error token / illegal"),
    ("diag: editorError",    "#c24038", "diagnostic", "error squiggles"),
    ("diag: deepRed",        "#BE5046", "diagnostic", "PHP embedded / special error"),
    ("diag: editorWarning",  "#d19a66", "diagnostic", "warning squiggles (=whiskey)"),
    ("diag: info token",     "#61afef", "diagnostic", "info token (=malibu)"),
    ("diag: debug token",    "#c678dd", "diagnostic", "debug token (=purple)"),
    ("diag: cursor",         "#528bff", "diagnostic", "editor cursor"),

    # ── Diff / gutter ────────────────────────────────────────────────────────
    ("diff: gutter added",    "#109868", "diff", "gutter added bg"),
    ("diff: gutter deleted",  "#9A353D", "diff", "gutter deleted bg"),
    ("diff: gutter modified", "#948B60", "diff", "gutter modified bg"),
    ("diff: inserted text bg","#00809b", "diff", "diff inserted bg (before alpha 33)"),

    # ── Bracket highlight colors ─────────────────────────────────────────────
    ("bracket: pair 1",  "#d19a66", "bracket", "bracket pair 1 (=whiskey)"),
    ("bracket: pair 2",  "#c678dd", "bracket", "bracket pair 2 (=purple)"),
    ("bracket: pair 3",  "#56b6c2", "bracket", "bracket pair 3 (=fountainBlue)"),
]


# ═══════════════════════════════════════════════════════════════════════════════
# CONVERSION: Hex → sRGB → OKLCH
# ═══════════════════════════════════════════════════════════════════════════════

def hex_to_srgb(h: str) -> np.ndarray:
    """'#rrggbb' or '#rrggbbaa' → [0,1] sRGB (ignore alpha)."""
    h = h.lstrip("#")
    if len(h) == 8:
        h = h[:6]  # strip alpha
    return np.array([int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)])


def srgb_to_oklch(rgb: np.ndarray) -> tuple[float, float, float]:
    linear = colour.models.eotf_sRGB(rgb)
    xyz = colour.RGB_to_XYZ(linear, colour.RGB_COLOURSPACES["sRGB"])
    lab = colour.XYZ_to_Oklab(xyz)
    L, a, b = lab
    C = np.sqrt(a**2 + b**2)
    H = np.degrees(np.arctan2(b, a)) % 360
    return float(L), float(C), float(H)


# ═══════════════════════════════════════════════════════════════════════════════
# BUILD DATAFRAME
# ═══════════════════════════════════════════════════════════════════════════════

rows = []
for name, hexval, category, role in COLORS:
    rgb = hex_to_srgb(hexval)
    L, C, H = srgb_to_oklch(rgb)
    rows.append({
        "name": name, "hex": hexval, "category": category, "role": role,
        "variant": "classic",
        "R": rgb[0], "G": rgb[1], "B": rgb[2],
        "L": L, "C": C, "H": H,
    })

df = pd.DataFrame(rows)


# ═══════════════════════════════════════════════════════════════════════════════
# CONSOLE REPORT
# ═══════════════════════════════════════════════════════════════════════════════

HRULE = "═" * 100

def print_category(cat_name: str, subset: pd.DataFrame, sort_by="L"):
    subset = subset.sort_values(sort_by)
    print(f"\n{'─' * 100}")
    print(f"  CATEGORY: {cat_name.upper()}  ({len(subset)} colors)")
    print(f"{'─' * 100}")
    print(f"  {'Name':<40s} {'Hex':<10s} {'L':>6s} {'C':>8s} {'H':>7s}  Role")
    print(f"  {'─'*40} {'─'*9} {'─'*6} {'─'*8} {'─'*7}  {'─'*30}")
    for _, r in subset.iterrows():
        print(f"  {r['name']:<40s} {r['hex']:<10s} {r['L']:6.3f} {r['C']:8.4f} {r['H']:7.1f}°  {r['role']}")

    # Stats
    if len(subset) > 1:
        Lm, Ls = subset["L"].mean(), subset["L"].std()
        Cm, Cs = subset["C"].mean(), subset["C"].std()
        Lmin, Lmax = subset["L"].min(), subset["L"].max()
        Cmin, Cmax = subset["C"].min(), subset["C"].max()
        print(f"\n  Lightness:  mean={Lm:.3f}  std={Ls:.3f}  range=[{Lmin:.3f}, {Lmax:.3f}]  span={Lmax-Lmin:.3f}")
        print(f"  Chroma:     mean={Cm:.4f}  std={Cs:.4f}  range=[{Cmin:.4f}, {Cmax:.4f}]  span={Cmax-Cmin:.4f}")
        if subset["C"].mean() > 0.03:
            Hmin, Hmax = subset["H"].min(), subset["H"].max()
            print(f"  Hue:        range=[{Hmin:.0f}°, {Hmax:.0f}°]")


print(f"\n{HRULE}")
print(f"  OneDark Pro (Classic/Default) — Comprehensive OKLCH Analysis")
print(f"  Total colors: {len(df)}")
print(f"{HRULE}")

categories_order = [
    "syntax-accent", "neutral", "background", "selection",
    "ui-chrome", "ansi-normal", "ansi-bright",
    "diagnostic", "diff", "bracket",
]

for cat in categories_order:
    subset = df[df["category"] == cat]
    if len(subset) == 0:
        continue
    sort = "H" if cat in ("syntax-accent", "ansi-normal", "ansi-bright", "bracket") else "L"
    print_category(cat, subset, sort_by=sort)


# ═══════════════════════════════════════════════════════════════════════════════
# DEEP ANALYSIS: Background Ramp
# ═══════════════════════════════════════════════════════════════════════════════

bgs = df[df["category"] == "background"].sort_values("L")
print(f"\n\n{HRULE}")
print(f"  DEEP DIVE: Background Ramp (darkest → lightest)")
print(f"{HRULE}")
print(f"\n  Step analysis (L steps between consecutive bg colors):")
prev_L = None
for _, r in bgs.iterrows():
    delta = f"  ΔL={r['L'] - prev_L:+.3f}" if prev_L is not None else ""
    print(f"    L={r['L']:.3f}  C={r['C']:.4f}  H={r['H']:.1f}°  {r['hex']:<10s} {r['name']}{delta}")
    prev_L = r["L"]

print(f"\n  Background hue consistency: all backgrounds cluster near H≈{bgs['H'].mean():.0f}° (blue-ish)")
print(f"  Background chroma range: [{bgs['C'].min():.4f}, {bgs['C'].max():.4f}]")
print(f"  → Backgrounds have very low chroma but a consistent blue hue tint")
print(f"  → Darkest to lightest spans L=[{bgs['L'].min():.3f}, {bgs['L'].max():.3f}] = {bgs['L'].max()-bgs['L'].min():.3f} range")


# ═══════════════════════════════════════════════════════════════════════════════
# DEEP ANALYSIS: Neutral / Grey Ramp
# ═══════════════════════════════════════════════════════════════════════════════

neutrals = df[df["category"] == "neutral"].copy()
# Filter to opaque colors only (no alpha hex)
neutrals_opaque = neutrals[neutrals["hex"].str.len() <= 7].sort_values("L")

print(f"\n\n{HRULE}")
print(f"  DEEP DIVE: Neutral / Grey Ramp (opaque only)")
print(f"{HRULE}")
print(f"\n  Step analysis:")
prev_L = None
for _, r in neutrals_opaque.iterrows():
    delta = f"  ΔL={r['L'] - prev_L:+.3f}" if prev_L is not None else ""
    print(f"    L={r['L']:.3f}  C={r['C']:.4f}  H={r['H']:.1f}°  {r['hex']:<10s} {r['name']}{delta}")
    prev_L = r["L"]

print(f"\n  Neutral hue: all near H≈{neutrals_opaque['H'].mean():.0f}° (same blue tint as backgrounds)")
print(f"  Neutral chroma: very low [{neutrals_opaque['C'].min():.4f}, {neutrals_opaque['C'].max():.4f}]")
print(f"  → Entire neutral+bg system shares the same hue axis (~{neutrals_opaque['H'].mean():.0f}°)")


# ═══════════════════════════════════════════════════════════════════════════════
# DEEP ANALYSIS: Syntax Accent Hue Slots (K-Means)
# ═══════════════════════════════════════════════════════════════════════════════

accents = df[df["category"] == "syntax-accent"].copy()
accents_sorted = accents.sort_values("H")

print(f"\n\n{HRULE}")
print(f"  DEEP DIVE: 7 Syntax Accent Hue Slots")
print(f"{HRULE}")

print(f"\n  Hue distribution (sorted):")
for _, r in accents_sorted.iterrows():
    print(f"    {r['name']:<15s}  H={r['H']:6.1f}°  L={r['L']:.3f}  C={r['C']:.4f}")

# Gap analysis between adjacent hues
hues = accents_sorted["H"].values
gaps = np.diff(hues)
# Also the wrap-around gap
wrap_gap = (360 - hues[-1]) + hues[0]
all_gaps = np.append(gaps, wrap_gap)
names = accents_sorted["name"].values

print(f"\n  Inter-hue gaps:")
for i, g in enumerate(gaps):
    print(f"    {names[i]:<15s} → {names[i+1]:<15s}:  Δ={g:5.1f}°")
print(f"    {names[-1]:<15s} → {names[0]:<15s}:  Δ={wrap_gap:5.1f}° (wrap)")

print(f"\n  Gap stats: mean={all_gaps.mean():.1f}° (ideal=51.4°)  std={all_gaps.std():.1f}°")
print(f"  Smallest gap: {all_gaps.min():.1f}° (orange↔yellow at ~64°→82°)")
print(f"  Largest gap:  {all_gaps.max():.1f}° (purple→red wrap)")

# Lightness/chroma uniformity
print(f"\n  Lightness uniformity:")
print(f"    mean L = {accents['L'].mean():.3f}  std = {accents['L'].std():.3f}")
print(f"    Brightest: {accents.loc[accents['L'].idxmax(), 'name']} L={accents['L'].max():.3f}")
print(f"    Darkest:   {accents.loc[accents['L'].idxmin(), 'name']} L={accents['L'].min():.3f}")
print(f"    Range:     {accents['L'].max() - accents['L'].min():.3f}")

print(f"\n  Chroma uniformity:")
print(f"    mean C = {accents['C'].mean():.4f}  std = {accents['C'].std():.4f}")
print(f"    Most vivid:  {accents.loc[accents['C'].idxmax(), 'name']} C={accents['C'].max():.4f}")
print(f"    Most muted:  {accents.loc[accents['C'].idxmin(), 'name']} C={accents['C'].min():.4f}")
print(f"    Range:       {accents['C'].max() - accents['C'].min():.4f}")


# ═══════════════════════════════════════════════════════════════════════════════
# ANSI vs Syntax accent comparison
# ═══════════════════════════════════════════════════════════════════════════════

ansi_norm = df[df["category"] == "ansi-normal"]
ansi_bright = df[df["category"] == "ansi-bright"]

print(f"\n\n{HRULE}")
print(f"  COMPARISON: Syntax Accent vs ANSI Normal vs ANSI Bright")
print(f"{HRULE}")

# Match by hue proximity
accent_hues = {r["name"]: r["H"] for _, r in accents.iterrows()}
print(f"\n  Hue alignment (syntax → ansi normal → ansi bright):")
print(f"  {'Accent':<15s} {'H°':>6s} {'L':>5s} {'C':>7s}  │  {'ANSI norm':>10s} {'H°':>6s} {'L':>5s} {'C':>7s}  │  {'ANSI bright':>12s} {'H°':>6s} {'L':>5s} {'C':>7s}")
print(f"  {'─'*15} {'─'*6} {'─'*5} {'─'*7}  │  {'─'*10} {'─'*6} {'─'*5} {'─'*7}  │  {'─'*12} {'─'*6} {'─'*5} {'─'*7}")

hue_pairs = [
    ("coral",        "ansi: red",     "ansi-br: red"),
    ("whiskey",      "ansi: yellow",  "ansi-br: yellow"),
    ("green",        "ansi: green",   "ansi-br: green"),
    ("fountainBlue", "ansi: cyan",    "ansi-br: cyan"),
    ("malibu",       "ansi: blue",    "ansi-br: blue"),
    ("purple",       "ansi: magenta", "ansi-br: magenta"),
]

for acc_name, ansi_n, ansi_b in hue_pairs:
    a = df[df["name"] == acc_name].iloc[0]
    n = df[df["name"] == ansi_n].iloc[0]
    b = df[df["name"] == ansi_b].iloc[0]
    print(f"  {a['name']:<15s} {a['H']:6.1f} {a['L']:5.3f} {a['C']:7.4f}  │  "
          f"{n['name']:>10s} {n['H']:6.1f} {n['L']:5.3f} {n['C']:7.4f}  │  "
          f"{b['name']:>12s} {b['H']:6.1f} {b['L']:5.3f} {b['C']:7.4f}")
    dH_n = abs(a["H"] - n["H"])
    dH_b = abs(a["H"] - b["H"])
    print(f"  {'':15s} {'':6s} {'':5s} {'':7s}  │  {'ΔH=':>10s}{dH_n:5.1f}° {'':5s} {'':7s}  │  {'ΔH=':>12s}{dH_b:5.1f}° {'':5s} {'':7s}")


# ═══════════════════════════════════════════════════════════════════════════════
# SUMMARY: Key parameters for palette design
# ═══════════════════════════════════════════════════════════════════════════════

print(f"\n\n{HRULE}")
print(f"  DESIGN PARAMETERS — Key values for OKLCH palette construction")
print(f"{HRULE}")

print(f"""
  ┌──────────────────────────────────────────────────────────────────────┐
  │  LIGHTNESS LAYERS (L)                                               │
  ├──────────────────────────────────────────────────────────────────────┤
  │  Deepest bg:      L ≈ {df[df['name'].str.contains('darkest')]['L'].values[0]:.3f}                                       │
  │  Main bg:         L ≈ {df[df['name'].str.contains('editor \\(main')]['L'].values[0]:.3f}                                       │
  │  Cursor line bg:  L ≈ {df[df['name'].str.contains('cursorLine')]['L'].values[0]:.3f}                                       │
  │  UI surface bg:   L ≈ {bgs[(bgs['L'] > 0.3) & (bgs['L'] < 0.45)]['L'].mean():.3f}                                       │
  │  Line numbers:    L ≈ {df[df['name'].str.contains('lineNr: inactive')]['L'].values[0]:.3f}                                       │
  │  Comments:        L ≈ {df[df['name'].str.contains('lightDark')]['L'].values[0]:.3f}                                       │
  │  Syntax accents:  L ≈ {accents['L'].mean():.3f}  (σ={accents['L'].std():.3f})                             │
  │  Foreground:      L ≈ {df[df['name'].str.contains('lightWhite')]['L'].values[0]:.3f}                                       │
  │  Bright fg:       L ≈ {df[df['name'].str.contains('d7dae0')]['L'].values[0]:.3f}                                       │
  ├──────────────────────────────────────────────────────────────────────┤
  │  CHROMA LAYERS (C)                                                  │
  ├──────────────────────────────────────────────────────────────────────┤
  │  Backgrounds:     C ≈ {bgs['C'].mean():.4f}  (near achromatic + blue tint)          │
  │  Neutrals:        C ≈ {neutrals_opaque['C'].mean():.4f}  (slight blue desaturation)           │
  │  Syntax accents:  C ≈ {accents['C'].mean():.4f}  (σ={accents['C'].std():.4f})                     │
  │  ANSI normal:     C ≈ {ansi_norm[~ansi_norm['name'].str.contains('black|white')]['C'].mean():.4f}  (chromatic only)                        │
  │  ANSI bright:     C ≈ {ansi_bright[~ansi_bright['name'].str.contains('black|white')]['C'].mean():.4f}  (chromatic only)                        │
  ├──────────────────────────────────────────────────────────────────────┤
  │  HUE SLOTS (H)                                                     │
  ├──────────────────────────────────────────────────────────────────────┤""")

for _, r in accents_sorted.iterrows():
    print(f"  │  {r['name']:<15s}  H ≈ {r['H']:5.1f}°  ({r['role']:<45s}) │")

print(f"""  ├──────────────────────────────────────────────────────────────────────┤
  │  NEUTRAL HUE AXIS                                                  │
  │  All bg + neutral colors: H ≈ {neutrals_opaque['H'].mean():.0f}° (desaturated blue)              │
  └──────────────────────────────────────────────────────────────────────┘
""")

# Contrast ratios (lightness-based approximation in Oklch)
print(f"  Approximate lightness contrasts (L difference):")
main_bg_L = df[df["name"].str.contains("editor \\(main")]["L"].values[0]
print(f"    Editor bg → foreground:     ΔL = {df[df['name'].str.contains('lightWhite')]['L'].values[0] - main_bg_L:.3f}")
print(f"    Editor bg → comments:       ΔL = {df[df['name'].str.contains('lightDark')]['L'].values[0] - main_bg_L:.3f}")
print(f"    Editor bg → line numbers:   ΔL = {df[df['name'].str.contains('lineNr: inactive')]['L'].values[0] - main_bg_L:.3f}")
print(f"    Editor bg → accent mean:    ΔL = {accents['L'].mean() - main_bg_L:.3f}")
print(f"    Editor bg → cursorLine bg:  ΔL = {df[df['name'].str.contains('cursorLine')]['L'].values[0] - main_bg_L:.3f}")
print(f"    Editor bg → deepest bg:     ΔL = {df[df['name'].str.contains('darkest')]['L'].values[0] - main_bg_L:.3f}")


# ═══════════════════════════════════════════════════════════════════════════════
# VISUALIZATION
# ═══════════════════════════════════════════════════════════════════════════════

outdir = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(outdir, exist_ok=True)

fig = plt.figure(figsize=(24, 20), facecolor="#1e1e2e")
fig.suptitle("OneDark Pro (Classic) — Comprehensive OKLCH Analysis",
             fontsize=20, color="white", y=0.99)

cat_colors = {
    "syntax-accent": "#e5c07b",
    "neutral":       "#abb2bf",
    "background":    "#3f4451",
    "selection":     "#677696",
    "ui-chrome":     "#4d78cc",
    "ansi-normal":   "#61afef",
    "ansi-bright":   "#4dc4ff",
    "diagnostic":    "#f44747",
    "diff":          "#109868",
    "bracket":       "#c678dd",
}

# ── 1. Hue wheel (polar) ─────────────────────────────────────────────────────
ax1 = fig.add_subplot(331, polar=True, facecolor="#1e1e2e")
ax1.set_title("All Colors — Hue Wheel", color="white", fontsize=11, pad=15)
for cat in categories_order:
    sub = df[df["category"] == cat]
    if len(sub) == 0:
        continue
    theta = np.radians(sub["H"])
    ax1.scatter(theta, sub["C"], c=cat_colors.get(cat, "#888"), s=40, alpha=0.8,
                label=cat, edgecolors="white", linewidth=0.3)
ax1.set_ylim(0, 0.25)
ax1.set_facecolor("#1e1e2e")
ax1.tick_params(colors="white", labelsize=7)
ax1.grid(color="#333", alpha=0.4)
ax1.legend(loc="upper right", fontsize=6, facecolor="#2e2e3e", edgecolor="#444",
           labelcolor="white", bbox_to_anchor=(1.35, 1.1))

# ── 2. L vs C scatter ────────────────────────────────────────────────────────
ax2 = fig.add_subplot(332, facecolor="#1e1e2e")
ax2.set_title("Lightness vs Chroma — All Colors", color="white", fontsize=11)
for cat in categories_order:
    sub = df[df["category"] == cat]
    if len(sub) == 0:
        continue
    ax2.scatter(sub["C"], sub["L"], c=cat_colors.get(cat, "#888"), s=40, alpha=0.8,
                label=cat, edgecolors="white", linewidth=0.3)
ax2.set_xlabel("Chroma (C)", color="white", fontsize=9)
ax2.set_ylabel("Lightness (L)", color="white", fontsize=9)
ax2.tick_params(colors="white", labelsize=7)
ax2.grid(color="#333", alpha=0.4)
ax2.legend(fontsize=6, facecolor="#2e2e3e", edgecolor="#444", labelcolor="white")

# ── 3. Background ramp ───────────────────────────────────────────────────────
ax3 = fig.add_subplot(333, facecolor="#1e1e2e")
ax3.set_title("Background Ramp (L steps)", color="white", fontsize=11)
bgs_sorted = bgs.sort_values("L")
y_pos = range(len(bgs_sorted))
for i, (_, r) in enumerate(bgs_sorted.iterrows()):
    ax3.barh(i, r["L"], color=r["hex"], height=0.7, edgecolor="#555", linewidth=0.3)
    ax3.text(r["L"] + 0.01, i, f"L={r['L']:.3f}", color="white", fontsize=7, va="center")
ax3.set_yticks(list(y_pos))
ax3.set_yticklabels([n.replace("bg: ", "") for n in bgs_sorted["name"]],
                     fontsize=6, color="white")
ax3.set_xlabel("Lightness (L)", color="white", fontsize=9)
ax3.tick_params(colors="white", labelsize=7)
ax3.set_xlim(0, 0.55)

# ── 4. Neutral ramp ──────────────────────────────────────────────────────────
ax4 = fig.add_subplot(334, facecolor="#1e1e2e")
ax4.set_title("Neutral Ramp (L steps)", color="white", fontsize=11)
for i, (_, r) in enumerate(neutrals_opaque.iterrows()):
    ax4.barh(i, r["L"], color=r["hex"], height=0.7, edgecolor="#555", linewidth=0.3)
    ax4.text(r["L"] + 0.01, i, f"L={r['L']:.3f} C={r['C']:.4f}", color="white", fontsize=7, va="center")
ax4.set_yticks(list(range(len(neutrals_opaque))))
ax4.set_yticklabels([n.split(":")[1].strip()[:20] if ":" in n else n[:20]
                     for n in neutrals_opaque["name"]], fontsize=6, color="white")
ax4.set_xlabel("Lightness (L)", color="white", fontsize=9)
ax4.tick_params(colors="white", labelsize=7)
ax4.set_xlim(0, 1.1)

# ── 5. Accent L & C bars ─────────────────────────────────────────────────────
ax5 = fig.add_subplot(335, facecolor="#1e1e2e")
ax5.set_title("Syntax Accent — L & C per Hue", color="white", fontsize=11)
x = range(len(accents_sorted))
bar_colors = [r["hex"] for _, r in accents_sorted.iterrows()]
ax5.bar([i - 0.18 for i in x], accents_sorted["L"], width=0.35,
        color=bar_colors, alpha=0.9, label="L")
ax5.bar([i + 0.18 for i in x], accents_sorted["C"], width=0.35,
        color=bar_colors, alpha=0.5, label="C", hatch="//")
ax5.axhline(accents["L"].mean(), color="#e5c07b", ls="--", alpha=0.6,
            label=f"L̄={accents['L'].mean():.3f}")
ax5.axhline(accents["C"].mean(), color="#61afef", ls="--", alpha=0.6,
            label=f"C̄={accents['C'].mean():.4f}")
ax5.set_xticks(list(x))
ax5.set_xticklabels([n[:12] for n in accents_sorted["name"]],
                     rotation=35, ha="right", fontsize=7, color="white")
ax5.tick_params(colors="white", labelsize=7)
ax5.legend(fontsize=6, facecolor="#2e2e3e", edgecolor="#444", labelcolor="white")

# ── 6. Accent hue gap chart ──────────────────────────────────────────────────
ax6 = fig.add_subplot(336, facecolor="#1e1e2e")
ax6.set_title("Hue Gaps Between Adjacent Accents", color="white", fontsize=11)
gap_labels = [f"{names[i][:8]}→{names[i+1][:8]}" for i in range(len(gaps))]
gap_labels.append(f"{names[-1][:8]}→{names[0][:8]}")
bar_c = [bar_colors[i] for i in range(len(gaps))] + [bar_colors[-1]]
ax6.barh(range(len(all_gaps)), all_gaps, color=bar_c, alpha=0.8, edgecolor="white", linewidth=0.3)
ax6.axvline(360/7, color="#e5c07b", ls="--", alpha=0.7, label=f"Ideal=51.4°")
for i, g in enumerate(all_gaps):
    ax6.text(g + 1, i, f"{g:.1f}°", color="white", fontsize=7, va="center")
ax6.set_yticks(range(len(all_gaps)))
ax6.set_yticklabels(gap_labels, fontsize=7, color="white")
ax6.set_xlabel("Hue gap (degrees)", color="white", fontsize=9)
ax6.tick_params(colors="white", labelsize=7)
ax6.legend(fontsize=7, facecolor="#2e2e3e", edgecolor="#444", labelcolor="white")

# ── 7. ANSI normal vs bright (L comparison) ─────────────────────────────────
ax7 = fig.add_subplot(337, facecolor="#1e1e2e")
ax7.set_title("ANSI Normal vs Bright (L)", color="white", fontsize=11)
ansi_hues = ["black", "red", "green", "yellow", "blue", "cyan", "magenta", "white"]
norm_L = [df[df["name"] == f"ansi: {h}"]["L"].values[0] for h in ansi_hues]
bright_L = [df[df["name"] == f"ansi-br: {h}"]["L"].values[0] for h in ansi_hues]
x7 = range(len(ansi_hues))
ax7.bar([i - 0.2 for i in x7], norm_L, width=0.35, alpha=0.8, label="Normal",
        color=[df[df["name"] == f"ansi: {h}"]["hex"].values[0] for h in ansi_hues],
        edgecolor="white", linewidth=0.3)
ax7.bar([i + 0.2 for i in x7], bright_L, width=0.35, alpha=0.8, label="Bright",
        color=[df[df["name"] == f"ansi-br: {h}"]["hex"].values[0] for h in ansi_hues],
        edgecolor="white", linewidth=0.3)
ax7.set_xticks(list(x7))
ax7.set_xticklabels(ansi_hues, fontsize=7, color="white", rotation=30, ha="right")
ax7.set_ylabel("Lightness (L)", color="white", fontsize=9)
ax7.tick_params(colors="white", labelsize=7)
ax7.legend(fontsize=7, facecolor="#2e2e3e", edgecolor="#444", labelcolor="white")

# ── 8. Full lightness histogram ──────────────────────────────────────────────
ax8 = fig.add_subplot(338, facecolor="#1e1e2e")
ax8.set_title("Lightness Distribution (all colors)", color="white", fontsize=11)
for cat in ["background", "neutral", "syntax-accent", "ansi-normal", "diagnostic"]:
    sub = df[df["category"] == cat]
    ax8.hist(sub["L"], bins=20, alpha=0.5, color=cat_colors.get(cat, "#888"),
             label=cat, range=(0, 1))
ax8.set_xlabel("Lightness (L)", color="white", fontsize=9)
ax8.set_ylabel("Count", color="white", fontsize=9)
ax8.tick_params(colors="white", labelsize=7)
ax8.legend(fontsize=6, facecolor="#2e2e3e", edgecolor="#444", labelcolor="white")

# ── 9. Swatches with full OKLCH annotations ──────────────────────────────────
ax9 = fig.add_subplot(339, facecolor="#1e1e2e")
ax9.set_title("Syntax Accent Swatches + OKLCH", color="white", fontsize=11)
ax9.set_xlim(0, 12)
ax9.set_ylim(0, len(accents_sorted) + 1)
ax9.axis("off")

for i, (_, row) in enumerate(accents_sorted.iterrows()):
    y = len(accents_sorted) - i
    rect = FancyBboxPatch((0.3, y - 0.35), 2.0, 0.7,
                           boxstyle="round,pad=0.1",
                           facecolor=row["hex"], edgecolor="white", linewidth=0.5)
    ax9.add_patch(rect)
    ax9.text(2.6, y, f"{row['name']}", fontsize=8, color="white", va="center")
    ax9.text(6.0, y,
             f"L={row['L']:.3f}  C={row['C']:.4f}  H={row['H']:.1f}°",
             fontsize=7, color="#aaa", va="center", family="monospace")

plt.tight_layout(rect=[0, 0, 1, 0.97])
outpath = os.path.join(outdir, "oklch_full_analysis.png")
fig.savefig(outpath, dpi=150, facecolor=fig.get_facecolor())
print(f"\n  Saved figure → {outpath}")

csv_path = os.path.join(outdir, "oklch_full_data.csv")
df.to_csv(csv_path, index=False, float_format="%.4f")
print(f"  Saved data   → {csv_path}")

plt.close()
print("\nDone.")
