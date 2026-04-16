#!/usr/bin/env python3
"""
Comprehensive comparison of all palette versions:
  Original  — OneDark Pro Classic as-is
  v1        — Uniform OKLCH L=0.734, C=0.1176 (mean absolute chroma)
  v2        — Uniform OKLCH L=0.734, relative chroma = 72% of sRGB gamut max
  v3 (final)— CAM16 J=60, M=37.5 (2D-exact: per-hue L & C tuned in appearance space)
"""

import os
import numpy as np
import colour
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.gridspec import GridSpec

# ═══════════════════════════════════════════════════════════════════════════════
# COLOR UTILITIES
# ═══════════════════════════════════════════════════════════════════════════════

def oklch_to_xyz(L, C, H_deg):
    H_rad = np.radians(H_deg)
    a, b = C * np.cos(H_rad), C * np.sin(H_rad)
    return colour.Oklab_to_XYZ(np.array([L, a, b]))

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
        if in_srgb(L, mid, H_deg):
            lo = mid
        else:
            hi = mid
        if hi - lo < tol:
            break
    return lo

XYZ_W = colour.xy_to_XYZ(colour.CCS_ILLUMINANTS['CIE 1931 2 Degree Standard Observer']['D65']) * 100

def compute_cam16(XYZ_arr):
    return colour.appearance.XYZ_to_CAM16(XYZ_arr * 100, XYZ_W, 16, 20)

def get_cam16_JM(L, C, H_deg):
    cam = compute_cam16(oklch_to_xyz(L, C, H_deg))
    return float(cam.J), float(cam.M)

# ═══════════════════════════════════════════════════════════════════════════════
# PALETTE DEFINITIONS
# ═══════════════════════════════════════════════════════════════════════════════

# Original OneDark Pro Classic (OKLCH)
ACCENTS_ORIG = {
    'coral':        (0.671, 0.1448, 17.0),
    'whiskey':      (0.727, 0.0948, 63.8),
    'chalky':       (0.825, 0.0969, 82.3),
    'green':        (0.768, 0.1103, 133.0),
    'fountainBlue': (0.723, 0.0916, 206.4),
    'malibu':       (0.730, 0.1214, 245.3),
    'purple':       (0.694, 0.1636, 318.2),
}
NAMES = list(ACCENTS_ORIG.keys())
HUES = {n: ACCENTS_ORIG[n][2] for n in NAMES}

# v1: Uniform L=0.734, C=0.1176 (mean of original absolute chromas)
V1_L = 0.734
V1_C = 0.1176

# v2: Uniform L=0.734, relative chroma = 72%
V2_L = 0.734
V2_REL_C = 0.72

# v3: CAM16 J=62, M=35 (2D exact — from our computation)
V3 = {
    'coral':        (0.7476, 0.1227, 17.0),
    'whiskey':      (0.7476, 0.1308, 63.8),
    'chalky':       (0.7476, 0.1288, 82.3),
    'green':        (0.7465, 0.1178, 133.0),
    'fountainBlue': (0.7470, 0.1046, 206.4),
    'malibu':       (0.7485, 0.1075, 245.3),
    'purple':       (0.7490, 0.1173, 318.2),
}

# ═══════════════════════════════════════════════════════════════════════════════
# COMPUTE ALL METRICS
# ═══════════════════════════════════════════════════════════════════════════════

versions = ['Original', 'v1\n(abs C)', 'v2\n(rel C)', 'v3\n(CAM16)']
version_keys = ['orig', 'v1', 'v2', 'v3']

data = {vk: {} for vk in version_keys}

