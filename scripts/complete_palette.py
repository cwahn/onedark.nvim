#!/usr/bin/env python3
"""
Background & Neutral Ramp Design + ANSI Colors

Design strategy:
  - Backgrounds: Keep OneDark's signature blue tint (H≈265°), with chroma
    proportional to original. Lightness from original.
  - Neutrals (fg): Same blue tint, lightness from original.
  - ANSI normal: CAM16 J=52, M=35 (dimmer than accents, same vividness)
  - ANSI bright: CAM16 J=68, M=40 (brighter, slightly more vivid)
  - Diagnostics: derived from accents with adjusted J/M for function
"""

import numpy as np
import colour
import os
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe

# ═══════════════════════════════════════════════════════════════════════════════
# COLOR UTILITIES
# ═══════════════════════════════════════════════════════════════════════════════

def hex_to_srgb(h):
    h = h.lstrip("#")[:6]
    return np.array([int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)])

def srgb_to_oklch(rgb):
    XYZ = colour.sRGB_to_XYZ(rgb)
    Lab = colour.XYZ_to_Oklab(XYZ)
    L, a, b = Lab
    C = np.sqrt(a**2 + b**2)
    H = np.degrees(np.arctan2(b, a)) % 360
    return L, C, H

def oklch_to_xyz(L, C, H_deg):
    H_r = np.radians(H_deg)
    return colour.Oklab_to_XYZ(np.array([L, C * np.cos(H_r), C * np.sin(H_r)]))

def oklch_to_srgb(L, C, H_deg):
    return colour.XYZ_to_sRGB(oklch_to_xyz(L, C, H_deg))

def oklch_to_hex(L, C, H_deg):
    rgb = np.clip(oklch_to_srgb(L, C, H_deg), 0, 1)
    return '#{:02x}{:02x}{:02x}'.format(*[int(round(v * 255)) for v in rgb])

def in_srgb(L, C, H_deg, tol=-0.002):
    rgb = oklch_to_srgb(L, C, H_deg)
    return np.all(rgb >= tol) and np.all(rgb <= 1.0 + abs(tol))

def max_chroma_srgb(L, H_deg, tol=0.0005):
    lo, hi = 0.0, 0.4
    for _ in range(80):
        mid = (lo + hi) / 2
        if in_srgb(L, mid, H_deg): lo = mid
        else: hi = mid
        if hi - lo < tol: break
    return lo

XYZ_W = colour.xy_to_XYZ(colour.CCS_ILLUMINANTS['CIE 1931 2 Degree Standard Observer']['D65']) * 100

def compute_cam16(XYZ_arr):
    return colour.appearance.XYZ_to_CAM16(XYZ_arr * 100, XYZ_W, 16, 20)

def get_cam16_JM(L, C, H_deg):
    cam = compute_cam16(oklch_to_xyz(L, C, H_deg))
    return float(cam.J), float(cam.M)

def find_C_for_target_M(target_M, L, H_deg):
    """Binary search OKLCH C to achieve target CAM16 M at given L, H."""
    hi = max_chroma_srgb(L, H_deg)
    M_max = float(compute_cam16(oklch_to_xyz(L, hi, H_deg)).M)
    if target_M > M_max:
        return hi, M_max, True
    lo = 0.001
    for _ in range(80):
        mid = (lo + hi) / 2
        M_mid = float(compute_cam16(oklch_to_xyz(L, mid, H_deg)).M)
        if M_mid < target_M: lo = mid
        else: hi = mid
        if hi - lo < 1e-6: break
    c = (lo + hi) / 2
    return c, float(compute_cam16(oklch_to_xyz(L, c, H_deg)).M), False

