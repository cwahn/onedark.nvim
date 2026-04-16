#!/usr/bin/env python3
"""
CAM16 M-Equalized Palette Generator

Instead of uniform relative chroma, target a uniform CAM16 Colorfulness (M).
For each hue, binary-search OKLCH chroma to hit the target M at L=0.734.

Shows multiple target M levels side-by-side for comparison.
"""

import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
import colour

# ─── Helpers ──────────────────────────────────────────────────────────────────

def oklch_to_xyz(L, C, H_deg):
    a = C * np.cos(np.radians(H_deg))
    b = C * np.sin(np.radians(H_deg))
    return colour.Oklab_to_XYZ(np.array([L, a, b]))

def oklch_to_srgb(L, C, H_deg):
    xyz = oklch_to_xyz(L, C, H_deg)
    linear = colour.XYZ_to_RGB(xyz, colour.RGB_COLOURSPACES["sRGB"])
    linear = np.clip(linear, 0, 1)
    return colour.models.eotf_inverse_sRGB(linear)

def oklch_to_hex(L, C, H):
    srgb = oklch_to_srgb(L, C, H)
    srgb = np.clip(srgb, 0, 1)
    r, g, b = (srgb * 255).astype(int)
    return f"#{r:02x}{g:02x}{b:02x}"

def is_in_srgb(L, C, H_deg, tol=1e-6):
    a = C * np.cos(np.radians(H_deg))
    b = C * np.sin(np.radians(H_deg))
    xyz = colour.Oklab_to_XYZ(np.array([L, a, b]))
    rgb = colour.XYZ_to_RGB(xyz, colour.RGB_COLOURSPACES["sRGB"])
    return np.all(rgb >= -tol) and np.all(rgb <= 1 + tol)

def max_chroma_srgb(L, H_deg, lo=0.0, hi=0.5, tol=1e-5):
    while hi - lo > tol:
        mid = (lo + hi) / 2
        if is_in_srgb(L, mid, H_deg):
            lo = mid
        else:
            hi = mid
    return lo

# ─── CAM16 setup ─────────────────────────────────────────────────────────────

XYZ_W = np.array([95.047, 100.0, 108.883])
CAM16_ENV = colour.appearance.InductionFactors_CIECAM16(F=1.0, c=0.69, N_c=1.0)

def compute_cam16(xyz_d65):
    xyz_100 = xyz_d65 * 100
    return colour.appearance.XYZ_to_CIECAM16(
        XYZ=xyz_100, XYZ_w=XYZ_W, L_A=16, Y_b=20, surround=CAM16_ENV,
    )

def get_cam16_M(L, C, H):
    xyz = oklch_to_xyz(L, C, H)
    cam = compute_cam16(xyz)
    return float(cam.M)

def find_C_for_target_M(target_M, L, H, lo=0.001, hi=None, tol=1e-5):
    """Binary search OKLCH chroma to achieve target CAM16 M at given L, H."""
    if hi is None:
        hi = max_chroma_srgb(L, H)

    # Check if target M is achievable
    M_max = get_cam16_M(L, hi, H)
    if target_M > M_max:
        return hi, M_max, True  # clipped to gamut boundary

    for _ in range(100):
        mid = (lo + hi) / 2
        M_mid = get_cam16_M(L, mid, H)
        if M_mid < target_M:
            lo = mid
        else:
            hi = mid
        if hi - lo < tol:
            break
    return (lo + hi) / 2, get_cam16_M(L, (lo + hi) / 2, H), False


# ─── Data ─────────────────────────────────────────────────────────────────────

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
names = list(ACCENTS.keys())

TARGET_MS = [30, 33, 35, 37.5, 40, 45]

# ═══════════════════════════════════════════════════════════════════════════════
# ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════

print("=" * 130)
print("  CAM16 M-EQUALIZED PALETTE — Finding OKLCH chroma for uniform colorfulness")
print("=" * 130)