for name in NAMES:
    H = HUES[name]

    # Original
    oL, oC, oH = ACCENTS_ORIG[name]
    J, M = get_cam16_JM(oL, oC, oH)
    cmax_orig = max_chroma_srgb(oL, oH)
    data['orig'][name] = {'L': oL, 'C': oC, 'H': oH, 'J': J, 'M': M,
                          'hex': oklch_to_hex(oL, oC, oH),
                          'rel_c': oC / cmax_orig * 100 if cmax_orig > 0 else 0}

    # v1
    J1, M1 = get_cam16_JM(V1_L, V1_C, H)
    cmax_v1 = max_chroma_srgb(V1_L, H)
    data['v1'][name] = {'L': V1_L, 'C': V1_C, 'H': H, 'J': J1, 'M': M1,
                        'hex': oklch_to_hex(V1_L, V1_C, H),
                        'rel_c': V1_C / cmax_v1 * 100 if cmax_v1 > 0 else 0}

    # v2
    cmax_v2 = max_chroma_srgb(V2_L, H)
    C_v2 = V2_REL_C * cmax_v2
    J2, M2 = get_cam16_JM(V2_L, C_v2, H)
    data['v2'][name] = {'L': V2_L, 'C': C_v2, 'H': H, 'J': J2, 'M': M2,
                        'hex': oklch_to_hex(V2_L, C_v2, H),
                        'rel_c': V2_REL_C * 100}

    # v3
    L3, C3, H3 = V3[name]
    J3, M3 = get_cam16_JM(L3, C3, H3)
    cmax_v3 = max_chroma_srgb(L3, H3)
    data['v3'][name] = {'L': L3, 'C': C3, 'H': H3, 'J': J3, 'M': M3,
                        'hex': oklch_to_hex(L3, C3, H3),
                        'rel_c': C3 / cmax_v3 * 100 if cmax_v3 > 0 else 0}

# Print summary table
print("=" * 140)
print("  FINAL PALETTE COMPARISON")
print("=" * 140)
for vk, vlabel in zip(version_keys, ['Original', 'v1 (abs C=0.1176)', 'v2 (rel C=72%)', 'v3 (CAM16 J=60, M=37.5)']):
    print(f"\n── {vlabel} ──")
    print(f"  {'Color':<15s} {'L':>7s} {'C':>7s} {'H':>6s} {'J':>7s} {'M':>7s} {'Rel C%':>7s} {'Hex':<9s}")
    print(f"  {'─'*15} {'─'*7} {'─'*7} {'─'*6} {'─'*7} {'─'*7} {'─'*7} {'─'*9}")
    for name in NAMES:
        d = data[vk][name]
        print(f"  {name:<15s} {d['L']:7.4f} {d['C']:7.4f} {d['H']:6.1f} {d['J']:7.2f} {d['M']:7.2f} {d['rel_c']:6.1f}% {d['hex']}")
    vals_J = [data[vk][n]['J'] for n in NAMES]
    vals_M = [data[vk][n]['M'] for n in NAMES]
    vals_L = [data[vk][n]['L'] for n in NAMES]
    print(f"  J range: {min(vals_J):.2f}–{max(vals_J):.2f} (spread {max(vals_J)-min(vals_J):.2f})")
    print(f"  M range: {min(vals_M):.2f}–{max(vals_M):.2f} (spread {max(vals_M)-min(vals_M):.2f})")
    print(f"  L range: {min(vals_L):.4f}–{max(vals_L):.4f} (spread {max(vals_L)-min(vals_L):.4f})")

# ═══════════════════════════════════════════════════════════════════════════════
# PLOTTING — 8 panels
# ═══════════════════════════════════════════════════════════════════════════════

fig = plt.figure(figsize=(22, 20))
fig.patch.set_facecolor("#1e1e1e")
gs = GridSpec(4, 2, figure=fig, hspace=0.35, wspace=0.25,
              left=0.06, right=0.97, top=0.94, bottom=0.03)

fig.suptitle("Palette Evolution: Original → v1 (abs C) → v2 (rel C) → v3 (CAM16 J+M)",
             fontsize=18, fontweight="bold", color="white", y=0.97)

def style_ax(ax, title="", ylabel=""):
    ax.set_facecolor("#282c34")
    ax.tick_params(colors="white")
    ax.xaxis.label.set_color("white")
    ax.yaxis.label.set_color("white")
    ax.title.set_color("white")
    for spine in ax.spines.values():
        spine.set_color("#444")
    if title:
        ax.set_title(title, color="white", fontsize=11, fontweight="bold")
    if ylabel:
        ax.set_ylabel(ylabel, color="white")

