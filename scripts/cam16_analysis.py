#!/usr/bin/env python3
"""
CAM16 Perceptual Analysis

CAM16 (Color Appearance Model 2016) is the latest CIE-recommended color
appearance model. Unlike OKLCH, it accounts for:
  - Chromatic adaptation
  - Viewing conditions (background luminance, surround)
  - Helmholtz-Kohlrausch effect (implicitly through its J computation)
  - Hunt effect (colorfulness increases with luminance)

We use it to analyze whether our palette's uniform OKLCH L actually
produces uniform *perceived* lightness (CAM16 J).

Viewing conditions for a dark-mode code editor:
  - L_A = 16 cd/m² (adapting luminance, typical dark mode)
  - Y_b = 20 (relative background luminance)
  - Surround = 'average' (normal monitor viewing)
"""

import os
import numpy as np
import matplotlib.pyplot as plt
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


def max_chroma_srgb(L, H_deg, lo=0.0, hi=0.5, tol=1e-5):
    while hi - lo > tol:
        mid = (lo + hi) / 2
        a = mid * np.cos(np.radians(H_deg))
        b = mid * np.sin(np.radians(H_deg))
        lab = np.array([L, a, b])
        xyz = colour.Oklab_to_XYZ(lab)
        rgb = colour.XYZ_to_RGB(xyz, colour.RGB_COLOURSPACES["sRGB"])
        if np.all(rgb >= -1e-6) and np.all(rgb <= 1 + 1e-6):
            lo = mid
        else:
            hi = mid
    return lo


# ─── CAM16 setup ─────────────────────────────────────────────────────────────

# Dark-mode editor viewing conditions
# D65 whitepoint XYZ (Y=100 scale for CAM16)
XYZ_W = np.array([95.047, 100.0, 108.883])  # D65 whitepoint XYZ at Y=100

CAM16_ENV = colour.appearance.InductionFactors_CIECAM16(
    F=1.0,     # average surround
    c=0.69,    # average surround
    N_c=1.0    # average surround
)

def compute_cam16(xyz_d65):
    """Compute CAM16 appearance attributes.
    Input: XYZ in [0, 1] scale (Y=1 for white)."""
    # CAM16 expects Y=100 scale
    xyz_100 = xyz_d65 * 100
    spec = colour.appearance.XYZ_to_CIECAM16(
        XYZ=xyz_100,
        XYZ_w=XYZ_W,
        L_A=16,    # adapting luminance for dark mode
        Y_b=20,    # relative background luminance
        surround=CAM16_ENV,
    )
    return spec


# ─── Accent data ─────────────────────────────────────────────────────────────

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
REL_C_TARGET = 0.72


# ═══════════════════════════════════════════════════════════════════════════════
# ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════

print("=" * 120)
print("  CAM16 PERCEPTUAL ANALYSIS — Comparing OKLCH uniformity with CAM16 perceived lightness")
print("=" * 120)

# 1. Original accents through CAM16
print(f"\n── ORIGINAL accents → CAM16 ──\n")
print(f"  {'Color':<15s} {'OKLCH L':>7s} {'OKLCH C':>7s} {'H(ok)':>6s} │ {'J':>7s} {'C16':>7s} {'M16':>7s} {'s16':>7s} {'h16':>7s} {'Q':>7s} │ {'Hex':<9s}")
print(f"  {'─'*15} {'─'*7} {'─'*7} {'─'*6} │ {'─'*7} {'─'*7} {'─'*7} {'─'*7} {'─'*7} {'─'*7} │ {'─'*9}")

orig_cam_data = {}
for name, (oL, oC, H) in ACCENTS.items():
    xyz = oklch_to_xyz(oL, oC, H)
    cam = compute_cam16(xyz)
    hex_val = oklch_to_hex(oL, oC, H)
    orig_cam_data[name] = {
        "J": float(cam.J), "C": float(cam.C), "M": float(cam.M),
        "s": float(cam.s), "h": float(cam.h), "Q": float(cam.Q),
        "hex": hex_val
    }
    print(f"  {name:<15s} {oL:7.3f} {oC:7.4f} {H:6.1f} │ {cam.J:7.2f} {cam.C:7.2f} {cam.M:7.2f} {cam.s:7.2f} {cam.h:7.1f} {cam.Q:7.2f} │ {hex_val}")