# First show max achievable M per hue at L=0.734
print(f"\n── Max achievable CAM16 M at L={DRAFT_L} (gamut boundary) ──\n")
print(f"  {'Color':<15s} {'H':>6s} {'Max C':>8s} {'Max M':>8s} │ {'Hex at max':<9s}")
print(f"  {'─'*15} {'─'*6} {'─'*8} {'─'*8} │ {'─'*9}")

max_M_per_hue = {}
for name, (oL, oC, H) in ACCENTS.items():
    cmax = max_chroma_srgb(DRAFT_L, H)
    M_max = get_cam16_M(DRAFT_L, cmax, H)
    max_M_per_hue[name] = M_max
    hex_max = oklch_to_hex(DRAFT_L, cmax, H)
    print(f"  {name:<15s} {H:6.1f} {cmax:8.4f} {M_max:8.2f} │ {hex_max}")

max_achievable = min(max_M_per_hue.values())
print(f"\n  Bottleneck: {min(max_M_per_hue, key=max_M_per_hue.get)} at M={max_achievable:.2f}")
print(f"  → Maximum uniform M without clipping: {max_achievable:.1f}")

# Compute palettes for each target M
all_results = {}
for target_M in TARGET_MS:
    print(f"\n── Target M = {target_M} ──")
    if target_M > max_achievable:
        print(f"  ⚠ Exceeds max achievable ({max_achievable:.1f}), some colors will clip!")
    print(f"  {'Color':<15s} {'H':>6s} {'OKLCH C':>8s} {'Rel C%':>7s} {'CAM16 M':>8s} {'CAM16 J':>8s} {'Clip?':>6s} │ {'Hex':<9s}")
    print(f"  {'─'*15} {'─'*6} {'─'*8} {'─'*7} {'─'*8} {'─'*8} {'─'*6} │ {'─'*9}")

    results = {}
    for name, (oL, oC, H) in ACCENTS.items():
        C_found, M_actual, clipped = find_C_for_target_M(target_M, DRAFT_L, H)
        cmax = max_chroma_srgb(DRAFT_L, H)
        rel_c = C_found / cmax * 100 if cmax > 0 else 0

        xyz = oklch_to_xyz(DRAFT_L, C_found, H)
        cam = compute_cam16(xyz)
        hex_val = oklch_to_hex(DRAFT_L, C_found, H)

        clip_str = "CLIP" if clipped else ""
        results[name] = {"C": C_found, "M": M_actual, "J": float(cam.J),
                         "hex": hex_val, "rel_c": rel_c, "clipped": clipped}
        print(f"  {name:<15s} {H:6.1f} {C_found:8.4f} {rel_c:6.1f}% {M_actual:8.2f} {cam.J:8.2f} {clip_str:>6s} │ {hex_val}")

    all_results[target_M] = results

# Show current draft v2 M values for reference
print(f"\n── Current Draft v2 (rel C=72%) CAM16 M values ──\n")
print(f"  {'Color':<15s} {'M':>8s} {'Hex':<9s}")
print(f"  {'─'*15} {'─'*8} {'─'*9}")
for name, (oL, oC, H) in ACCENTS.items():
    cmax = max_chroma_srgb(DRAFT_L, H)
    C = 0.72 * cmax
    M = get_cam16_M(DRAFT_L, C, H)
    hex_val = oklch_to_hex(DRAFT_L, C, H)
    print(f"  {name:<15s} {M:8.2f} {hex_val}")

# ═══════════════════════════════════════════════════════════════════════════════
# PLOTTING
# ═══════════════════════════════════════════════════════════════════════════════

n_targets = len(TARGET_MS)
fig, axes = plt.subplots(2, 1, figsize=(16, 14),
                         gridspec_kw={"height_ratios": [1, 2]})
fig.suptitle("CAM16 M-Equalized Palette Options", fontsize=16, fontweight="bold", y=0.98)
fig.patch.set_facecolor("#1e1e1e")

for ax in axes:
    ax.set_facecolor("#282c34")
    ax.tick_params(colors="white")
    ax.xaxis.label.set_color("white")
    ax.yaxis.label.set_color("white")
    ax.title.set_color("white")
    for spine in ax.spines.values():
        spine.set_color("#444")