x = np.arange(len(NAMES))
w = 0.2  # bar width for 4 groups

# Colors per version
colors = {}
for vk in version_keys:
    colors[vk] = [data[vk][n]['hex'] for n in NAMES]

bar_alpha = [0.5, 0.65, 0.8, 1.0]

def set_xticks(ax):
    ax.set_xticks(x)
    ax.set_xticklabels(NAMES, rotation=30, ha="right", fontsize=9, color="white")

# ── Panel 1: CAM16 J (Lightness) ──
ax1 = fig.add_subplot(gs[0, 0])
style_ax(ax1, "CAM16 J (Perceived Lightness)", "J")
for i, (vk, vlabel) in enumerate(zip(version_keys, versions)):
    vals = [data[vk][n]['J'] for n in NAMES]
    ax1.bar(x + (i - 1.5) * w, vals, w, color=colors[vk], alpha=bar_alpha[i],
            edgecolor="white", linewidth=0.4, label=vlabel)
ax1.axhline(y=62, color="yellow", linestyle="--", alpha=0.4, linewidth=1, label="Target J=62")
set_xticks(ax1)
ax1.legend(fontsize=7.5, facecolor="#333", labelcolor="white", ncol=3, loc="lower left")
ax1.set_ylim(45, 75)

# ── Panel 2: CAM16 M (Colorfulness) ──
ax2 = fig.add_subplot(gs[0, 1])
style_ax(ax2, "CAM16 M (Perceived Colorfulness)", "M")
for i, (vk, vlabel) in enumerate(zip(version_keys, versions)):
    vals = [data[vk][n]['M'] for n in NAMES]
    ax2.bar(x + (i - 1.5) * w, vals, w, color=colors[vk], alpha=bar_alpha[i],
            edgecolor="white", linewidth=0.4, label=vlabel)
ax2.axhline(y=35, color="yellow", linestyle="--", alpha=0.4, linewidth=1, label="Target M=35")
set_xticks(ax2)
ax2.legend(fontsize=7.5, facecolor="#333", labelcolor="white", ncol=3, loc="upper left")

# ── Panel 3: OKLCH L ──
ax3 = fig.add_subplot(gs[1, 0])
style_ax(ax3, "OKLCH Lightness (L)", "L")
for i, (vk, vlabel) in enumerate(zip(version_keys, versions)):
    vals = [data[vk][n]['L'] for n in NAMES]
    ax3.bar(x + (i - 1.5) * w, vals, w, color=colors[vk], alpha=bar_alpha[i],
            edgecolor="white", linewidth=0.4, label=vlabel)
set_xticks(ax3)
ax3.legend(fontsize=7.5, facecolor="#333", labelcolor="white", ncol=2)
ax3.set_ylim(0.6, 0.9)

# ── Panel 4: OKLCH Chroma (C) ──
ax4 = fig.add_subplot(gs[1, 1])
style_ax(ax4, "OKLCH Chroma (C)", "C")
for i, (vk, vlabel) in enumerate(zip(version_keys, versions)):
    vals = [data[vk][n]['C'] for n in NAMES]
    ax4.bar(x + (i - 1.5) * w, vals, w, color=colors[vk], alpha=bar_alpha[i],
            edgecolor="white", linewidth=0.4, label=vlabel)
# Gamut boundary at v3 L values
cmax_v3 = [max_chroma_srgb(V3[n][0], HUES[n]) for n in NAMES]
ax4.plot(x, cmax_v3, "v", color="red", markersize=7, label="sRGB gamut limit", zorder=5)
set_xticks(ax4)
ax4.legend(fontsize=7.5, facecolor="#333", labelcolor="white", ncol=3)

# ── Panel 5: Relative Chroma (% of sRGB gamut) ──
ax5 = fig.add_subplot(gs[2, 0])
style_ax(ax5, "Relative Chroma (% of sRGB Gamut)", "Rel C%")
for i, (vk, vlabel) in enumerate(zip(version_keys, versions)):
    vals = [data[vk][n]['rel_c'] for n in NAMES]
    ax5.bar(x + (i - 1.5) * w, vals, w, color=colors[vk], alpha=bar_alpha[i],
            edgecolor="white", linewidth=0.4, label=vlabel)