# 2. Draft v2 (rel C @ 72%, uniform L) through CAM16
print(f"\n── DRAFT v2 (L={DRAFT_L}, rel C=72%) → CAM16 ──\n")
print(f"  {'Color':<15s} {'OKLCH L':>7s} {'OKLCH C':>7s} {'H(ok)':>6s} │ {'J':>7s} {'C16':>7s} {'M16':>7s} {'s16':>7s} {'h16':>7s} {'Q':>7s} │ {'Hex':<9s}")
print(f"  {'─'*15} {'─'*7} {'─'*7} {'─'*6} │ {'─'*7} {'─'*7} {'─'*7} {'─'*7} {'─'*7} {'─'*7} │ {'─'*9}")

draft_cam_data = {}
for name, (oL, oC, H) in ACCENTS.items():
    cmax = max_chroma_srgb(DRAFT_L, H)
    C = REL_C_TARGET * cmax
    xyz = oklch_to_xyz(DRAFT_L, C, H)
    cam = compute_cam16(xyz)
    hex_val = oklch_to_hex(DRAFT_L, C, H)
    draft_cam_data[name] = {
        "J": float(cam.J), "C": float(cam.C), "M": float(cam.M),
        "s": float(cam.s), "h": float(cam.h), "Q": float(cam.Q),
        "hex": hex_val, "oklch_C": C
    }
    print(f"  {name:<15s} {DRAFT_L:7.3f} {C:7.4f} {H:6.1f} │ {cam.J:7.2f} {cam.C:7.2f} {cam.M:7.2f} {cam.s:7.2f} {cam.h:7.1f} {cam.Q:7.2f} │ {hex_val}")

# 3. Compute M-equalized palette (target M=37.5)
TARGET_M = 37.5

def find_C_for_target_M(target_M, L, H_deg, lo=0.001, hi=None, tol=1e-5):
    """Binary search OKLCH chroma to achieve target CAM16 M at given L, H."""
    if hi is None:
        hi = max_chroma_srgb(L, H_deg)
    M_max = float(compute_cam16(oklch_to_xyz(L, hi, H_deg)).M)
    if target_M > M_max:
        return hi, M_max, True
    for _ in range(100):
        mid = (lo + hi) / 2
        M_mid = float(compute_cam16(oklch_to_xyz(L, mid, H_deg)).M)
        if M_mid < target_M:
            lo = mid
        else:
            hi = mid
        if hi - lo < tol:
            break
    c = (lo + hi) / 2
    return c, float(compute_cam16(oklch_to_xyz(L, c, H_deg)).M), False

print(f"\n── CAM16 M-EQUALIZED PALETTE (target M={TARGET_M}) ──\n")
print(f"  Draft v2 CAM16 M values: {[f'{draft_cam_data[n]['M']:.2f}' for n in ACCENTS]}")
m_vals = [draft_cam_data[n]["M"] for n in ACCENTS]
print(f"  M spread (draft v2) = {max(m_vals) - min(m_vals):.2f}")
j_vals = [draft_cam_data[n]["J"] for n in ACCENTS]
mean_J = np.mean(j_vals)

print(f"\n  {'Color':<15s} {'H(ok)':>6s} │ {'Dft2 C':>7s} {'Dft2 M':>7s} │ {'M-eq C':>7s} {'Actual M':>8s} {'CAM16 J':>8s} {'Clip':>5s} │ {'Dft2 hex':<9s} {'M-eq hex':<9s}")
print(f"  {'─'*15} {'─'*6} │ {'─'*7} {'─'*7} │ {'─'*7} {'─'*8} {'─'*8} {'─'*5} │ {'─'*9} {'─'*9}")

