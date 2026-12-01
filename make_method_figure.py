#!/usr/bin/env python3
"""Draw a high-level NeurIPS-style schematic of perturbation calibration and screening."""
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle
import numpy as np

OUT = Path(__file__).resolve().parent / "figures"

INK = "#1E293B"
MUTED = "#64748B"
BORDER = "#CBD5E1"
ARROW = "#475569"

BLUE = "#2B5C8F"
BLUE_BG = "#F4F7FB"
BLUE_BD = "#C9D8EA"

TEAL = "#1F6E6C"
TEAL_BG = "#F3F8F8"
TEAL_BD = "#C3DCDC"

CORAL = "#C8522E"
SAFE_BG = "#E6F0EC"
SAFE_BD = "#4E8D7C"
FLAG_BG = "#FAE8E0"
FLAG_BD = "#C8522E"


def draw_workflow():
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica", "Helvetica Neue", "Arial"],
        "mathtext.fontset": "stixsans",
        "pdf.fonttype": 42,
    })

    width, height = 480, 158
    fig = plt.figure(figsize=(width / 72, height / 72))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, width), ylim=(0, height))
    ax.set_axis_off()

    def txt(x, y, s, size=8.0, color=INK, bold=False, ha="center", va="center"):
        ax.text(x, y, s, fontsize=size, color=color,
                weight="bold" if bold else "normal", ha=ha, va=va)

    def card(x, y, w, h, fill="white", edge=BORDER, lw=0.8, r=4.0):
        ax.add_patch(FancyBboxPatch(
            (x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
            facecolor=fill, edgecolor=edge, linewidth=lw,
        ))

    def arrow(p0, p1, color=ARROW, lw=0.95, dashed=False, rad=0.0):
        ax.add_patch(FancyArrowPatch(
            p0, p1,
            arrowstyle="-|>",
            mutation_scale=8.0,
            lw=lw,
            color=color,
            linestyle="--" if dashed else "-",
            connectionstyle=f"arc3,rad={rad}",
            shrinkA=0, shrinkB=0,
        ))

    # =========================================================================
    # Stage (a): Perturbation Calibration (left panel)
    # =========================================================================
    card(2, 6, 148, 146, fill=BLUE_BG, edge=BLUE_BD, lw=0.85, r=6.0)
    txt(11, 141, "(a) Perturbation Calibration", size=8.5, color=BLUE, bold=True, ha="left")

    # Computation graph mini-card: reference vs perturbed kernel
    card(11, 83, 130, 46, fill="white", edge=BLUE_BD, lw=0.75, r=4.0)
    # Top row: Reference kernel K
    for cx in (24, 128):
        ax.add_patch(Circle((cx, 116), 3.5, facecolor="#E2E8F0", edgecolor=ARROW, lw=0.65))
    card(52, 108, 48, 16, fill="#EDF3FA", edge=BLUE, lw=0.8, r=2.5)
    txt(76, 116, r"$K$", size=8.0, color=BLUE, bold=True)
    arrow((28, 116), (51, 116), color=ARROW, lw=0.75)
    arrow((101, 116), (123.5, 116), color=ARROW, lw=0.75)

    # Bottom row: Perturbed kernel K + delta
    for cx in (24, 128):
        ax.add_patch(Circle((cx, 94), 3.5, facecolor="#E2E8F0", edgecolor=ARROW, lw=0.65))
    card(52, 86, 48, 16, fill="#FDECE6", edge=CORAL, lw=0.8, r=2.5)
    txt(76, 94, r"$K + \delta$", size=7.8, color=CORAL, bold=True)
    arrow((28, 94), (51, 94), color=ARROW, lw=0.75)
    arrow((101, 94), (123.5, 94), color=ARROW, lw=0.75)

    arrow((76, 82), (76, 71), color=BLUE, lw=0.95)

    # Mini monotonic risk-curve card: Risk Estimator
    card(11, 14, 130, 56, fill="white", edge=BLUE, lw=0.85, r=4.0)
    txt(76, 61, "Fit Risk Estimator", size=7.8, color=BLUE, bold=True)
    ox, oy, pw, ph = 30, 24, 94, 26
    ax.plot([ox, ox, ox + pw], [oy + ph, oy, oy], color=ARROW, lw=0.7)
    xs = np.linspace(0, 1, 50)
    y_chg = 1.0 / (1.0 + np.exp(-7.5 * (xs - 0.42)))
    y_flp = 0.65 / (1.0 + np.exp(-7.0 * (xs - 0.56)))
    ax.plot(ox + xs * pw, oy + y_chg * (ph - 2), color=BLUE, lw=1.25)
    ax.plot(ox + xs * pw, oy + y_flp * (ph - 2), color=CORAL, lw=1.1, linestyle="--")
    txt(ox + pw / 2, oy - 5.5, "Dose", size=6.6, color=MUTED)
    txt(ox - 9, oy + ph / 2, "Risk", size=6.6, color=MUTED)

    # =========================================================================
    # Stage (b): Replacement Inference (middle panel)
    # =========================================================================
    card(168, 6, 148, 146, fill=TEAL_BG, edge=TEAL_BD, lw=0.85, r=6.0)
    txt(177, 141, "(b) Replacement Inference", size=8.5, color=TEAL, bold=True, ha="left")

    # Top mini-card: Reference vs Optimized kernel tensors -> Delta + Context
    card(177, 83, 130, 46, fill="white", edge=TEAL_BD, lw=0.75, r=4.0)
    # Two clean side-by-side / staggered tensor cards with non-overlapping labels
    card(182, 102, 22, 20, fill="#EDF3FA", edge=BLUE, lw=0.75, r=2.0)
    txt(193, 112, r"$Y_{\mathrm{ref}}$", size=7.4, color=BLUE, bold=True)
    card(194, 88, 22, 20, fill="#E8F4F3", edge=TEAL, lw=0.75, r=2.0)
    txt(205, 98, r"$Y_{\mathrm{opt}}$", size=7.4, color=TEAL, bold=True)

    arrow((219, 106), (231, 106), color=ARROW, lw=0.8)

    # Discrepancy + Context pills
    card(233, 107, 68, 15, fill="#F8FAFC", edge=BORDER, lw=0.65, r=2.5)
    txt(267, 114.5, r"$\Delta_{\max} = \|Y_{\mathrm{opt}}-Y_{\mathrm{ref}}\|_\infty$",
        size=6.2, color=INK)
    for px, lbl in [(233, "Task"), (256.5, "Dtype"), (280, "Role")]:
        card(px, 89, 21, 13, fill="#F1F5F9", edge=BORDER, lw=0.6, r=2.5)
        txt(px + 10.5, 95.5, lbl, size=6.1, color=MUTED)

    arrow((242, 82), (242, 71), color=TEAL, lw=0.95)

    # Bottom mini-card: Frozen Estimator
    card(177, 14, 130, 56, fill="white", edge=TEAL, lw=0.85, r=4.0)
    txt(242, 61, "Frozen Estimator", size=7.8, color=TEAL, bold=True)
    ox2, oy2, pw2, ph2 = 196, 24, 94, 26
    ax.plot([ox2, ox2, ox2 + pw2], [oy2 + ph2, oy2, oy2], color=ARROW, lw=0.7)
    ax.plot(ox2 + xs * pw2, oy2 + y_chg * (ph2 - 2), color=BLUE, lw=1.1, alpha=0.45)
    ax.plot(ox2 + xs * pw2, oy2 + y_flp * (ph2 - 2), color=CORAL, lw=1.0, ls="--", alpha=0.45)
    xq = 0.62
    yq1 = 1.0 / (1.0 + np.exp(-7.5 * (xq - 0.42)))
    yq2 = 0.65 / (1.0 + np.exp(-7.0 * (xq - 0.56)))
    ax.plot([ox2 + xq * pw2, ox2 + xq * pw2], [oy2, oy2 + yq1 * (ph2 - 2)],
            color=ARROW, lw=0.7, ls=":")
    ax.plot(ox2 + xq * pw2, oy2 + yq1 * (ph2 - 2), marker="o", ms=3.5, color=BLUE)
    ax.plot(ox2 + xq * pw2, oy2 + yq2 * (ph2 - 2), marker="o", ms=3.5, color=CORAL)
    txt(ox2 + pw2 / 2, oy2 - 5.5, r"$\Delta_{\max}$", size=6.7, color=MUTED)
    txt(ox2 - 10, oy2 + ph2 / 2, r"$\hat{p}$", size=7.2, color=MUTED)

    # =========================================================================
    # Stage (c): Budget Decision (right panel)
    # =========================================================================
    card(334, 6, 144, 146, fill="#FAFAFA", edge=BORDER, lw=0.85, r=6.0)
    txt(343, 141, "(c) Budget Screening", size=8.5, color=INK, bold=True, ha="left")

    # 2D risk-budget plane
    px0, py0, pw3, ph3 = 363, 28, 102, 96
    bx, by = 46, 42  # budget cutoffs inside [0, pw3] x [0, ph3]

    # Outer Flag region (L-shape)
    flag_poly = Polygon([
        (px0, py0 + by), (px0 + bx, py0 + by), (px0 + bx, py0),
        (px0 + pw3, py0), (px0 + pw3, py0 + ph3), (px0, py0 + ph3),
    ], closed=True, facecolor=FLAG_BG, edgecolor="none")
    ax.add_patch(flag_poly)

    # Safe Accept region (bottom-left box)
    ax.add_patch(Rectangle((px0, py0), bx, by, facecolor=SAFE_BG, edgecolor="none"))

    # Dashed budget lines
    ax.plot([px0 + bx, px0 + bx], [py0, py0 + ph3], color=CORAL, lw=0.95, ls="--")
    ax.plot([px0, px0 + pw3], [py0 + by, py0 + by], color=CORAL, lw=0.95, ls="--")

    # Axes
    ax.plot([px0, px0, px0 + pw3], [py0 + ph3, py0, py0], color=INK, lw=0.8)

    # Region labels
    txt(px0 + bx / 2, py0 + by / 2, "Accept", size=8.0, color=SAFE_BD, bold=True)
    txt(px0 + bx + (pw3 - bx) / 2, py0 + by + (ph3 - by) / 2, "Flag",
        size=8.4, color=FLAG_BD, bold=True)

    # Sample points
    ax.plot(px0 + 19, py0 + 28, marker="o", ms=3.8, color=SAFE_BD)
    ax.plot(px0 + 76, py0 + 29, marker="x", ms=4.2, mew=1.1, color=FLAG_BD)
    ax.plot(px0 + 30, py0 + 70, marker="x", ms=4.2, mew=1.1, color=FLAG_BD)

    # Axis and cutoff labels
    txt(px0 + bx, py0 - 7, r"$b_{\mathrm{change}}$", size=7.2, color=CORAL, bold=True)
    txt(px0 + pw3 - 2, py0 - 7, r"$\hat{p}_{\mathrm{change}}$", size=7.2, color=INK, ha="right")
    txt(px0 - 4, py0 + by, r"$b_{\mathrm{flip}}$", size=7.2, color=CORAL, bold=True, ha="right")
    txt(px0 - 4, py0 + ph3 - 2, r"$\hat{p}_{\mathrm{flip}}$", size=7.2, color=INK, ha="right", va="top")

    # Inter-stage arrows drawn on top with clean white label pills
    pill = dict(facecolor="white", edgecolor="none", pad=1.2)
    arrow((142, 42), (176, 42), color=BLUE, lw=1.05, dashed=True)
    ax.text(159, 50.5, "Freeze", fontsize=6.8, color=BLUE, weight="bold",
            ha="center", va="center", bbox=pill, zorder=5)

    arrow((308, 42), (344, 42), color=TEAL, lw=1.05)
    ax.text(325, 51.5, r"$\hat{p}_{\mathrm{chg}},\,\hat{p}_{\mathrm{flip}}$", fontsize=6.7,
            color=INK, ha="center", va="center", bbox=pill, zorder=5)

    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / "method-overview.pdf")
    fig.savefig(OUT / "method-overview.png", dpi=250)
    plt.close(fig)


if __name__ == "__main__":
    draw_workflow()
