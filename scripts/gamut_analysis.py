#!/usr/bin/env python3
"""
Gamut Boundary Analysis & Helmholtz-Kohlrausch Investigation

For each accent hue, find the maximum sRGB chroma at a given lightness.
Compute "relative chroma" = C / C_max to explain why uniform absolute C
looks non-uniform perceptually.

Also plots the sRGB gamut boundary (max chroma) as a function of hue
at various lightness levels — revealing the asymmetric gamut shape.
"""

import os
import numpy as np
import matplotlib.pyplot as plt
import colour

# ─── OKLCH ↔ sRGB helpers ────────────────────────────────────────────────────

def oklch_to_srgb_linear(L, C, H_deg):
    a = C * np.cos(np.radians(H_deg))
    b = C * np.sin(np.radians(H_deg))
    lab = np.array([L, a, b])
    xyz = colour.Oklab_to_XYZ(lab)
    return colour.XYZ_to_RGB(xyz, colour.RGB_COLOURSPACES["sRGB"])


def is_in_srgb(L, C, H_deg, tol=1e-6):
    """Check if OKLCH coords map to valid sRGB [0,1]."""
    rgb = oklch_to_srgb_linear(L, C, H_deg)
    return np.all(rgb >= -tol) and np.all(rgb <= 1 + tol)


def max_chroma_srgb(L, H_deg, lo=0.0, hi=0.5, tol=1e-5):
    """Binary search for max chroma in sRGB gamut at given L, H."""
    while hi - lo > tol:
        mid = (lo + hi) / 2
        if is_in_srgb(L, mid, H_deg):
            lo = mid
        else:
            hi = mid
    return lo


def oklch_to_hex(L, C, H):
    a = C * np.cos(np.radians(H))
    b = C * np.sin(np.radians(H))
    lab = np.array([L, a, b])
    xyz = colour.Oklab_to_XYZ(lab)
    linear = colour.XYZ_to_RGB(xyz, colour.RGB_COLOURSPACES["sRGB"])
    linear = np.clip(linear, 0, 1)
    srgb = colour.models.eotf_inverse_sRGB(linear)
    srgb = np.clip(srgb, 0, 1)
    r, g, b_val = (srgb * 255).astype(int)
    return f"#{r:02x}{g:02x}{b_val:02x}"


# ─── OneDark Pro accent data ─────────────────────────────────────────────────

ACCENTS = {
    "coral":        (0.671, 0.1448,  17.0),
    "whiskey":      (0.727, 0.0948,  63.8),
    "chalky":       (0.825, 0.0969,  82.3),
    "green":        (0.768, 0.1103, 133.0),
    "fountainBlue": (0.723, 0.0916, 206.4),
    "malibu":       (0.730, 0.1214, 245.3),
    "purple":       (0.694, 0.1636, 318.2),
}

DRAFT_L = 0.734
DRAFT_C = 0.1176

# ─── Analysis ─────────────────────────────────────────────────────────────────

print("=" * 110)
print("  GAMUT BOUNDARY ANALYSIS — sRGB max chroma by hue at various lightness levels")
print("=" * 110)

# 1. Max chroma at Draft L for each accent hue
print(f"\n── Max chroma at L={DRAFT_L} for each accent hue ──\n")
print(f"  {'Color':<15s} {'Hue':>6s} {'Max C':>8s} {'Draft C':>8s} {'C/Cmax':>8s} {'% gamut':>8s}  {'At max hex':<10s}")
print(f"  {'─'*15} {'─'*6} {'─'*8} {'─'*8} {'─'*8} {'─'*8}  {'─'*10}")

accent_gamut_data = {}
for name, (oL, oC, H) in ACCENTS.items():
    cmax = max_chroma_srgb(DRAFT_L, H)
    ratio = DRAFT_C / cmax if cmax > 0 else float("inf")
    accent_gamut_data[name] = (H, cmax, ratio)
    hex_max = oklch_to_hex(DRAFT_L, cmax, H)
    print(f"  {name:<15s} {H:6.1f} {cmax:8.4f} {DRAFT_C:8.4f} {ratio:8.3f} {ratio*100:7.1f}%  {hex_max}")