cam16_equalized = {}
for name, (oL, oC, H) in ACCENTS.items():
    C_found, M_actual, clipped = find_C_for_target_M(TARGET_M, DRAFT_L, H)
    xyz = oklch_to_xyz(DRAFT_L, C_found, H)
    cam = compute_cam16(xyz)
    hex_val = oklch_to_hex(DRAFT_L, C_found, H)
    draft_hex = draft_cam_data[name]["hex"]
    draft_M = draft_cam_data[name]["M"]

    cam16_equalized[name] = {
        "L": DRAFT_L, "C": C_found, "H": H,
        "J": float(cam.J), "M": M_actual, "hex": hex_val
    }

    clip_str = "CLIP" if clipped else ""
    print(f"  {name:<15s} {H:6.1f} │ {draft_cam_data[name]['oklch_C']:7.4f} {draft_M:7.2f} │ {C_found:7.4f} {M_actual:8.2f} {cam.J:8.2f} {clip_str:>5s} │ {draft_hex:<9s} {hex_val:<9s}")


# ═══════════════════════════════════════════════════════════════════════════════
# PLOTTING
# ═══════════════════════════════════════════════════════════════════════════════

fig, axes = plt.subplots(2, 2, figsize=(16, 13))
fig.suptitle("CAM16 Color Appearance Model Analysis", fontsize=16, fontweight="bold", y=0.98)
fig.patch.set_facecolor("#1e1e1e")

for ax in axes.flat:
    ax.set_facecolor("#282c34")
    ax.tick_params(colors="white")
    ax.xaxis.label.set_color("white")
    ax.yaxis.label.set_color("white")
    ax.title.set_color("white")
    for spine in ax.spines.values():
        spine.set_color("#444")

names = list(ACCENTS.keys())
x = np.arange(len(names))

# ── Panel 1: CAM16 J comparison ──
ax1 = axes[0, 0]
orig_J = [orig_cam_data[n]["J"] for n in names]
draft_J_vals = [draft_cam_data[n]["J"] for n in names]
meq_J = [cam16_equalized[n]["J"] for n in names]

w = 0.25
colors_orig = [oklch_to_hex(*ACCENTS[n]) for n in names]
colors_draft = [draft_cam_data[n]["hex"] for n in names]
colors_meq = [cam16_equalized[n]["hex"] for n in names]

ax1.bar(x - w, orig_J, w, color=colors_orig, alpha=0.6, edgecolor="white", linewidth=0.5, label="Original")
ax1.bar(x, draft_J_vals, w, color=colors_draft, alpha=0.8, edgecolor="white", linewidth=0.5, label="Draft v2 (rel C=72%)")
ax1.bar(x + w, meq_J, w, color=colors_meq, alpha=1.0, edgecolor="white", linewidth=0.5, label=f"M={TARGET_M} equalized")

ax1.axhline(y=mean_J, color="yellow", linestyle="--", alpha=0.5, label=f"Mean J={mean_J:.1f}")
ax1.set_xticks(x)
ax1.set_xticklabels(names, rotation=30, ha="right", fontsize=9, color="white")
ax1.set_ylabel("CAM16 J (Lightness)")
ax1.set_title("CAM16 Perceived Lightness (J)")
ax1.legend(fontsize=8, facecolor="#333", labelcolor="white")

# ── Panel 2: CAM16 M (colorfulness) comparison ──
ax2 = axes[0, 1]
orig_M = [orig_cam_data[n]["M"] for n in names]
draft_M16 = [draft_cam_data[n]["M"] for n in names]
meq_M = [cam16_equalized[n]["M"] for n in names]

ax2.bar(x - w, orig_M, w, color=colors_orig, alpha=0.6, edgecolor="white", linewidth=0.5, label="Original")
ax2.bar(x, draft_M16, w, color=colors_draft, alpha=0.7, edgecolor="white", linewidth=0.5, label="Draft v2 (rel C=72%)")
ax2.bar(x + w, meq_M, w, color=colors_meq, alpha=1.0, edgecolor="white", linewidth=0.5, label=f"M={TARGET_M} equalized")

ax2.axhline(y=TARGET_M, color="yellow", linestyle="--", alpha=0.5, label=f"Target M={TARGET_M}")
ax2.set_xticks(x)
ax2.set_xticklabels(names, rotation=30, ha="right", fontsize=9, color="white")
ax2.set_ylabel("CAM16 M (Colorfulness)")
ax2.set_title("CAM16 Colorfulness (M)\n(uniform M = perceptually equal vividness)")
ax2.legend(fontsize=8, facecolor="#333", labelcolor="white")