def find_LC_for_JM(target_J, target_M, H_deg, L_lo=0.3, L_hi=0.95):
    """2D search: find (L, C) that produces exactly (J, M) in CAM16."""
    best_L, best_C = 0.7, 0.1
    for _ in range(300):
        L = (L_lo + L_hi) / 2
        cmax = max_chroma_srgb(L, H_deg)
        # Check if target M is achievable at this L
        M_max = float(compute_cam16(oklch_to_xyz(L, cmax, H_deg)).M)
        if target_M > M_max:
            # Need to change L — if J is too high, lower L; if too low, raise L
            J_at_max = float(compute_cam16(oklch_to_xyz(L, cmax, H_deg)).J)
            if J_at_max < target_J:
                L_lo = L
            else:
                L_hi = L
            if L_hi - L_lo < 0.0001:
                best_L, best_C = L, cmax
                break
            continue
        C_lo, C_hi = 0.001, cmax
        for _ in range(80):
            C = (C_lo + C_hi) / 2
            M = float(compute_cam16(oklch_to_xyz(L, C, H_deg)).M)
            if M < target_M: C_lo = C
            else: C_hi = C
            if C_hi - C_lo < 1e-6: break
        C_found = (C_lo + C_hi) / 2
        J = float(compute_cam16(oklch_to_xyz(L, C_found, H_deg)).J)
        best_L, best_C = L, C_found
        if abs(J - target_J) < 0.02:
            break
        if J < target_J: L_lo = L
        else: L_hi = L
        if L_hi - L_lo < 0.0001: break
    return best_L, best_C

# ═══════════════════════════════════════════════════════════════════════════════
# ORIGINAL DATA
# ═══════════════════════════════════════════════════════════════════════════════

# Background ramp (darkest → lightest)
BG_ORIG = [
    ("bg0: deepest",       "#181a1f"),
    ("bg1: input",         "#1d1f23"),
    ("bg2: sidebar",       "#21252b"),
    ("bg3: shadow",        "#23252c"),
    ("bg4: editor",        "#282c34"),
    ("bg5: cursorLine",    "#2c313c"),
    ("bg6: blockQuote",    "#2e3440"),
    ("bg7: btnSecondary",  "#30333d"),
    ("bg8: listHover",     "#323842"),
    ("bg9: listActive",    "#2c313a"),
    ("bg10: focusBorder",  "#3e4452"),
    ("bg11: button",       "#404754"),
    ("bg12: toggled",      "#525761"),
    ("bg13: bracketMatch", "#515a6b"),
]

# Neutral/foreground ramp (dim → bright)
FG_ORIG = [
    ("lineNr inactive",  "#495162"),
    ("comment dark",     "#5c6370"),
    ("gitDecor ignored", "#636b78"),
    ("comment light",    "#7f848e"),
    ("statusbar fg",     "#9da5b4"),
    ("main fg",          "#abb2bf"),
    ("btn secondary fg", "#c0bdbd"),
    ("activityBar fg",   "#d7dae0"),
    ("active tab fg",    "#dcdcdc"),
    ("list focus fg",    "#f0f0f0"),
]

print("=" * 120)
print("  BACKGROUND & NEUTRAL RAMP ANALYSIS")
print("=" * 120)

# Analyze original backgrounds
print("\n── Original Background Ramp → OKLCH ──\n")
print(f"  {'Name':<25s} {'Hex':<9s} {'L':>7s} {'C':>7s} {'H':>6s}")
print(f"  {'─'*25} {'─'*9} {'─'*7} {'─'*7} {'─'*6}")
bg_data = []
for name, hex_val in BG_ORIG:
    L, C, H = srgb_to_oklch(hex_to_srgb(hex_val))
    bg_data.append((name, hex_val, L, C, H))
    print(f"  {name:<25s} {hex_val:<9s} {L:7.4f} {C:7.4f} {H:6.1f}")

bg_Ls = [d[2] for d in bg_data]
bg_Cs = [d[3] for d in bg_data]
bg_Hs = [d[4] for d in bg_data]
print(f"\n  L range: {min(bg_Ls):.4f}–{max(bg_Ls):.4f}")
print(f"  C range: {min(bg_Cs):.4f}–{max(bg_Cs):.4f}")
print(f"  H range: {min(bg_Hs):.1f}–{max(bg_Hs):.1f}")
print(f"  Mean H: {np.mean(bg_Hs):.1f}, C: {np.mean(bg_Cs):.4f}")