ax5.axhline(y=100, color="red", linestyle="--", alpha=0.3, linewidth=1, label="Gamut limit")
set_xticks(ax5)
ax5.legend(fontsize=7.5, facecolor="#333", labelcolor="white", ncol=3)

# ── Panel 6: Spread comparison (summary stats) ──
ax6 = fig.add_subplot(gs[2, 1])
style_ax(ax6, "Uniformity: Spread (max − min) per Metric", "Spread")

metrics = ['J spread', 'M spread', 'L spread ×100', 'C spread ×100', 'Rel C spread']
bar_x = np.arange(len(metrics))
bw = 0.18

for i, (vk, vlabel) in enumerate(zip(version_keys, versions)):
    j_spread = max(data[vk][n]['J'] for n in NAMES) - min(data[vk][n]['J'] for n in NAMES)
    m_spread = max(data[vk][n]['M'] for n in NAMES) - min(data[vk][n]['M'] for n in NAMES)
    l_spread = (max(data[vk][n]['L'] for n in NAMES) - min(data[vk][n]['L'] for n in NAMES)) * 100
    c_spread = (max(data[vk][n]['C'] for n in NAMES) - min(data[vk][n]['C'] for n in NAMES)) * 100
    rc_spread = max(data[vk][n]['rel_c'] for n in NAMES) - min(data[vk][n]['rel_c'] for n in NAMES)
    spreads = [j_spread, m_spread, l_spread, c_spread, rc_spread]

    # Use v3 colors for the bars (since we want to highlight it)
    bar_color = '#56b6c2' if vk == 'v3' else ['#e06c74', '#d09965', '#97c278', '#c678dd'][i]
    ax6.bar(bar_x + (i - 1.5) * bw, spreads, bw, color=bar_color, alpha=bar_alpha[i],
            edgecolor="white", linewidth=0.4, label=vlabel)

ax6.set_xticks(bar_x)
ax6.set_xticklabels(metrics, fontsize=9, color="white")
ax6.legend(fontsize=7.5, facecolor="#333", labelcolor="white", ncol=2)
ax6.axhline(y=0, color="#555", linewidth=0.5)

# ── Panel 7 & 8: Color swatches (full width) ──
ax7 = fig.add_subplot(gs[3, :])
style_ax(ax7, "")
ax7.set_xlim(-0.5, len(NAMES))
ax7.set_ylim(-0.3, 5.2)
ax7.set_xticks([])
ax7.set_yticks([])

swatch_h = 0.95
row_labels = ['Original', 'v1 (abs C=0.1176)', 'v2 (rel C=72%)', 'v3 (CAM16 J=62, M=35)']
row_vks = version_keys

for row_idx, (vk, rlabel) in enumerate(zip(reversed(row_vks), reversed(row_labels))):
    y = row_idx * (swatch_h + 0.15) + 0.1
    ax7.text(-0.45, y + swatch_h / 2, rlabel, fontsize=9, color="#ccc",
             va="center", ha="right", fontweight="bold" if vk == 'v3' else "normal")
    for i, name in enumerate(NAMES):
        d = data[vk][name]
        ax7.add_patch(plt.Rectangle((i - 0.45, y), 0.9, swatch_h,
                                    facecolor=d['hex'], edgecolor="white", linewidth=0.5))
        # J and M as text inside swatch
        txt = f"J={d['J']:.1f}\nM={d['M']:.1f}"
        ax7.text(i, y + swatch_h / 2, txt, ha="center", va="center",
                 fontsize=6, color="white", fontweight="bold",
                 path_effects=[pe.withStroke(linewidth=1.5, foreground="black")])

# Color name labels at bottom
for i, name in enumerate(NAMES):
    ax7.text(i, -0.15, name, ha="center", fontsize=9, color="white", rotation=30)

# Save
outdir = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(outdir, exist_ok=True)
outpath = os.path.join(outdir, "final_comparison.png")
plt.savefig(outpath, dpi=180, facecolor=fig.get_facecolor())
plt.close()
print(f"\n✓ Saved: {outpath}")