# ── Panel 3: Color swatches — 3 rows ──
ax3 = axes[1, 0]
ax3.set_xlim(0, len(names))
ax3.set_ylim(0, 4.5)
ax3.set_title("Visual Comparison: Original → Draft v2 → M-Equalized")
ax3.set_xticks([])
ax3.set_yticks([])

for i, name in enumerate(names):
    ax3.add_patch(plt.Rectangle((i + 0.05, 3.3), 0.9, 0.85, facecolor=colors_orig[i], edgecolor="white", linewidth=0.5))
    ax3.text(i + 0.5, 3.72, "ORIG", ha="center", fontsize=7, color="white", fontweight="bold")

    ax3.add_patch(plt.Rectangle((i + 0.05, 2.2), 0.9, 0.85, facecolor=colors_draft[i], edgecolor="white", linewidth=0.5))
    ax3.text(i + 0.5, 2.62, "DFT2", ha="center", fontsize=7, color="white", fontweight="bold")

    ax3.add_patch(plt.Rectangle((i + 0.05, 1.1), 0.9, 0.85, facecolor=colors_meq[i], edgecolor="white", linewidth=0.5))
    ax3.text(i + 0.5, 1.52, f"M={TARGET_M}", ha="center", fontsize=6, color="white", fontweight="bold")

    ax3.text(i + 0.5, 0.5, name, ha="center", fontsize=8, color="white", rotation=30)

ax3.text(-0.3, 3.72, "Original\n(varied L,C)", fontsize=8, color="#aaa", va="center", ha="right")
ax3.text(-0.3, 2.62, "Draft v2\n(rel C=72%)", fontsize=8, color="#aaa", va="center", ha="right")
ax3.text(-0.3, 1.52, f"M={TARGET_M}\nequalized", fontsize=8, color="#aaa", va="center", ha="right")

# ── Panel 4: OKLCH chroma adjustments for M equalization ──
ax4 = axes[1, 1]
draft_C = [draft_cam_data[n]["oklch_C"] for n in names]
meq_C = [cam16_equalized[n]["C"] for n in names]

ax4.bar(x - 0.2, draft_C, 0.35, color=colors_draft, alpha=0.7, edgecolor="white", linewidth=0.5, label="Draft v2 (rel C=72%)")
ax4.bar(x + 0.2, meq_C, 0.35, color=colors_meq, alpha=1.0, edgecolor="white", linewidth=0.5, label=f"M={TARGET_M} equalized")

for i in range(len(names)):
    ax4.text(x[i] + 0.2, meq_C[i] + 0.002, f"{meq_C[i]:.3f}", ha="center", fontsize=7, color="white")

ax4.set_xticks(x)
ax4.set_xticklabels(names, rotation=30, ha="right", fontsize=9, color="white")
ax4.set_ylabel("OKLCH Chroma")
ax4.set_title("OKLCH Chroma: Draft v2 vs M-Equalized\n(chroma tuned per-hue for uniform CAM16 M)")
ax4.legend(fontsize=8, facecolor="#333", labelcolor="white")

plt.tight_layout(rect=[0, 0, 1, 0.96])
outdir = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(outdir, exist_ok=True)
outpath = os.path.join(outdir, "cam16_analysis.png")
plt.savefig(outpath, dpi=180, facecolor=fig.get_facecolor())
plt.close()
print(f"\n✓ Saved: {outpath}")

# ═══════════════════════════════════════════════════════════════════════════════
# SUMMARY
# ═══════════════════════════════════════════════════════════════════════════════

print(f"\n── SUMMARY ──")
print(f"  Strategy: uniform OKLCH L={DRAFT_L}, per-hue chroma tuned to CAM16 M={TARGET_M}")
print(f"  J range: {min(cam16_equalized[n]['J'] for n in names):.2f} – {max(cam16_equalized[n]['J'] for n in names):.2f}")
print(f"  M range: {min(cam16_equalized[n]['M'] for n in names):.2f} – {max(cam16_equalized[n]['M'] for n in names):.2f}")
print(f"  All within sRGB: {'Yes' if all(not cam16_equalized[n].get('clipped') for n in names) else 'No'}")