# Analyze original neutrals
print("\n── Original Neutral/FG Ramp → OKLCH ──\n")
print(f"  {'Name':<25s} {'Hex':<9s} {'L':>7s} {'C':>7s} {'H':>6s}")
print(f"  {'─'*25} {'─'*9} {'─'*7} {'─'*7} {'─'*6}")
fg_data = []
for name, hex_val in FG_ORIG:
    L, C, H = srgb_to_oklch(hex_to_srgb(hex_val))
    fg_data.append((name, hex_val, L, C, H))
    print(f"  {name:<25s} {hex_val:<9s} {L:7.4f} {C:7.4f} {H:6.1f}")

fg_Ls = [d[2] for d in fg_data]
fg_Cs = [d[3] for d in fg_data]
fg_Hs = [d[4] for d in fg_data]
print(f"\n  L range: {min(fg_Ls):.4f}–{max(fg_Ls):.4f}")
print(f"  C range: {min(fg_Cs):.4f}–{max(fg_Cs):.4f}")
print(f"  H range: {min(fg_Hs):.1f}–{max(fg_Hs):.1f}")
print(f"  Mean H: {np.mean(fg_Hs):.1f}, C: {np.mean(fg_Cs):.4f}")

# ═══════════════════════════════════════════════════════════════════════════════
# DESIGN: Background ramp
# ═══════════════════════════════════════════════════════════════════════════════
# Strategy: preserve original L values, unify H to mean, preserve C ratios

BG_HUE = round(np.mean(bg_Hs), 1)  # Unified blue tint hue
BG_C_MEAN = np.mean(bg_Cs)

# We want 4 steps for palette.lua: bg0, bg1, bg2, bg3
# Map to: bg0=deepest, bg1=editor main, bg2=cursorLine, bg3=selection/visual
BG_DESIGN = [
    ("bg0", 0, "deepest (float bg)"),     # #181a1f
    ("bg1", 4, "editor main"),             # #282c34
    ("bg2", 5, "cursorLine"),              # #2c313c
    ("bg3", 8, "selection/visual"),         # #323842
]

print(f"\n── DESIGNED BACKGROUND RAMP (H={BG_HUE}°) ──\n")
print(f"  {'Slot':<6s} {'Orig hex':<9s} {'Orig L':>7s} {'Orig C':>7s} │ {'New L':>7s} {'New C':>7s} {'New H':>6s} │ {'New hex':<9s}")
print(f"  {'─'*6} {'─'*9} {'─'*7} {'─'*7} │ {'─'*7} {'─'*7} {'─'*6} │ {'─'*9}")

bg_result = {}
for slot, orig_idx, desc in BG_DESIGN:
    orig_name, orig_hex, orig_L, orig_C, orig_H = bg_data[orig_idx]
    # Keep L, scale C proportionally, unify H
    new_L = orig_L
    new_C = orig_C  # Keep original chroma (subtle blue tint)
    new_H = BG_HUE
    new_hex = oklch_to_hex(new_L, new_C, new_H)
    bg_result[slot] = {'L': new_L, 'C': new_C, 'H': new_H, 'hex': new_hex, 'desc': desc}
    print(f"  {slot:<6s} {orig_hex:<9s} {orig_L:7.4f} {orig_C:7.4f} │ {new_L:7.4f} {new_C:7.4f} {new_H:6.1f} │ {new_hex:<9s}  ({desc})")

# ═══════════════════════════════════════════════════════════════════════════════
# DESIGN: Neutral/FG ramp
# ═══════════════════════════════════════════════════════════════════════════════

FG_HUE = round(np.mean(fg_Hs), 1)

# fg0=dim (comments), fg1=medium (line numbers), fg2=main text, fg3=bright
FG_DESIGN = [
    ("fg0", 3, "comments"),                # #7f848e
    ("fg1", 4, "statusbar, medium"),       # #9da5b4
    ("fg2", 5, "main foreground"),         # #abb2bf
    ("fg3", 7, "bright fg"),               # #d7dae0
]