# 2. Max chroma at ORIGINAL L for each accent hue
print(f"\n── Max chroma at ORIGINAL L for each accent hue ──\n")
print(f"  {'Color':<15s} {'Hue':>6s} {'Orig L':>7s} {'Orig C':>8s} {'Max C':>8s} {'C/Cmax':>8s} {'% gamut':>8s}")
print(f"  {'─'*15} {'─'*6} {'─'*7} {'─'*8} {'─'*8} {'─'*8} {'─'*8}")

for name, (oL, oC, H) in ACCENTS.items():
    cmax = max_chroma_srgb(oL, H)
    ratio = oC / cmax if cmax > 0 else float("inf")
    print(f"  {name:<15s} {H:6.1f} {oL:7.3f} {oC:8.4f} {cmax:8.4f} {ratio:8.3f} {ratio*100:7.1f}%")

# ─── Plotting ─────────────────────────────────────────────────────────────────

fig, axes = plt.subplots(2, 2, figsize=(16, 13))
fig.suptitle("sRGB Gamut Boundary Analysis for OKLCH Palette Design", fontsize=16, fontweight="bold", y=0.98)
fig.patch.set_facecolor("#1e1e1e")

for ax in axes.flat:
    ax.set_facecolor("#282c34")
    ax.tick_params(colors="white")
    ax.xaxis.label.set_color("white")
    ax.yaxis.label.set_color("white")
    ax.title.set_color("white")
    for spine in ax.spines.values():
        spine.set_color("#444")

# ── Panel 1: Gamut boundary curve — max chroma vs hue at several L values ──
ax1 = axes[0, 0]
hues = np.linspace(0, 360, 361)
for L_val, style, alpha in [(0.5, "-", 0.5), (0.6, "-", 0.6), (DRAFT_L, "-", 1.0), (0.8, "--", 0.6), (0.9, "--", 0.4)]:
    cmax_curve = [max_chroma_srgb(L_val, h) for h in hues]
    ax1.plot(hues, cmax_curve, style, alpha=alpha, label=f"L={L_val:.3f}", linewidth=2 if L_val == DRAFT_L else 1)

# Mark our accents
accent_colors_hex = {name: oklch_to_hex(*vals) for name, vals in ACCENTS.items()}
for name, (H, cmax, ratio) in accent_gamut_data.items():
    ax1.plot(H, DRAFT_C, "o", color=accent_colors_hex[name], markersize=10, markeredgecolor="white", markeredgewidth=1.5, zorder=5)
    ax1.plot(H, cmax, "^", color=accent_colors_hex[name], markersize=8, markeredgecolor="white", markeredgewidth=1, zorder=5)
    ax1.vlines(H, DRAFT_C, cmax, color=accent_colors_hex[name], linestyle=":", alpha=0.5)

ax1.axhline(y=DRAFT_C, color="yellow", linestyle="--", alpha=0.3, label=f"Draft C={DRAFT_C}")
ax1.set_xlabel("Hue (°)")
ax1.set_ylabel("Chroma")
ax1.set_title("sRGB Gamut Boundary: Max Chroma vs Hue\n(● = draft C, ▲ = max C at L=0.734)")
ax1.legend(fontsize=8, facecolor="#333", labelcolor="white")
ax1.set_xlim(0, 360)
ax1.set_ylim(0, 0.35)

# ── Panel 2: Relative chroma (% of gamut) comparison ──
ax2 = axes[0, 1]
names = list(ACCENTS.keys())
original_pcts = []
draft_pcts = []
bar_colors = []

for name in names:
    oL, oC, H = ACCENTS[name]
    cmax_orig = max_chroma_srgb(oL, H)
    cmax_draft = max_chroma_srgb(DRAFT_L, H)
    original_pcts.append(oC / cmax_orig * 100 if cmax_orig > 0 else 0)
    draft_pcts.append(DRAFT_C / cmax_draft * 100 if cmax_draft > 0 else 0)
    bar_colors.append(accent_colors_hex[name])

