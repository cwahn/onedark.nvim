#!/usr/bin/env python3
"""
OneDark Design Draft v1

Design rules:
  1. Syntax accents: keep original hues, unify L→0.734, C→0.1176 (current means)
  2. Background ramp: keep original L values, set C=0 (true grayscale)
  3. Neutral ramp: keep original L values, set C=0 (true grayscale)
  4. ANSI normal: keep hues, match syntax accent L/C pattern
  5. ANSI bright: keep hues, L = accent_L + 0.07, C = accent_C + 0.02
  6. Diagnostic: keep original values (they need to stand out)

Output: comparison PNG (original vs draft) in same 9-panel layout
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import colour

# ═══════════════════════════════════════════════════════════════════════════════
# CONSTANTS
# ═══════════════════════════════════════════════════════════════════════════════

ACCENT_L = 0.734
ACCENT_C = 0.1176

# ═══════════════════════════════════════════════════════════════════════════════
# ORIGINAL DATA (from full analysis — Classic/Default only)
# ═══════════════════════════════════════════════════════════════════════════════

ORIGINAL = {
    # Syntax accents: (L, C, H)
    "coral":        (0.671, 0.1448,  17.0),
    "whiskey":      (0.727, 0.0948,  63.8),
    "chalky":       (0.825, 0.0969,  82.3),
    "green":        (0.768, 0.1103, 133.0),
    "fountainBlue": (0.723, 0.0916, 206.4),
    "malibu":       (0.730, 0.1214, 245.3),
    "purple":       (0.694, 0.1636, 318.2),
}

BG_RAMP = [
    ("bg0 (deepest)",      0.218, 0.0103, 268.2),
    ("bg0.5 (input)",      0.239, 0.0082, 264.4),
    ("bg1 (secondary)",    0.263, 0.0127, 258.4),
    ("bg1.5 (shadow)",     0.265, 0.0134, 272.9),
    ("bg2 (editor)",       0.293, 0.0157, 264.3),
    ("bg2.5 (selection)",  0.312, 0.0177, 262.3),
    ("bg3 (cursorLine)",   0.313, 0.0210, 265.9),
    ("bg3.5 (hover)",      0.339, 0.0195, 260.7),
    ("bg4 (border)",       0.387, 0.0252, 266.9),
    ("bg5 (button)",       0.397, 0.0239, 262.9),
    ("bg6 (toggled)",      0.456, 0.0175, 264.4),
    ("bg7 (bracketMatch)", 0.466, 0.0300, 263.2),
]

NEUTRAL_RAMP = [
    ("indentGuide",    0.370, 0.0153, 259.9),
    ("lineNr",         0.434, 0.0300, 265.3),
    ("comment dim",    0.498, 0.0226, 262.9),
    ("git ignored",    0.526, 0.0228, 260.2),
    ("comment",        0.612, 0.0163, 264.5),
    ("statusbar fg",   0.720, 0.0237, 263.2),
    ("fg (normal)",    0.762, 0.0203, 263.0),
    ("fg bright",      0.888, 0.0089, 264.6),
    ("fg brightest",   0.955, 0.0001, 271.2),
]

ANSI_NORMAL = {
    "black":   (0.387, 0.0231, 268.7),
    "red":     (0.636, 0.1732,  18.4),
    "green":   (0.755, 0.1361, 133.5),
    "yellow":  (0.704, 0.1115,  62.1),
    "blue":    (0.700, 0.1402, 246.6),
    "cyan":    (0.709, 0.1020, 207.6),
    "magenta": (0.657, 0.1972, 317.7),
    "white":   (0.888, 0.0089, 264.6),
}

ANSI_BRIGHT = {
    "black":   (0.453, 0.0277, 266.6),
    "red":     (0.700, 0.1920,  18.7),
    "green":   (0.843, 0.1508, 132.6),
    "yellow":  (0.779, 0.1254,  62.2),
    "blue":    (0.778, 0.1344, 234.0),
    "cyan":    (0.795, 0.1151, 205.8),
    "magenta": (0.731, 0.2170, 317.6),
    "white":   (0.925, 0.0001, 271.2),
}

DIAGNOSTIC = {
    "error":    (0.648, 0.2098,  25.2),
    "warning":  (0.727, 0.0948,  63.8),
    "info":     (0.730, 0.1214, 245.3),
    "hint":     (0.723, 0.0916, 206.4),
    "ok":       (0.768, 0.1103, 133.0),
}

DIFF = {
    "added":    (0.602, 0.1293, 161.7),
    "deleted":  (0.477, 0.1346,  19.3),
    "modified": (0.634, 0.0608,  97.8),
}


# ═══════════════════════════════════════════════════════════════════════════════
# CONVERSION: OKLCH → sRGB hex
# ═══════════════════════════════════════════════════════════════════════════════

def oklch_to_hex(L: float, C: float, H: float) -> str:
    """OKLCH → Oklab → XYZ → linear sRGB → sRGB → hex."""
    a = C * np.cos(np.radians(H))
    b = C * np.sin(np.radians(H))
    lab = np.array([L, a, b])
    xyz = colour.Oklab_to_XYZ(lab)
    linear = colour.XYZ_to_RGB(xyz, colour.RGB_COLOURSPACES["sRGB"])
    # Clamp to [0, 1]
    linear = np.clip(linear, 0, 1)
    srgb = colour.models.eotf_inverse_sRGB(linear)
    srgb = np.clip(srgb, 0, 1)
    r, g, b_val = (srgb * 255).astype(int)
    return f"#{r:02x}{g:02x}{b_val:02x}"


def hex_to_oklch(h: str) -> tuple[float, float, float]:
    h = h.lstrip("#")
    if len(h) == 8:
        h = h[:6]
    rgb = np.array([int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)])
    linear = colour.models.eotf_sRGB(rgb)
    xyz = colour.RGB_to_XYZ(linear, colour.RGB_COLOURSPACES["sRGB"])
    lab = colour.XYZ_to_Oklab(xyz)
    L, a, b = lab
    C = np.sqrt(a**2 + b**2)
    H = np.degrees(np.arctan2(b, a)) % 360
    return float(L), float(C), float(H)


# ═══════════════════════════════════════════════════════════════════════════════
# DESIGN DRAFT: Apply rules
# ═══════════════════════════════════════════════════════════════════════════════

draft = {}

# 1. Syntax accents: unified L & C, keep hue
print("=" * 100)
print("  DESIGN DRAFT v1 — OneDark OKLCH Palette")
print("=" * 100)

print(f"\n── SYNTAX ACCENTS (L={ACCENT_L}, C={ACCENT_C}) ──")
print(f"  {'Name':<15s} {'Orig Hex':<10s} {'Orig L':>7s} {'Orig C':>8s} {'H':>6s}  →  {'Draft Hex':<10s} {'Draft L':>7s} {'Draft C':>8s}")
print(f"  {'─'*15} {'─'*9} {'─'*7} {'─'*8} {'─'*6}     {'─'*9} {'─'*7} {'─'*8}")

for name, (oL, oC, H) in ORIGINAL.items():
    orig_hex = oklch_to_hex(oL, oC, H)
    draft_hex = oklch_to_hex(ACCENT_L, ACCENT_C, H)
    draft[f"accent_{name}"] = (ACCENT_L, ACCENT_C, H, draft_hex)
    print(f"  {name:<15s} {orig_hex:<10s} {oL:7.3f} {oC:8.4f} {H:6.1f}°  →  {draft_hex:<10s} {ACCENT_L:7.3f} {ACCENT_C:8.4f}")


# 2. Background ramp: grayscale (C=0)
print(f"\n── BACKGROUND RAMP (C=0, grayscale) ──")
print(f"  {'Name':<25s} {'Orig L':>7s} {'Orig C':>8s} {'Orig H':>7s}  →  {'Draft Hex':<10s} {'Draft C':>8s}")

for name, oL, oC, oH in BG_RAMP:
    draft_hex = oklch_to_hex(oL, 0, 0)
    draft[f"bg_{name}"] = (oL, 0, 0, draft_hex)
    print(f"  {name:<25s} {oL:7.3f} {oC:8.4f} {oH:7.1f}°  →  {draft_hex:<10s} {0:8.4f}")


# 3. Neutral ramp: grayscale (C=0)
print(f"\n── NEUTRAL RAMP (C=0, grayscale) ──")
print(f"  {'Name':<20s} {'Orig L':>7s} {'Orig C':>8s} {'Orig H':>7s}  →  {'Draft Hex':<10s} {'Draft C':>8s}")

for name, oL, oC, oH in NEUTRAL_RAMP:
    draft_hex = oklch_to_hex(oL, 0, 0)
    draft[f"neutral_{name}"] = (oL, 0, 0, draft_hex)
    print(f"  {name:<20s} {oL:7.3f} {oC:8.4f} {oH:7.1f}°  →  {draft_hex:<10s} {0:8.4f}")


# 4. ANSI normal: use accent L/C but keep ANSI hues (black/white stay grayscale)
print(f"\n── ANSI NORMAL (accent L/C for chromatic, grayscale for black/white) ──")
for name, (oL, oC, oH) in ANSI_NORMAL.items():
    if name in ("black", "white"):
        draft_hex = oklch_to_hex(oL, 0, 0)
        draft[f"ansi_{name}"] = (oL, 0, 0, draft_hex)
    else:
        draft_hex = oklch_to_hex(ACCENT_L, ACCENT_C, oH)
        draft[f"ansi_{name}"] = (ACCENT_L, ACCENT_C, oH, draft_hex)
    print(f"  {name:<10s} → {draft_hex}")

# 5. ANSI bright: L+0.07, C+0.02
BRIGHT_L = ACCENT_L + 0.07
BRIGHT_C = ACCENT_C + 0.02
print(f"\n── ANSI BRIGHT (L={BRIGHT_L}, C={BRIGHT_C} for chromatic) ──")
for name, (oL, oC, oH) in ANSI_BRIGHT.items():
    if name in ("black", "white"):
        draft_hex = oklch_to_hex(oL, 0, 0)
        draft[f"ansi_bright_{name}"] = (oL, 0, 0, draft_hex)
    else:
        draft_hex = oklch_to_hex(BRIGHT_L, BRIGHT_C, oH)
        draft[f"ansi_bright_{name}"] = (BRIGHT_L, BRIGHT_C, oH, draft_hex)
    print(f"  {name:<10s} → {draft_hex}")

# 6. Diagnostic: keep original (need to stand out)
print(f"\n── DIAGNOSTIC (keep original) ──")
for name, (oL, oC, oH) in DIAGNOSTIC.items():
    draft_hex = oklch_to_hex(oL, oC, oH)
    draft[f"diag_{name}"] = (oL, oC, oH, draft_hex)
    print(f"  {name:<10s} → {draft_hex}")

# 7. Diff: keep original
print(f"\n── DIFF (keep original) ──")
for name, (oL, oC, oH) in DIFF.items():
    draft_hex = oklch_to_hex(oL, oC, oH)
    draft[f"diff_{name}"] = (oL, oC, oH, draft_hex)
    print(f"  {name:<10s} → {draft_hex}")


# ═══════════════════════════════════════════════════════════════════════════════
# BUILD COMPARISON DATAFRAMES
# ═══════════════════════════════════════════════════════════════════════════════

def build_df(source: str) -> pd.DataFrame:
    """Build DataFrame from draft dict, tagged with source='original' or 'draft'."""
    rows = []
    for key, val in draft.items():
        L, C, H, hexval = val
        cat = key.split("_")[0]
        rows.append({
            "name": key, "hex": hexval, "category": cat,
            "source": source, "L": L, "C": C, "H": H,
        })
    return pd.DataFrame(rows)

# Original values for comparison
orig_rows = []
for name, (L, C, H) in ORIGINAL.items():
    orig_rows.append({"name": f"accent_{name}", "hex": oklch_to_hex(L, C, H),
                       "category": "accent", "source": "original", "L": L, "C": C, "H": H})
for name, L, C, H in BG_RAMP:
    orig_rows.append({"name": f"bg_{name}", "hex": oklch_to_hex(L, C, H),
                       "category": "bg", "source": "original", "L": L, "C": C, "H": H})
for name, L, C, H in NEUTRAL_RAMP:
    orig_rows.append({"name": f"neutral_{name}", "hex": oklch_to_hex(L, C, H),
                       "category": "neutral", "source": "original", "L": L, "C": C, "H": H})
for name, (L, C, H) in ANSI_NORMAL.items():
    orig_rows.append({"name": f"ansi_{name}", "hex": oklch_to_hex(L, C, H),
                       "category": "ansi", "source": "original", "L": L, "C": C, "H": H})
for name, (L, C, H) in ANSI_BRIGHT.items():
    orig_rows.append({"name": f"ansi_bright_{name}", "hex": oklch_to_hex(L, C, H),
                       "category": "ansi", "source": "original", "L": L, "C": C, "H": H})
for name, (L, C, H) in DIAGNOSTIC.items():
    orig_rows.append({"name": f"diag_{name}", "hex": oklch_to_hex(L, C, H),
                       "category": "diag", "source": "original", "L": L, "C": C, "H": H})
for name, (L, C, H) in DIFF.items():
    orig_rows.append({"name": f"diff_{name}", "hex": oklch_to_hex(L, C, H),
                       "category": "diff", "source": "original", "L": L, "C": C, "H": H})

df_orig = pd.DataFrame(orig_rows)
df_draft = build_df("draft")
df_all = pd.concat([df_orig, df_draft], ignore_index=True)


# ═══════════════════════════════════════════════════════════════════════════════
# VISUALIZATION — 9-panel comparison
# ═══════════════════════════════════════════════════════════════════════════════

outdir = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(outdir, exist_ok=True)

fig = plt.figure(figsize=(24, 20), facecolor="#1e1e2e")
fig.suptitle("OneDark OKLCH — Original vs Draft v1", fontsize=20, color="white", y=0.99)

# ── 1. Hue wheel: original ───────────────────────────────────────────────────
ax1 = fig.add_subplot(331, polar=True, facecolor="#1e1e2e")
ax1.set_title("Original — Hue Wheel", color="white", fontsize=11, pad=15)
for cat in ["accent", "neutral", "bg", "ansi", "diag", "diff"]:
    sub = df_orig[df_orig["category"] == cat]
    ax1.scatter(np.radians(sub["H"]), sub["C"], s=50, alpha=0.8, label=cat,
                edgecolors="white", linewidth=0.3)
ax1.set_ylim(0, 0.25)
ax1.set_facecolor("#1e1e2e")
ax1.tick_params(colors="white", labelsize=7)
ax1.grid(color="#333", alpha=0.4)
ax1.legend(fontsize=6, facecolor="#2e2e3e", edgecolor="#444", labelcolor="white",
           bbox_to_anchor=(1.25, 1.1))

# ── 2. Hue wheel: draft ──────────────────────────────────────────────────────
ax2 = fig.add_subplot(332, polar=True, facecolor="#1e1e2e")
ax2.set_title("Draft v1 — Hue Wheel", color="white", fontsize=11, pad=15)
for cat in ["accent", "neutral", "bg", "ansi", "diag", "diff"]:
    sub = df_draft[df_draft["category"] == cat]
    ax2.scatter(np.radians(sub["H"]), sub["C"], s=50, alpha=0.8, label=cat,
                edgecolors="white", linewidth=0.3)
ax2.set_ylim(0, 0.25)
ax2.set_facecolor("#1e1e2e")
ax2.tick_params(colors="white", labelsize=7)
ax2.grid(color="#333", alpha=0.4)
ax2.legend(fontsize=6, facecolor="#2e2e3e", edgecolor="#444", labelcolor="white",
           bbox_to_anchor=(1.25, 1.1))

# ── 3. L vs C: original vs draft overlay ─────────────────────────────────────
ax3 = fig.add_subplot(333, facecolor="#1e1e2e")
ax3.set_title("L vs C — Original (○) vs Draft (×)", color="white", fontsize=11)
for cat in ["accent", "neutral", "bg", "ansi"]:
    o = df_orig[df_orig["category"] == cat]
    d = df_draft[df_draft["category"] == cat]
    ax3.scatter(o["C"], o["L"], marker="o", s=40, alpha=0.6, label=f"{cat} orig", edgecolors="white", linewidth=0.3)
    ax3.scatter(d["C"], d["L"], marker="x", s=40, alpha=0.9, label=f"{cat} draft", linewidth=1.5)
ax3.set_xlabel("Chroma", color="white", fontsize=9)
ax3.set_ylabel("Lightness", color="white", fontsize=9)
ax3.tick_params(colors="white", labelsize=7)
ax3.grid(color="#333", alpha=0.4)
ax3.legend(fontsize=5, facecolor="#2e2e3e", edgecolor="#444", labelcolor="white", ncol=2)

# ── 4. Background ramp comparison ────────────────────────────────────────────
ax4 = fig.add_subplot(334, facecolor="#1e1e2e")
ax4.set_title("Background Ramp — Original vs Draft", color="white", fontsize=11)
bg_names = [n for n, *_ in BG_RAMP]
bg_orig_hex = [oklch_to_hex(L, C, H) for _, L, C, H in BG_RAMP]
bg_draft_hex = [oklch_to_hex(L, 0, 0) for _, L, C, H in BG_RAMP]
y = range(len(bg_names))
for i, name in enumerate(bg_names):
    # Original (left half)
    rect_o = FancyBboxPatch((0, i - 0.35), 3.5, 0.7, boxstyle="round,pad=0.05",
                             facecolor=bg_orig_hex[i], edgecolor="#555", linewidth=0.3)
    ax4.add_patch(rect_o)
    # Draft (right half)
    rect_d = FancyBboxPatch((4, i - 0.35), 3.5, 0.7, boxstyle="round,pad=0.05",
                             facecolor=bg_draft_hex[i], edgecolor="#555", linewidth=0.3)
    ax4.add_patch(rect_d)
    ax4.text(8, i, f"{name[:18]}", fontsize=6, color="white", va="center")
ax4.set_xlim(-0.5, 14)
ax4.set_ylim(-1, len(bg_names))
ax4.text(1.5, len(bg_names) - 0.3, "Original", color="white", fontsize=8, ha="center")
ax4.text(5.5, len(bg_names) - 0.3, "Draft", color="white", fontsize=8, ha="center")
ax4.axis("off")

# ── 5. Neutral ramp comparison ───────────────────────────────────────────────
ax5 = fig.add_subplot(335, facecolor="#1e1e2e")
ax5.set_title("Neutral Ramp — Original vs Draft", color="white", fontsize=11)
neutral_names = [n for n, *_ in NEUTRAL_RAMP]
neutral_orig_hex = [oklch_to_hex(L, C, H) for _, L, C, H in NEUTRAL_RAMP]
neutral_draft_hex = [oklch_to_hex(L, 0, 0) for _, L, C, H in NEUTRAL_RAMP]
for i, name in enumerate(neutral_names):
    rect_o = FancyBboxPatch((0, i - 0.35), 3.5, 0.7, boxstyle="round,pad=0.05",
                             facecolor=neutral_orig_hex[i], edgecolor="#555", linewidth=0.3)
    ax5.add_patch(rect_o)
    rect_d = FancyBboxPatch((4, i - 0.35), 3.5, 0.7, boxstyle="round,pad=0.05",
                             facecolor=neutral_draft_hex[i], edgecolor="#555", linewidth=0.3)
    ax5.add_patch(rect_d)
    ax5.text(8, i, f"{name[:18]}", fontsize=6, color="white", va="center")
ax5.set_xlim(-0.5, 14)
ax5.set_ylim(-1, len(neutral_names))
ax5.text(1.5, len(neutral_names) - 0.3, "Original", color="white", fontsize=8, ha="center")
ax5.text(5.5, len(neutral_names) - 0.3, "Draft", color="white", fontsize=8, ha="center")
ax5.axis("off")

# ── 6. Accent swatches comparison ────────────────────────────────────────────
ax6 = fig.add_subplot(336, facecolor="#1e1e2e")
ax6.set_title("Syntax Accents — Original vs Draft", color="white", fontsize=11)
accent_names = list(ORIGINAL.keys())
accent_names_sorted = sorted(accent_names, key=lambda n: ORIGINAL[n][2])  # sort by hue
for i, name in enumerate(accent_names_sorted):
    oL, oC, H = ORIGINAL[name]
    orig_hex = oklch_to_hex(oL, oC, H)
    draft_hex = oklch_to_hex(ACCENT_L, ACCENT_C, H)
    rect_o = FancyBboxPatch((0, i - 0.35), 3.0, 0.7, boxstyle="round,pad=0.05",
                             facecolor=orig_hex, edgecolor="white", linewidth=0.3)
    ax6.add_patch(rect_o)
    rect_d = FancyBboxPatch((3.5, i - 0.35), 3.0, 0.7, boxstyle="round,pad=0.05",
                             facecolor=draft_hex, edgecolor="white", linewidth=0.3)
    ax6.add_patch(rect_d)
    ax6.text(7, i, f"{name}", fontsize=7, color="white", va="center")
    ax6.text(10, i, f"H={H:.0f}°", fontsize=7, color="#aaa", va="center", family="monospace")
ax6.set_xlim(-0.5, 12)
ax6.set_ylim(-1, len(accent_names_sorted))
ax6.text(1.5, len(accent_names_sorted) - 0.3, "Original", color="white", fontsize=8, ha="center")
ax6.text(5, len(accent_names_sorted) - 0.3, "Draft", color="white", fontsize=8, ha="center")
ax6.axis("off")

# ── 7. Accent L & C comparison bars ──────────────────────────────────────────
ax7 = fig.add_subplot(337, facecolor="#1e1e2e")
ax7.set_title("Accent L: Original vs Draft", color="white", fontsize=11)
x7 = range(len(accent_names_sorted))
orig_L = [ORIGINAL[n][0] for n in accent_names_sorted]
draft_L = [ACCENT_L] * len(accent_names_sorted)
orig_colors = [oklch_to_hex(*ORIGINAL[n]) for n in accent_names_sorted]
draft_colors = [oklch_to_hex(ACCENT_L, ACCENT_C, ORIGINAL[n][2]) for n in accent_names_sorted]
ax7.bar([i - 0.18 for i in x7], orig_L, width=0.35, color=orig_colors, alpha=0.7,
        label="Original L", edgecolor="white", linewidth=0.3)
ax7.bar([i + 0.18 for i in x7], draft_L, width=0.35, color=draft_colors, alpha=0.9,
        label="Draft L", edgecolor="white", linewidth=0.3)
ax7.axhline(ACCENT_L, color="#e5c07b", ls="--", alpha=0.6, label=f"Target L={ACCENT_L}")
ax7.set_xticks(list(x7))
ax7.set_xticklabels([n[:10] for n in accent_names_sorted],
                     rotation=35, ha="right", fontsize=7, color="white")
ax7.tick_params(colors="white", labelsize=7)
ax7.legend(fontsize=6, facecolor="#2e2e3e", edgecolor="#444", labelcolor="white")

# ── 8. ANSI comparison ───────────────────────────────────────────────────────
ax8 = fig.add_subplot(338, facecolor="#1e1e2e")
ax8.set_title("ANSI Normal — Original vs Draft", color="white", fontsize=11)
ansi_hues = ["red", "yellow", "green", "cyan", "blue", "magenta"]
for i, name in enumerate(ansi_hues):
    oL, oC, oH = ANSI_NORMAL[name]
    orig_hex = oklch_to_hex(oL, oC, oH)
    draft_hex = oklch_to_hex(ACCENT_L, ACCENT_C, oH)
    rect_o = FancyBboxPatch((0, i - 0.35), 3.0, 0.7, boxstyle="round,pad=0.05",
                             facecolor=orig_hex, edgecolor="white", linewidth=0.3)
    ax8.add_patch(rect_o)
    rect_d = FancyBboxPatch((3.5, i - 0.35), 3.0, 0.7, boxstyle="round,pad=0.05",
                             facecolor=draft_hex, edgecolor="white", linewidth=0.3)
    ax8.add_patch(rect_d)
    ax8.text(7, i, f"ansi {name}", fontsize=7, color="white", va="center")
ax8.set_xlim(-0.5, 10)
ax8.set_ylim(-1, len(ansi_hues))
ax8.text(1.5, len(ansi_hues) - 0.3, "Original", color="white", fontsize=8, ha="center")
ax8.text(5, len(ansi_hues) - 0.3, "Draft", color="white", fontsize=8, ha="center")
ax8.axis("off")

# ── 9. Full palette summary swatch ──────────────────────────────────────────
ax9 = fig.add_subplot(339, facecolor="#1e1e2e")
ax9.set_title("Draft v1 — Full Palette Summary", color="white", fontsize=11)
ax9.axis("off")

# Show: bg ramp, neutral ramp, accents, diagnostic, diff — as compact swatches
all_sections = [
    ("Background", [(n, oklch_to_hex(L, 0, 0)) for n, L, C, H in BG_RAMP[:6]]),
    ("Neutral", [(n, oklch_to_hex(L, 0, 0)) for n, L, C, H in NEUTRAL_RAMP[:6]]),
    ("Accents", [(n, oklch_to_hex(ACCENT_L, ACCENT_C, ORIGINAL[n][2])) for n in accent_names_sorted]),
    ("Diag", [(n, oklch_to_hex(*v)) for n, v in DIAGNOSTIC.items()]),
    ("Diff", [(n, oklch_to_hex(*v)) for n, v in DIFF.items()]),
]

y_offset = 0
for section_name, swatches in all_sections:
    ax9.text(0, 10 - y_offset, section_name, color="#888", fontsize=7, va="top", fontweight="bold")
    for j, (name, hexval) in enumerate(swatches):
        x = j * 1.4 + 2
        rect = FancyBboxPatch((x, 10 - y_offset - 0.8), 1.2, 0.7,
                               boxstyle="round,pad=0.05", facecolor=hexval,
                               edgecolor="#555", linewidth=0.3)
        ax9.add_patch(rect)
    y_offset += 1.4

ax9.set_xlim(-0.5, 14)
ax9.set_ylim(0, 11)

plt.tight_layout(rect=[0, 0, 1, 0.97])
outpath = os.path.join(outdir, "oklch_draft_v1.png")
fig.savefig(outpath, dpi=150, facecolor=fig.get_facecolor())
print(f"\n  Saved figure → {outpath}")

# Save draft palette as CSV
draft_rows = []
for key, (L, C, H, hexval) in draft.items():
    draft_rows.append({"name": key, "hex": hexval, "L": L, "C": C, "H": H})
pd.DataFrame(draft_rows).to_csv(
    os.path.join(outdir, "oklch_draft_v1.csv"), index=False, float_format="%.4f")
print(f"  Saved CSV   → {os.path.join(outdir, 'oklch_draft_v1.csv')}")

plt.close()
print("\nDone.")