print(f"\n── DESIGNED NEUTRAL RAMP (H={FG_HUE}°) ──\n")
print(f"  {'Slot':<6s} {'Orig hex':<9s} {'Orig L':>7s} {'Orig C':>7s} │ {'New L':>7s} {'New C':>7s} {'New H':>6s} │ {'New hex':<9s}")
print(f"  {'─'*6} {'─'*9} {'─'*7} {'─'*7} │ {'─'*7} {'─'*7} {'─'*6} │ {'─'*9}")

fg_result = {}
for slot, orig_idx, desc in FG_DESIGN:
    orig_name, orig_hex, orig_L, orig_C, orig_H = fg_data[orig_idx]
    new_L = orig_L
    new_C = orig_C
    new_H = FG_HUE
    new_hex = oklch_to_hex(new_L, new_C, new_H)
    fg_result[slot] = {'L': new_L, 'C': new_C, 'H': new_H, 'hex': new_hex, 'desc': desc}
    print(f"  {slot:<6s} {orig_hex:<9s} {orig_L:7.4f} {orig_C:7.4f} │ {new_L:7.4f} {new_C:7.4f} {new_H:6.1f} │ {new_hex:<9s}  ({desc})")

# ═══════════════════════════════════════════════════════════════════════════════
# DESIGN: ANSI Colors
# ═══════════════════════════════════════════════════════════════════════════════

# ANSI hues follow the same 7 accent hues + black/white from neutrals
# Normal: slightly dimmer than syntax accents (J=55, same M=35)
# Bright: slightly brighter (J=68, M=40)

ANSI_HUES = {
    'red':     17.0,
    'green':   133.0,
    'yellow':  63.8,   # whiskey hue (orange-ish yellow)
    'blue':    245.3,
    'cyan':    206.4,
    'magenta': 318.2,
}

ANSI_NORMAL_J = 55.0
ANSI_NORMAL_M = 35.0
ANSI_BRIGHT_J = 68.0
ANSI_BRIGHT_M = 40.0

print(f"\n── ANSI NORMAL (J={ANSI_NORMAL_J}, M={ANSI_NORMAL_M}) ──\n")
print(f"  {'Color':<10s} {'H':>6s} {'L':>8s} {'C':>8s} {'J':>7s} {'M':>7s} {'Hex':<9s} {'OK?':>4s}")
print(f"  {'─'*10} {'─'*6} {'─'*8} {'─'*8} {'─'*7} {'─'*7} {'─'*9} {'─'*4}")

ansi_normal = {}
for name, H in ANSI_HUES.items():
    L, C = find_LC_for_JM(ANSI_NORMAL_J, ANSI_NORMAL_M, H)
    J, M = get_cam16_JM(L, C, H)
    hex_val = oklch_to_hex(L, C, H)
    ok = in_srgb(L, C, H)
    ansi_normal[name] = {'L': L, 'C': C, 'H': H, 'J': J, 'M': M, 'hex': hex_val}
    print(f"  {name:<10s} {H:6.1f} {L:8.4f} {C:8.4f} {J:7.2f} {M:7.2f} {hex_val:<9s} {'yes' if ok else 'NO':>4s}")

# ANSI black & white from neutrals
# black = slightly lighter than bg3, white = same as fg3
print(f"\n  ansi black: use bg slot ~ L≈0.37 (line numbers region)")
print(f"  ansi white: use fg3 slot")

print(f"\n── ANSI BRIGHT (J={ANSI_BRIGHT_J}, M={ANSI_BRIGHT_M}) ──\n")
print(f"  {'Color':<10s} {'H':>6s} {'L':>8s} {'C':>8s} {'J':>7s} {'M':>7s} {'Hex':<9s} {'OK?':>4s}")
print(f"  {'─'*10} {'─'*6} {'─'*8} {'─'*8} {'─'*7} {'─'*7} {'─'*9} {'─'*4}")

