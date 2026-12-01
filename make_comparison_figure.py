#!/usr/bin/env python3
"""Plot mean F1 and high-drop recall from the manuscript's screening table."""
from pathlib import Path
import re

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parent
INK = "#1E293B"
MUTED = "#64748B"
PANEL_BG = "#F8FAFC"
SPINE = "#94A3B8"
GRID = "#E2E8F0"

BLUE = "#2B5C8F"
BLUE_STEM = "#C6D8EC"
CORAL = "#C8522E"
CORAL_STEM = "#F0CFC3"
SLATE = "#475569"
SLATE_STEM = "#DCE2EA"
BASE = "#64748B"
BASE_STEM = "#E2E8F0"

KNN = "Weighted KNN"
ISOTONIC = "Dose-only isotonic regression"
BASELINE = "Prevalence baseline"

STYLE = {
    KNN: dict(color=BLUE, stem=BLUE_STEM, mfc=BLUE, marker="o", ms=5.6, lw=1.25, bold=True),
    ISOTONIC: dict(color=CORAL, stem=CORAL_STEM, mfc=CORAL, marker="D", ms=5.1, lw=1.15, bold=True),
    BASELINE: dict(color=BASE, stem=BASE_STEM, mfc="white", marker="s", ms=4.5, lw=1.0, bold=False),
}
DEFAULT_STYLE = dict(color=SLATE, stem=SLATE_STEM, mfc=SLATE, marker="o", ms=4.3, lw=1.0, bold=False)


def table_scores():
    tex = (ROOT / "main.tex").read_text()
    table = tex.split(r"\label{tab:balanced}", 1)[1].split(r"\bottomrule", 1)[0]
    header, rows = table.split(r"\midrule", 1)
    if "Mean F1" not in header or "drop $>1$ pp" not in header:
        raise ValueError("Check the screening-table columns before rendering.")
    scores = []
    for row in rows.splitlines():
        if "&" not in row:
            continue
        name, f1_sd, _, _, _, high_recall, _ = row.split("&")
        mean, sd = map(float, re.findall(r"\d+\.\d+", f1_sd))
        recall = float(re.search(r"\d+\.\d+", high_recall).group())
        scores.append((name.strip(), mean, sd, recall))
    if len(scores) != 12 or {KNN, ISOTONIC} - {row[0] for row in scores}:
        raise ValueError("Expected the twelve estimators in Table 3.")
    return sorted(scores, key=lambda item: -item[1])