x = np.arange(len(names))
w = 0.35
bars1 = ax2.bar(x - w/2, original_pcts, w, color=bar_colors, alpha=0.6, edgecolor="white", linewidth=0.5, label="Original")
bars2 = ax2.bar(x + w/2, draft_pcts, w, color=bar_colors, alpha=1.0, edgecolor="white", linewidth=0.5, label="Draft v1 (uniform C)")
ax2.set_xticks(x)
ax2.set_xticklabels(names, rotation=30, ha="right", fontsize=9, color="white")
ax2.set_ylabel("% of sRGB max chroma")
ax2.set_title("Relative Chroma: % of Gamut Used\n(uniform abs C → wildly different % gamut; target=72%)")
ax2.legend(fontsize=9, facecolor="#333", labelcolor="white")

# Add percentage labels
for bar, pct in zip(bars2, draft_pcts):
    ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1.5, f"{pct:.0f}%", ha="center", va="bottom", fontsize=8, color="white", fontweight="bold")

# ── Panel 3: Color swatches showing the problem ──
ax3 = axes[1, 0]
ax3.set_xlim(0, len(names))
ax3.set_ylim(0, 4)
ax3.set_title("Visual Comparison: Same Absolute C vs Same Relative C (72%)")
ax3.set_xticks([])
ax3.set_yticks([])

for i, name in enumerate(names):
    oL, oC, H = ACCENTS[name]

    # Original
    hex_orig = oklch_to_hex(oL, oC, H)
    ax3.add_patch(plt.Rectangle((i + 0.05, 3.0), 0.9, 0.85, facecolor=hex_orig, edgecolor="white", linewidth=0.5))
    ax3.text(i + 0.5, 3.42, "ORIG", ha="center", fontsize=7, color="white", fontweight="bold")

    # Draft v1: uniform absolute C
    hex_draft = oklch_to_hex(DRAFT_L, DRAFT_C, H)
    ax3.add_patch(plt.Rectangle((i + 0.05, 1.9), 0.9, 0.85, facecolor=hex_draft, edgecolor="white", linewidth=0.5))
    ax3.text(i + 0.5, 2.32, "ABS C", ha="center", fontsize=7, color="white", fontweight="bold")

    # Draft v2 proposal: uniform RELATIVE C (64.4% of gamut max — original mean)
    cmax = max_chroma_srgb(DRAFT_L, H)
    c_rel = 0.72 * cmax  # 72% of max
    hex_rel = oklch_to_hex(DRAFT_L, c_rel, H)
    ax3.add_patch(plt.Rectangle((i + 0.05, 0.8), 0.9, 0.85, facecolor=hex_rel, edgecolor="white", linewidth=0.5))
    ax3.text(i + 0.5, 1.22, "REL C", ha="center", fontsize=7, color="white", fontweight="bold")

    # Label
    ax3.text(i + 0.5, 0.4, name, ha="center", fontsize=8, color="white", rotation=30)

ax3.text(-0.3, 3.4, "Original\n(varied L,C)", fontsize=8, color="#aaa", va="center", ha="right")
ax3.text(-0.3, 2.3, "Draft v1\n(abs C=0.118)", fontsize=8, color="#aaa", va="center", ha="right")
ax3.text(-0.3, 1.2, "Proposal\n(rel C=72%)", fontsize=8, color="#aaa", va="center", ha="right")

# ── Panel 4: H-K effect explanation — perceived brightness by hue ──
ax4 = axes[1, 1]
# Show constant-L, constant-C ring and discuss H-K
hue_ring = np.linspace(0, 360, 360)
C_ring = 0.12
L_ring = DRAFT_L
ring_hex = [oklch_to_hex(L_ring, C_ring, h) for h in hue_ring]

# Draw a hue ring as scatter
for i, h in enumerate(hue_ring):
    x_pos = np.cos(np.radians(h))
    y_pos = np.sin(np.radians(h))
    ax4.scatter(x_pos, y_pos, c=ring_hex[i], s=60, edgecolors="none")