ansi_bright = {}
for name, H in ANSI_HUES.items():
    L, C = find_LC_for_JM(ANSI_BRIGHT_J, ANSI_BRIGHT_M, H)
    J, M = get_cam16_JM(L, C, H)
    hex_val = oklch_to_hex(L, C, H)
    ok = in_srgb(L, C, H)
    ansi_bright[name] = {'L': L, 'C': C, 'H': H, 'J': J, 'M': M, 'hex': hex_val}
    print(f"  {name:<10s} {H:6.1f} {L:8.4f} {C:8.4f} {J:7.2f} {M:7.2f} {hex_val:<9s} {'yes' if ok else 'NO':>4s}")

# ═══════════════════════════════════════════════════════════════════════════════
# DESIGN: Diagnostic & Special Colors
# ═══════════════════════════════════════════════════════════════════════════════

print(f"\n── DIAGNOSTIC COLORS ──\n")
# error: red hue, high M (attention-grabbing), J=55 (darker than accents)
# warning: orange hue, moderate M, J=62 (same as accents — it's the whiskey slot)
# info: blue hue, J=62, M=35 (same as accent)
# hint: cyan hue, J=62, M=25 (subtler than info)
# ok: green hue, J=62, M=35 (same as accent)

DIAG_SPEC = [
    ("error",    17.0,  50.0, 45.0),  # red, darker, very vivid
    ("warning",  63.8,  62.0, 35.0),  # orange = accent whiskey
    ("info",     245.3, 62.0, 35.0),  # blue = accent malibu
    ("hint",     206.4, 62.0, 25.0),  # cyan, subtler
    ("ok",       133.0, 62.0, 35.0),  # green = accent green
]

print(f"  {'Role':<10s} {'H':>6s} {'tgtJ':>5s} {'tgtM':>5s} {'L':>8s} {'C':>8s} {'J':>7s} {'M':>7s} {'Hex':<9s}")
print(f"  {'─'*10} {'─'*6} {'─'*5} {'─'*5} {'─'*8} {'─'*8} {'─'*7} {'─'*7} {'─'*9}")

diag_result = {}
for role, H, tJ, tM in DIAG_SPEC:
    L, C = find_LC_for_JM(tJ, tM, H)
    J, M = get_cam16_JM(L, C, H)
    hex_val = oklch_to_hex(L, C, H)
    diag_result[role] = {'L': L, 'C': C, 'H': H, 'hex': hex_val, 'J': J, 'M': M}
    print(f"  {role:<10s} {H:6.1f} {tJ:5.0f} {tM:5.0f} {L:8.4f} {C:8.4f} {J:7.2f} {M:7.2f} {hex_val}")

# cursor: bright blue, distinct from malibu
CURSOR_H = 250.0  # slightly different from malibu's 245.3
L_cursor, C_cursor = find_LC_for_JM(58.0, 42.0, CURSOR_H)
cursor_hex = oklch_to_hex(L_cursor, C_cursor, CURSOR_H)
print(f"\n  cursor: {cursor_hex} (J=58, M=42, H={CURSOR_H})")

# deep_red: for embedded language markers
L_dr, C_dr = find_LC_for_JM(48.0, 38.0, 25.0)
deep_red_hex = oklch_to_hex(L_dr, C_dr, 25.0)
print(f"  deep_red: {deep_red_hex} (J=48, M=38, H=25)")

# ═══════════════════════════════════════════════════════════════════════════════
# DESIGN: Diff Colors
# ═══════════════════════════════════════════════════════════════════════════════

print(f"\n── DIFF COLORS ──\n")
# These sit in the background — low L, moderate M
DIFF_SPEC = [
    ("diff_add",  133.0, 35.0, 20.0),  # green bg, dark, subtle
    ("diff_del",  17.0,  35.0, 20.0),  # red bg, dark, subtle
    ("diff_mod",  63.8,  35.0, 15.0),  # yellow/orange bg, very subtle
    ("diff_text", 206.4, 40.0, 22.0),  # cyan text bg, slightly more visible
]