# ── Panel 1: Chroma required per hue for each target M ──
ax1 = axes[0]
x = np.arange(len(names))
total_w = 0.8
bar_w = total_w / n_targets

for i, target_M in enumerate(TARGET_MS):
    res = all_results[target_M]
    chromas = [res[n]["C"] for n in names]
    colors = [res[n]["hex"] for n in names]
    offset = -total_w/2 + bar_w/2 + i * bar_w
    bars = ax1.bar(x + offset, chromas, bar_w, color=colors, edgecolor="white", linewidth=0.3,
                   label=f"M={target_M}")

# Show gamut max
cmax_vals = [max_chroma_srgb(DRAFT_L, ACCENTS[n][2]) for n in names]
ax1.plot(x, cmax_vals, "^", color="red", markersize=8, label="Gamut max", zorder=5)

ax1.set_xticks(x)
ax1.set_xticklabels(names, rotation=30, ha="right", fontsize=10, color="white")
ax1.set_ylabel("OKLCH Chroma Required")
ax1.set_title("OKLCH Chroma Needed for Each Target CAM16 M\n(▲ = sRGB gamut limit)")
ax1.legend(fontsize=8, facecolor="#333", labelcolor="white", ncol=n_targets)

# ── Panel 2: Color swatches for each M level ──
ax2 = axes[1]
n_cols = len(names)
n_rows = n_targets + 2  # +1 for original, +1 for draft v2
ax2.set_xlim(0, n_cols)
ax2.set_ylim(0, n_rows + 0.5)
ax2.set_title("Color Comparison Across Target M Values")
ax2.set_xticks([])
ax2.set_yticks([])

row_h = 0.85
row_gap = 0.15

# Row labels on left
def draw_row(row_idx, label, get_color_and_j_fn):
    y = n_rows - row_idx - 0.5
    ax2.text(-0.3, y + row_h/2, label, fontsize=9, color="#aaa", va="center", ha="right")
    for i, name in enumerate(names):
        hex_color, j_val = get_color_and_j_fn(name)
        ax2.add_patch(plt.Rectangle((i + 0.05, y), 0.9, row_h, facecolor=hex_color,
                                    edgecolor="white", linewidth=0.3))
        if j_val is not None:
            ax2.text(i + 0.5, y + row_h/2, f"J={j_val:.1f}", ha="center", va="center",
                     fontsize=6.5, color="white", fontweight="bold",
                     path_effects=[pe.withStroke(linewidth=2, foreground="black")])

# Original
def orig_color_j(name):
    oL, oC, H = ACCENTS[name]
    hex_val = oklch_to_hex(oL, oC, H)
    xyz = oklch_to_xyz(oL, oC, H)
    cam = compute_cam16(xyz)
    return hex_val, float(cam.J)
draw_row(0, "Original", orig_color_j)

# Draft v2 (rel C 72%)
def draft_color_j(name):
    H = ACCENTS[name][2]
    cmax = max_chroma_srgb(DRAFT_L, H)
    C = 0.72 * cmax
    hex_val = oklch_to_hex(DRAFT_L, C, H)
    xyz = oklch_to_xyz(DRAFT_L, C, H)
    cam = compute_cam16(xyz)
    return hex_val, float(cam.J)
draw_row(1, "Draft v2\n(rel C=72%)", draft_color_j)

# Each M target
for j, target_M in enumerate(TARGET_MS):
    clipped_any = any(all_results[target_M][n]["clipped"] for n in names)
    label = f"M={target_M}" + (" ⚠" if clipped_any else "")
    draw_row(j + 2, label, lambda n, m=target_M: (all_results[m][n]["hex"], all_results[m][n]["J"]))

# Column labels at bottom
for i, name in enumerate(names):
    ax2.text(i + 0.5, -0.2, name, ha="center", fontsize=9, color="white", rotation=30)

plt.tight_layout(rect=[0, 0, 1, 0.96])
outdir = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(outdir, exist_ok=True)
outpath = os.path.join(outdir, "cam16_m_equalized.png")
plt.savefig(outpath, dpi=180, facecolor=fig.get_facecolor())
plt.close()
print(f"\n✓ Saved: {outpath}")
