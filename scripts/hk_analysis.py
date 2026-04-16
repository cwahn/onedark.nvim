#!/usr/bin/env python3
"""
Helmholtz-Kohlrausch Effect Analysis

Implements the Nayatani (1997) simple estimation method to compute
the H-K correction factor for each accent hue.

The H-K effect causes saturated colors to appear brighter than their
measured luminance. The correction factor tells us HOW MUCH brighter
each hue appears at a given chroma, relative to an achromatic reference.

Reference:
  Nayatani, Y. (1997). "Simple Estimation Methods for the
  Helmholtz-Kohlrausch Effect." Color Research & Application, 22(6), 385-401.

Formula (Method I — variable chromatic color):
  K_Br = 0.2717 × [(6.469 + 6.362 × S_uv^0.4495) / (6.469 + S_uv^0.4495)]
         × [1 + 0.2 × q(θ)]

  q(θ) = -0.01585 - 0.03017·cos(θ) - 0.04556·cos(2θ) - 0.02677·cos(3θ)
         - 0.00295·cos(4θ) + 0.14592·sin(θ) + 0.05084·sin(2θ)
         - 0.01900·sin(3θ) - 0.00764·sin(4θ)

  Where θ is the hue angle in CIE 1976 UCS (u'v'), and S_uv is the
  CIE 1976 UCS saturation: S_uv = 13 × √((u' - u'_n)² + (v' - v'_n)²)
  with D65 white point: u'_n = 0.1978, v'_n = 0.4683

  Equivalent Achromatic Lightness:
  L*_EAL = K_Br × L*
"""

import os
import numpy as np
import matplotlib.pyplot as plt
import colour

# ─── Helpers ──────────────────────────────────────────────────────────────────

def oklch_to_srgb(L, C, H_deg):
    """OKLCH → clipped sRGB [0,1]."""
    a = C * np.cos(np.radians(H_deg))
    b = C * np.sin(np.radians(H_deg))
    lab = np.array([L, a, b])
    xyz = colour.Oklab_to_XYZ(lab)
    linear = colour.XYZ_to_RGB(xyz, colour.RGB_COLOURSPACES["sRGB"])
    linear = np.clip(linear, 0, 1)
    return colour.models.eotf_inverse_sRGB(linear)


def oklch_to_hex(L, C, H):
    srgb = oklch_to_srgb(L, C, H)
    srgb = np.clip(srgb, 0, 1)
    r, g, b = (srgb * 255).astype(int)
    return f"#{r:02x}{g:02x}{b:02x}"


def srgb_to_xyz(srgb):
    """sRGB [0,1] → XYZ (D65, Y=1)."""
    linear = colour.models.eotf_sRGB(srgb)
    return colour.RGB_to_XYZ(linear, colour.RGB_COLOURSPACES["sRGB"])


def xyz_to_cieluv(xyz):
    """XYZ → CIELUV (L*, u*, v*) with D65 illuminant."""
    return colour.XYZ_to_Luv(xyz, colour.CCS_ILLUMINANTS["CIE 1931 2 Degree Standard Observer"]["D65"])


def xyz_to_upvp(xyz):
    """XYZ → CIE 1976 UCS (u', v')."""
    X, Y, Z = xyz
    denom = X + 15 * Y + 3 * Z
    if denom == 0:
        return 0.0, 0.0
    u_prime = 4 * X / denom
    v_prime = 9 * Y / denom
    return u_prime, v_prime


# D65 white point in u'v'
UN_PRIME = 0.1978
VN_PRIME = 0.4683


def nayatani_q(theta_rad):
    """Nayatani's q(θ) function for H-K hue dependence."""
    return (-0.01585
            - 0.03017 * np.cos(theta_rad)
            - 0.04556 * np.cos(2 * theta_rad)
            - 0.02677 * np.cos(3 * theta_rad)
            - 0.00295 * np.cos(4 * theta_rad)
            + 0.14592 * np.sin(theta_rad)
            + 0.05084 * np.sin(2 * theta_rad)
            - 0.01900 * np.sin(3 * theta_rad)
            - 0.00764 * np.sin(4 * theta_rad))