diff_result = {}
print(f"  {'Role':<12s} {'H':>6s} {'tgtJ':>5s} {'tgtM':>5s} {'L':>8s} {'C':>8s} {'J':>7s} {'M':>7s} {'Hex':<9s}")
print(f"  {'─'*12} {'─'*6} {'─'*5} {'─'*5} {'─'*8} {'─'*8} {'─'*7} {'─'*7} {'─'*9}")
for role, H, tJ, tM in DIFF_SPEC:
    L, C = find_LC_for_JM(tJ, tM, H)
    J, M = get_cam16_JM(L, C, H)
    hex_val = oklch_to_hex(L, C, H)
    diff_result[role] = {'hex': hex_val}
    print(f"  {role:<12s} {H:6.1f} {tJ:5.0f} {tM:5.0f} {L:8.4f} {C:8.4f} {J:7.2f} {M:7.2f} {hex_val}")

# ═══════════════════════════════════════════════════════════════════════════════
# SUMMARY TABLE (for palette.lua)
# ═══════════════════════════════════════════════════════════════════════════════

V3_ACCENTS = {
    'coral':        (0.7476, 0.1227, 17.0),
    'whiskey':      (0.7476, 0.1308, 63.8),
    'chalky':       (0.7476, 0.1288, 82.3),
    'green':        (0.7465, 0.1178, 133.0),
    'fountainBlue': (0.7470, 0.1046, 206.4),
    'malibu':       (0.7485, 0.1075, 245.3),
    'purple':       (0.7490, 0.1173, 318.2),
}

print("\n" + "=" * 80)
print("  COMPLETE PALETTE FOR palette.lua")
print("=" * 80)

print("\n-- Backgrounds")
for slot in ['bg0', 'bg1', 'bg2', 'bg3']:
    d = bg_result[slot]
    print(f'M.{slot:<8s} = "{d["hex"]}"  -- {d["desc"]} (L={d["L"]:.3f}, C={d["C"]:.4f}, H={d["H"]})')

print("\n-- Foregrounds")
for slot in ['fg0', 'fg1', 'fg2', 'fg3']:
    d = fg_result[slot]
    print(f'M.{slot:<8s} = "{d["hex"]}"  -- {d["desc"]} (L={d["L"]:.3f}, C={d["C"]:.4f}, H={d["H"]})')

print("\n-- Accents (CAM16 J=62, M=35)")
accent_map = [('red', 'coral'), ('orange', 'whiskey'), ('yellow', 'chalky'),
              ('green', 'green'), ('cyan', 'fountainBlue'), ('blue', 'malibu'), ('purple', 'purple')]
for slot, name in accent_map:
    L, C, H = V3_ACCENTS[name]
    hex_val = oklch_to_hex(L, C, H)
    print(f'M.{slot:<8s} = "{hex_val}"  -- {name} (L={L:.4f}, C={C:.4f}, H={H})')

print("\n-- Diagnostics")
for role in ['error', 'warning', 'info', 'hint', 'ok']:
    d = diag_result[role]
    print(f'M.{role:<10s} = "{d["hex"]}"')
print(f'M.cursor     = "{cursor_hex}"')
print(f'M.deep_red   = "{deep_red_hex}"')

print("\n-- Diff")
for role in ['diff_add', 'diff_del', 'diff_mod', 'diff_text']:
    print(f'M.{role:<10s} = "{diff_result[role]["hex"]}"')

print("\n-- ANSI Normal")
for name in ['red', 'green', 'yellow', 'blue', 'cyan', 'magenta']:
    print(f'--   {name:<10s} = "{ansi_normal[name]["hex"]}"')

print("\n-- ANSI Bright")
for name in ['red', 'green', 'yellow', 'blue', 'cyan', 'magenta']:
    print(f'--   {name:<10s} = "{ansi_bright[name]["hex"]}"')

# ═══════════════════════════════════════════════════════════════════════════════
# VISUALIZATION
# ═══════════════════════════════════════════════════════════════════════════════

fig = plt.figure(figsize=(22, 16))
fig.patch.set_facecolor("#1e1e1e")
fig.suptitle("Complete Palette Design: Backgrounds, Neutrals, ANSI, Diagnostics",
             fontsize=16, fontweight="bold", color="white", y=0.98)