# Mark accent positions
for name, (oL, oC, H) in ACCENTS.items():
    x_pos = 1.25 * np.cos(np.radians(H))
    y_pos = 1.25 * np.sin(np.radians(H))
    ax4.annotate(name, (x_pos, y_pos), fontsize=8, color="white", ha="center", va="center",
                 bbox=dict(boxstyle="round,pad=0.2", facecolor="#333", edgecolor=accent_colors_hex[name], alpha=0.9))

ax4.set_xlim(-1.8, 1.8)
ax4.set_ylim(-1.8, 1.8)
ax4.set_aspect("equal")
ax4.set_title("Hue Ring at L=0.734, C=0.12\n(All same L & C — notice perceived brightness varies)")
ax4.set_xticks([])
ax4.set_yticks([])

# Add explanatory text
ax4.text(0, -1.55, "H-K effect: reds & blues appear brighter\nthan greens & yellows at same OKLCH L",
         ha="center", fontsize=9, color="#888", style="italic")

plt.tight_layout(rect=[0, 0, 1, 0.96])
outdir = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(outdir, exist_ok=True)
outpath = os.path.join(outdir, "gamut_analysis.png")
plt.savefig(outpath, dpi=180, facecolor=fig.get_facecolor())
plt.close()
print(f"\n✓ Saved: {outpath}")

# ─── Summary table ────────────────────────────────────────────────────────────
print("\n── SUMMARY: Original vs Draft v1 vs Proposed (Relative C) ──\n")
TARGET_REL = 0.72  # 72% of gamut max
print(f"  {'Color':<15s} {'Hue':>5s} │ {'Orig C':>7s} {'Orig %':>7s} │ {'Dft1 C':>7s} {'Dft1 %':>7s} │ {'Rel@72%':>8s} {'Max C':>7s} │ {'Orig hex':<9s} {'Dft1 hex':<9s} {'Rel hex':<9s}")
print(f"  {'─'*15} {'─'*5} │ {'─'*7} {'─'*7} │ {'─'*7} {'─'*7} │ {'─'*8} {'─'*7} │ {'─'*9} {'─'*9} {'─'*9}")

for name, (oL, oC, H) in ACCENTS.items():
    cmax_orig = max_chroma_srgb(oL, H)
    cmax_draft = max_chroma_srgb(DRAFT_L, H)
    c_rel = TARGET_REL * cmax_draft
    orig_pct = oC / cmax_orig * 100 if cmax_orig > 0 else 0
    dft1_pct = DRAFT_C / cmax_draft * 100 if cmax_draft > 0 else 0
    print(f"  {name:<15s} {H:5.1f} │ {oC:7.4f} {orig_pct:6.1f}% │ {DRAFT_C:7.4f} {dft1_pct:6.1f}% │ {c_rel:8.4f} {cmax_draft:7.4f} │ {oklch_to_hex(oL, oC, H):<9s} {oklch_to_hex(DRAFT_L, DRAFT_C, H):<9s} {oklch_to_hex(DRAFT_L, c_rel, H):<9s}")

# Also compute what % the ORIGINAL accents were using
print("\n── KEY INSIGHT ──")
orig_rels = []
for name, (oL, oC, H) in ACCENTS.items():
    cmax = max_chroma_srgb(oL, H)
    orig_rels.append(oC / cmax * 100 if cmax > 0 else 0)
print(f"  Original accents used {min(orig_rels):.1f}% – {max(orig_rels):.1f}% of their gamut (mean {np.mean(orig_rels):.1f}%)")
print(f"  Draft v1 uniform C=0.1176 uses {min(draft_pcts):.1f}% – {max(draft_pcts):.1f}% of gamut (mean {np.mean(draft_pcts):.1f}%)")
print(f"  → The 'uniform' C is actually {max(draft_pcts)/min(draft_pcts):.1f}x more gamut-saturated for some hues!")