def hk_correction_factor(srgb):
    """
    Compute the Nayatani H-K brightness correction factor K_Br.

    K_Br > 1 means the color appears brighter than its luminance suggests.
    A larger K_Br means a bigger H-K effect.

    Returns: (K_Br, S_uv, theta_uv_deg, q_val)
    """
    xyz = srgb_to_xyz(srgb)
    u_prime, v_prime = xyz_to_upvp(xyz)

    # CIE 1976 UCS saturation
    du = u_prime - UN_PRIME
    dv = v_prime - VN_PRIME
    S_uv = 13 * np.sqrt(du ** 2 + dv ** 2)

    # Hue angle in u'v'
    theta = np.arctan2(dv, du)  # radians

    q_val = nayatani_q(theta)

    # Nayatani Method I
    if S_uv > 0:
        K_Br = 0.2717 * ((6.469 + 6.362 * S_uv ** 0.4495) /
                          (6.469 + S_uv ** 0.4495)) * (1 + 0.2 * q_val)
    else:
        K_Br = 1.0

    return K_Br, S_uv, np.degrees(theta) % 360, q_val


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


# ═══════════════════════════════════════════════════════════════════════════════
# ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════

print("=" * 110)
print("  HELMHOLTZ-KOHLRAUSCH EFFECT ANALYSIS")
print("=" * 110)

# Compute H-K for draft v2 (rel C @ 72%) accents
print(f"\n── H-K Correction for Draft v2 (L={DRAFT_L}, rel C=72%) ──\n")
print(f"  {'Color':<15s} {'H(ok)':>6s} {'Abs C':>7s} │ {'S_uv':>6s} {'H(uv)':>7s} {'q(θ)':>7s} {'K_Br':>6s} │ {'OKLCH L':>7s} {'Appar L':>7s} {'ΔL':>6s} │ {'Hex':<9s}")
print(f"  {'─'*15} {'─'*6} {'─'*7} │ {'─'*6} {'─'*7} {'─'*7} {'─'*6} │ {'─'*7} {'─'*7} {'─'*6} │ {'─'*9}")

hk_data = {}
for name, (oL, oC, H) in ACCENTS.items():
    cmax = max_chroma_srgb(DRAFT_L, H)
    C = REL_C_TARGET * cmax
    srgb = oklch_to_srgb(DRAFT_L, C, H)
    K_Br, S_uv, theta_deg, q_val = hk_correction_factor(srgb)

    # Apparent lightness = K_Br × L (in some L* scale)
    # For our purposes, the relative K_Br between colors is what matters
    apparent_L = K_Br * DRAFT_L
    delta_L = apparent_L - DRAFT_L

    hex_val = oklch_to_hex(DRAFT_L, C, H)
    hk_data[name] = (H, C, K_Br, S_uv, theta_deg, q_val, apparent_L, delta_L, hex_val)

    print(f"  {name:<15s} {H:6.1f} {C:7.4f} │ {S_uv:6.3f} {theta_deg:7.1f} {q_val:7.4f} {K_Br:6.3f} │ {DRAFT_L:7.3f} {apparent_L:7.3f} {delta_L:+6.3f} │ {hex_val}")

# Also compute for the original accents
print(f"\n── H-K Correction for ORIGINAL accents (varied L & C) ──\n")
print(f"  {'Color':<15s} {'H(ok)':>6s} {'Abs C':>7s} │ {'S_uv':>6s} {'H(uv)':>7s} {'q(θ)':>7s} {'K_Br':>6s} │ {'OKLCH L':>7s} {'Appar L':>7s} {'ΔL':>6s} │ {'Hex':<9s}")
print(f"  {'─'*15} {'─'*6} {'─'*7} │ {'─'*6} {'─'*7} {'─'*7} {'─'*6} │ {'─'*7} {'─'*7} {'─'*6} │ {'─'*9}")

for name, (oL, oC, H) in ACCENTS.items():
    srgb = oklch_to_srgb(oL, oC, H)
    K_Br, S_uv, theta_deg, q_val = hk_correction_factor(srgb)
    apparent_L = K_Br * oL
    delta_L = apparent_L - oL
    hex_val = oklch_to_hex(oL, oC, H)
    print(f"  {name:<15s} {H:6.1f} {oC:7.4f} │ {S_uv:6.3f} {theta_deg:7.1f} {q_val:7.4f} {K_Br:6.3f} │ {oL:7.3f} {apparent_L:7.3f} {delta_L:+6.3f} │ {hex_val}")