# Panel 1: Background ramp (original vs designed)
ax1 = fig.add_subplot(3, 2, 1)
ax1.set_facecolor("#0e0e0e")
ax1.set_title("Background Ramp", color="white", fontsize=11, fontweight="bold")
ax1.set_xlim(-0.5, 4)
ax1.set_ylim(-0.3, 2.5)
ax1.set_xticks([])
ax1.set_yticks([])
for spine in ax1.spines.values(): spine.set_color("#444")

for i, slot in enumerate(['bg0', 'bg1', 'bg2', 'bg3']):
    # Original
    orig_idx = BG_DESIGN[i][1]
    orig_hex = BG_ORIG[orig_idx][1]
    ax1.add_patch(plt.Rectangle((i - 0.4, 1.3), 0.8, 0.9, facecolor=orig_hex, edgecolor="#555", linewidth=0.5))
    ax1.text(i, 1.75, "ORIG", ha="center", fontsize=7, color="#888")

    # Designed
    new_hex = bg_result[slot]['hex']
    ax1.add_patch(plt.Rectangle((i - 0.4, 0.2), 0.8, 0.9, facecolor=new_hex, edgecolor="#555", linewidth=0.5))
    ax1.text(i, 0.65, "NEW", ha="center", fontsize=7, color="#888")
    ax1.text(i, -0.1, f"{slot}\n{new_hex}", ha="center", fontsize=7, color="#aaa")

# Panel 2: Neutral ramp
ax2 = fig.add_subplot(3, 2, 2)
ax2.set_facecolor("#282c34")
ax2.set_title("Neutral/FG Ramp", color="white", fontsize=11, fontweight="bold")
ax2.set_xlim(-0.5, 4)
ax2.set_ylim(-0.3, 2.5)
ax2.set_xticks([])
ax2.set_yticks([])
for spine in ax2.spines.values(): spine.set_color("#444")

for i, slot in enumerate(['fg0', 'fg1', 'fg2', 'fg3']):
    orig_idx = FG_DESIGN[i][1]
    orig_hex = FG_ORIG[orig_idx][1]
    ax2.add_patch(plt.Rectangle((i - 0.4, 1.3), 0.8, 0.9, facecolor=orig_hex, edgecolor="#555", linewidth=0.5))
    ax2.text(i, 1.75, "ORIG", ha="center", fontsize=7, color="#555")

    new_hex = fg_result[slot]['hex']
    ax2.add_patch(plt.Rectangle((i - 0.4, 0.2), 0.8, 0.9, facecolor=new_hex, edgecolor="#555", linewidth=0.5))
    ax2.text(i, 0.65, "NEW", ha="center", fontsize=7, color="#555")
    ax2.text(i, -0.1, f"{slot}\n{new_hex}", ha="center", fontsize=7, color="#aaa")

# Panel 3: Accents
ax3 = fig.add_subplot(3, 2, 3)
ax3.set_facecolor("#282c34")
ax3.set_title("Accent Colors (CAM16 J=62, M=35)", color="white", fontsize=11, fontweight="bold")
ax3.set_xlim(-0.5, 7)
ax3.set_ylim(-0.3, 1.5)
ax3.set_xticks([])
ax3.set_yticks([])
for spine in ax3.spines.values(): spine.set_color("#444")

for i, (slot, name) in enumerate(accent_map):
    L, C, H = V3_ACCENTS[name]
    hex_val = oklch_to_hex(L, C, H)
    ax3.add_patch(plt.Rectangle((i - 0.4, 0.2), 0.8, 0.9, facecolor=hex_val, edgecolor="white", linewidth=0.5))
    ax3.text(i, 0.65, hex_val, ha="center", fontsize=7, color="white",
             path_effects=[pe.withStroke(linewidth=1.5, foreground="black")])
    ax3.text(i, -0.1, slot, ha="center", fontsize=8, color="#aaa")