def draw_comparison():
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica", "Helvetica Neue", "Arial"],
        "mathtext.fontset": "stixsans",
        "pdf.fonttype": 42,
    })
    scores = table_scores()
    n = len(scores)

    fig = plt.figure(figsize=(6.5, 3.05))
    lefts = (0.312, 0.678)
    bottom, height, width = 0.165, 0.685, 0.298
    axes = [fig.add_axes([x, bottom, width, height]) for x in lefts]

    panels = [
        ("(a)  Overall screening", r"Mean F1 ($\pm$ within-pair SD)",
         (0.45, 0.935), [0.5, 0.6, 0.7, 0.8, 0.9]),
        ("(b)  Large accuracy losses", "Recall for >1 pp accuracy drop",
         (0.58, 0.935), [0.6, 0.7, 0.8, 0.9]),
    ]

    for idx, (ax, (title, xlabel, limits, ticks)) in enumerate(zip(axes, panels)):
        ax.set_facecolor(PANEL_BG)
        ax.set(xlim=limits, ylim=(n - 0.55, -0.55), yticks=[])
        ax.set_xticks(ticks, [f"{v:.1f}" if idx == 0 else f"{v:.0%}" for v in ticks])
        ax.tick_params(axis="x", labelsize=7.6, colors=INK, length=2.8, width=0.65, pad=3)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("bottom", "left"):
            ax.spines[side].set_color(SPINE)
            ax.spines[side].set_linewidth(0.7)
        ax.grid(axis="x", color=GRID, lw=0.65, ls="--", zorder=0)
        ax.set_title(title, loc="left", fontsize=8.9, fontweight="bold", color=INK, pad=8)
        ax.set_xlabel(xlabel, fontsize=7.9, color=MUTED, labelpad=4)

    halo = dict(facecolor=PANEL_BG, edgecolor="none", pad=0.7)

    for i, (name, mean, sd, recall) in enumerate(scores):
        st = STYLE.get(name, DEFAULT_STYLE)
        center = bottom + height * (1.0 - (i + 0.5) / n)
        fig.text(
            0.006, center, name, va="center", ha="left", fontsize=8.0,
            color=st["color"] if name in (KNN, ISOTONIC) else INK,
            weight="bold" if st["bold"] else "normal",
        )

        # Horizontal lollipop stems anchored to left spine
        axes[0].plot([0.45, mean], [i, i], color=st["stem"], lw=1.6, zorder=1, solid_capstyle="butt")
        axes[1].plot([0.58, recall], [i, i], color=st["stem"], lw=1.6, zorder=1, solid_capstyle="butt")

        axes[0].errorbar(
            mean, i, xerr=sd, fmt=st["marker"], color=st["color"],
            mfc=st["mfc"], mec=st["color"], mew=0.85, ecolor=st["color"],
            lw=st["lw"], markersize=st["ms"], capsize=2.0, capthick=0.75, zorder=3,
        )
        axes[1].plot(
            recall, i, marker=st["marker"], markersize=st["ms"],
            color=st["color"], mfc=st["mfc"], mec=st["color"], mew=0.85,
            linestyle="none", zorder=3,
        )

        if name == KNN:
            axes[0].annotate(
                f"{mean:.4f}", (mean + sd, i), xytext=(4.5, 0),
                textcoords="offset points", va="center", ha="left",
                color=st["color"], weight="bold", fontsize=7.3, bbox=halo, zorder=4,
            )
            axes[1].annotate(
                f"{recall:.1%}", (recall, i), xytext=(5.5, 0),
                textcoords="offset points", va="center", ha="left",
                color=st["color"], weight="bold", fontsize=7.3, bbox=halo, zorder=4,
            )
        elif name == ISOTONIC:
            axes[0].annotate(
                f"{mean:.4f}", (mean - sd, i), xytext=(-4.5, 0),
                textcoords="offset points", va="center", ha="right",
                color=st["color"], weight="bold", fontsize=7.3, bbox=halo, zorder=4,
            )
            axes[1].annotate(
                f"{recall:.1%}", (recall, i), xytext=(5.5, 0),
                textcoords="offset points", va="center", ha="left",
                color=st["color"], weight="bold", fontsize=7.3, bbox=halo, zorder=4,
            )

    # Compact legend at top-right aligned with panel headers
    handles = [
        Line2D([0], [0], marker="o", color="none", mfc=BLUE, mec=BLUE, ms=5.0, label="Top F1 (KNN)"),
        Line2D([0], [0], marker="o", color="none", mfc=SLATE, mec=SLATE, ms=4.3, label="Context-aware"),
        Line2D([0], [0], marker="D", color="none", mfc=CORAL, mec=CORAL, ms=4.6, label="Dose-only"),
        Line2D([0], [0], marker="s", color="none", mfc="white", mec=BASE, ms=4.2, label="Prevalence"),
    ]
    fig.legend(
        handles=handles, loc="upper left", bbox_to_anchor=(0.002, 0.99),
        ncol=2, frameon=False, fontsize=7.0, handletextpad=0.35, columnspacing=0.9,
        labelcolor=MUTED,
    )

    out = ROOT / "figures"
    fig.savefig(out / "model-comparison.pdf")
    fig.savefig(out / "model_comparison.png", dpi=250)
    plt.close(fig)


if __name__ == "__main__":
    draw_comparison()