# ═══════════════════════════════════════════════════════════════════════════════
# PLOTTING
# ═══════════════════════════════════════════════════════════════════════════════

fig, axes = plt.subplots(2, 2, figsize=(16, 13))
fig.suptitle("Helmholtz-Kohlrausch Effect Analysis", fontsize=16, fontweight="bold", y=0.98)
fig.patch.set_facecolor("#1e1e1e")

for ax in axes.flat:
    ax.set_facecolor("#282c34")
    ax.tick_params(colors="white")
    ax.xaxis.label.set_color("white")
    ax.yaxis.label.set_color("white")
    ax.title.set_color("white")
    for spine in ax.spines.values():
        spine.set_color("#444")

# ── Panel 1: K_Br (H-K correction factor) as function of OKLCH hue ──
ax1 = axes[0, 0]

# Compute K_Br for a continuous hue sweep at constant L and C
hues_sweep = np.linspace(0, 360, 360)
kbr_sweep = []
for h in hues_sweep:
    cmax = max_chroma_srgb(DRAFT_L, h)
    c = REL_C_TARGET * cmax
    if c < 0.001:
        kbr_sweep.append(1.0)
        continue
    srgb = oklch_to_srgb(DRAFT_L, c, h)
    K_Br, _, _, _ = hk_correction_factor(srgb)
    kbr_sweep.append(K_Br)

ax1.plot(hues_sweep, kbr_sweep, color="#61afef", linewidth=2)
ax1.axhline(y=1.0, color="#555", linestyle="--", alpha=0.5)

# Mark our accents
for name, (H, C, K_Br, S_uv, theta_deg, q_val, app_L, dL, hex_val) in hk_data.items():
    ax1.plot(H, K_Br, "o", color=hex_val, markersize=12, markeredgecolor="white", markeredgewidth=1.5, zorder=5)
    ax1.annotate(f"{name}\nK={K_Br:.3f}", (H, K_Br), textcoords="offset points",
                 xytext=(0, 15), fontsize=7, color="white", ha="center",
                 bbox=dict(boxstyle="round,pad=0.2", facecolor="#333", alpha=0.8))

ax1.set_xlabel("OKLCH Hue (°)")
ax1.set_ylabel("K_Br (H-K correction factor)")
ax1.set_title("Nayatani H-K Factor by Hue\n(>1 = appears brighter than measured)")
ax1.set_xlim(0, 360)

# ── Panel 2: Bar chart of apparent lightness vs OKLCH lightness ──
ax2 = axes[0, 1]
names = list(hk_data.keys())
oklch_L_vals = [DRAFT_L] * len(names)
apparent_L_vals = [hk_data[n][6] for n in names]
bar_colors = [hk_data[n][8] for n in names]

x = np.arange(len(names))
w = 0.35
ax2.bar(x - w/2, oklch_L_vals, w, color=bar_colors, alpha=0.5, edgecolor="white", linewidth=0.5, label="OKLCH L (uniform)")
ax2.bar(x + w/2, apparent_L_vals, w, color=bar_colors, alpha=1.0, edgecolor="white", linewidth=0.5, label="Apparent L (with H-K)")

for i, name in enumerate(names):
    dL = hk_data[name][7]
    ax2.text(i + w/2, apparent_L_vals[i] + 0.005, f"{dL:+.3f}", ha="center", fontsize=8, color="white", fontweight="bold")

ax2.set_xticks(x)
ax2.set_xticklabels(names, rotation=30, ha="right", fontsize=9, color="white")
ax2.set_ylabel("Lightness")
ax2.set_title("OKLCH L vs Apparent L (H-K corrected)\n(shows which colors APPEAR lighter)")
ax2.legend(fontsize=9, facecolor="#333", labelcolor="white")

# ── Panel 3: Proposed H-K compensated L values ──
ax3 = axes[1, 0]

# To make all colors appear at the SAME apparent lightness, we need to
# adjust OKLCH L so that K_Br × L_adjusted = target_apparent_L
# Use the mean apparent L as target
mean_apparent_L = np.mean(apparent_L_vals)
print(f"\n── H-K COMPENSATION ──")
print(f"  Mean apparent L = {mean_apparent_L:.4f}")
print(f"  To equalize perceived brightness, adjust OKLCH L so that K_Br × L = {mean_apparent_L:.4f}\n")