# Panel 4: ANSI Normal + Bright
ax4 = fig.add_subplot(3, 2, 4)
ax4.set_facecolor("#282c34")
ax4.set_title("ANSI Colors (Normal: J=55/M=35, Bright: J=68/M=40)", color="white", fontsize=11, fontweight="bold")
ax4.set_xlim(-0.5, 6)
ax4.set_ylim(-0.3, 2.5)
ax4.set_xticks([])
ax4.set_yticks([])
for spine in ax4.spines.values(): spine.set_color("#444")

ansi_names = ['red', 'green', 'yellow', 'blue', 'cyan', 'magenta']
for i, name in enumerate(ansi_names):
    # Normal
    ax4.add_patch(plt.Rectangle((i - 0.4, 1.3), 0.8, 0.9, facecolor=ansi_normal[name]['hex'],
                                edgecolor="white", linewidth=0.5))
    ax4.text(i, 1.75, "NRM", ha="center", fontsize=7, color="white",
             path_effects=[pe.withStroke(linewidth=1, foreground="black")])

    # Bright
    ax4.add_patch(plt.Rectangle((i - 0.4, 0.2), 0.8, 0.9, facecolor=ansi_bright[name]['hex'],
                                edgecolor="white", linewidth=0.5))
    ax4.text(i, 0.65, "BRT", ha="center", fontsize=7, color="white",
             path_effects=[pe.withStroke(linewidth=1, foreground="black")])
    ax4.text(i, -0.1, name, ha="center", fontsize=8, color="#aaa")

# Panel 5: Diagnostics
ax5 = fig.add_subplot(3, 2, 5)
ax5.set_facecolor("#282c34")
ax5.set_title("Diagnostic Colors", color="white", fontsize=11, fontweight="bold")
ax5.set_xlim(-0.5, 5)
ax5.set_ylim(-0.3, 1.5)
ax5.set_xticks([])
ax5.set_yticks([])
for spine in ax5.spines.values(): spine.set_color("#444")

diag_names = ['error', 'warning', 'info', 'hint', 'ok']
for i, name in enumerate(diag_names):
    d = diag_result[name]
    ax5.add_patch(plt.Rectangle((i - 0.4, 0.2), 0.8, 0.9, facecolor=d['hex'],
                                edgecolor="white", linewidth=0.5))
    txt = f"J={d['J']:.0f}\nM={d['M']:.0f}"
    ax5.text(i, 0.65, txt, ha="center", fontsize=7, color="white",
             path_effects=[pe.withStroke(linewidth=1.5, foreground="black")])
    ax5.text(i, -0.1, name, ha="center", fontsize=8, color="#aaa")

# Panel 6: Diff colors
ax6 = fig.add_subplot(3, 2, 6)
ax6.set_facecolor("#282c34")
ax6.set_title("Diff Colors (background overlays)", color="white", fontsize=11, fontweight="bold")
ax6.set_xlim(-0.5, 4)
ax6.set_ylim(-0.3, 1.5)
ax6.set_xticks([])
ax6.set_yticks([])
for spine in ax6.spines.values(): spine.set_color("#444")

diff_names = ['diff_add', 'diff_del', 'diff_mod', 'diff_text']
for i, name in enumerate(diff_names):
    hex_val = diff_result[name]['hex']
    ax6.add_patch(plt.Rectangle((i - 0.4, 0.2), 0.8, 0.9, facecolor=hex_val,
                                edgecolor="#555", linewidth=0.5))
    ax6.text(i, 0.65, hex_val, ha="center", fontsize=7, color="white",
             path_effects=[pe.withStroke(linewidth=1.5, foreground="black")])
    ax6.text(i, -0.1, name.replace('diff_', ''), ha="center", fontsize=8, color="#aaa")

plt.tight_layout(rect=[0, 0, 1, 0.96])
outdir = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(outdir, exist_ok=True)
outpath = os.path.join(outdir, "complete_palette.png")
plt.savefig(outpath, dpi=180, facecolor=fig.get_facecolor())
plt.close()
print(f"\n✓ Saved: {outpath}")