print(f"  {'Color':<15s} {'K_Br':>6s} {'Orig L':>7s} {'Comp L':>7s} {'ΔL':>7s} │ {'Before hex':<9s} {'After hex':<9s}")
print(f"  {'─'*15} {'─'*6} {'─'*7} {'─'*7} {'─'*7} │ {'─'*9} {'─'*9}")

compensated_data = {}
for name in names:
    H_ok = ACCENTS[name][2]
    K_Br = hk_data[name][2]
    C_abs = hk_data[name][1]

    # L_compensated = mean_apparent_L / K_Br
    L_comp = mean_apparent_L / K_Br

    # Recompute C at new L to maintain rel chroma target
    cmax_new = max_chroma_srgb(L_comp, H_ok)
    C_new = REL_C_TARGET * cmax_new

    before_hex = hk_data[name][8]
    after_hex = oklch_to_hex(L_comp, C_new, H_ok)

    compensated_data[name] = (L_comp, C_new, H_ok, after_hex)
    dL = L_comp - DRAFT_L
    print(f"  {name:<15s} {K_Br:6.3f} {DRAFT_L:7.3f} {L_comp:7.3f} {dL:+7.3f} │ {before_hex:<9s} {after_hex:<9s}")

# Plot compensated vs uniform swatches
ax3.set_xlim(0, len(names))
ax3.set_ylim(0, 3.5)
ax3.set_title("H-K Compensated Colors\n(L adjusted so all APPEAR equally bright)")
ax3.set_xticks([])
ax3.set_yticks([])

for i, name in enumerate(names):
    # Uncompensated (rel C @ 72%, uniform L)
    hex_before = hk_data[name][8]
    ax3.add_patch(plt.Rectangle((i + 0.05, 2.2), 0.9, 0.95, facecolor=hex_before, edgecolor="white", linewidth=0.5))
    ax3.text(i + 0.5, 2.67, "BEFORE", ha="center", fontsize=7, color="white", fontweight="bold")

    # H-K compensated
    hex_after = compensated_data[name][3]
    ax3.add_patch(plt.Rectangle((i + 0.05, 1.0), 0.9, 0.95, facecolor=hex_after, edgecolor="white", linewidth=0.5))
    ax3.text(i + 0.5, 1.47, "H-K COMP", ha="center", fontsize=7, color="white", fontweight="bold")

    # Label
    ax3.text(i + 0.5, 0.5, name, ha="center", fontsize=8, color="white", rotation=30)

ax3.text(-0.3, 2.67, "Rel C=72%\n(uniform L)", fontsize=8, color="#aaa", va="center", ha="right")
ax3.text(-0.3, 1.47, "H-K\ncompensated", fontsize=8, color="#aaa", va="center", ha="right")

# ── Panel 4: q(θ) function showing hue-dependent sensitivity ──
ax4 = axes[1, 1]
theta_sweep = np.linspace(0, 2 * np.pi, 360)
q_sweep = [nayatani_q(t) for t in theta_sweep]
theta_deg_sweep = np.degrees(theta_sweep)

ax4.plot(theta_deg_sweep, q_sweep, color="#98c379", linewidth=2)
ax4.axhline(y=0, color="#555", linestyle="--", alpha=0.5)

# Mark our accents' u'v' hue angles
for name in names:
    theta_uv = hk_data[name][4]
    q_val = hk_data[name][5]
    hex_val = hk_data[name][8]
    ax4.plot(theta_uv, q_val, "o", color=hex_val, markersize=10, markeredgecolor="white", markeredgewidth=1.5, zorder=5)

ax4.set_xlabel("CIE u'v' Hue Angle (°)")
ax4.set_ylabel("q(θ)")
ax4.set_title("Nayatani q(θ): Hue-Dependent H-K Sensitivity\n(>0 = stronger H-K boost; <0 = weaker)")
ax4.set_xlim(0, 360)

plt.tight_layout(rect=[0, 0, 1, 0.96])
outdir = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(outdir, exist_ok=True)
outpath = os.path.join(outdir, "hk_analysis.png")
plt.savefig(outpath, dpi=180, facecolor=fig.get_facecolor())
plt.close()
print(f"\n✓ Saved: {outpath}")
