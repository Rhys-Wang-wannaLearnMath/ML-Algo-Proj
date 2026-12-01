#!/usr/bin/env python3
"""Draw the budget sensitivity heatmap from the 21 plotted budget pairs."""
import csv
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import Rectangle
import numpy as np

OUT = Path(__file__).resolve().parent / "figures"
INK = "#1E293B"
MUTED = "#64748B"
RULE = "#94A3B8"
ZERO = "#EEF1F5"


def read_scores():
    with (OUT / "budget-pair-f1.csv").open(newline="") as source:
        header, *rows = csv.reader(source)
    if header[:2] != ["output_change_budget_pct", "negative_flip_budget_pct"]:
        raise ValueError("Expected the two budget columns to be in percent.")
    pairs = [(float(row[0]), float(row[1])) for row in rows]
    levels = sorted({c for c, _ in pairs})
    if pairs != [(c, f) for c in levels for f in levels if f <= c]:
        raise ValueError("Expected budget pairs in increasing output-change and negative-flip order.")
    names = header[2:]
    scores = np.asarray([row[2:] for row in rows], dtype=float).T
    if scores.shape != (12, 21) or len(set(names)) != 12:
        raise ValueError("Expected twelve estimators and twenty-one budget pairs.")
    order = np.argsort(-np.round(scores.mean(axis=1), 4), kind="stable")
    return [names[i] for i in order], scores[order], pairs


def draw():
    names, scores, pairs = read_scores()
    positive = scores[scores != 0]
    scale = Normalize(0.70, 0.90)
    if positive.min() < scale.vmin or positive.max() > scale.vmax:
        raise ValueError("Positive scores extend beyond the displayed color scale.")

    # Refined NeurIPS-style monotonic cool-blue colormap harmonizing with Figures 2-3.
    colors = LinearSegmentedColormap.from_list(
        "neurips_blue",
        ["#F2F6FA", "#D3E3F2", "#9CC2E5", "#5B95C9", "#2B5C8F", "#15365C"],
    )

    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica", "Helvetica Neue", "Arial"],
        "mathtext.fontset": "stixsans",
        "pdf.fonttype": 42,
    })

    width, height = 472, 196
    fig = plt.figure(figsize=(width / 72, height / 72))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, width), ylim=(height, 0))
    ax.set_axis_off()

    def label(x, y, value, size=7.9, bold=False, color=INK, align="left"):
        ax.text(x, y, value, ha=align, va="center", fontsize=size,
                color=color, weight="bold" if bold else "normal")

    left, right, top = 140, 420, 34
    row_h, gap = 11.4, 2.8
    groups = sorted({c for c, _ in pairs})
    col_w = (right - left - gap * (len(groups) - 1)) / len(pairs)
    x = left
    highest = scores.max(axis=0)
    if not np.all((scores == highest).sum(axis=0) == 1):
        raise ValueError("A budget pair has tied leaders; revise the figure caption.")

    label(2, 7.5, "Output-change budget (%)", 8.0, bold=True)
    label(2, 23.0, "Negative-flip budget (%)", 7.8, color=MUTED)

    for change in groups:
        columns = [j for j, (c, _) in enumerate(pairs) if c == change]
        group_end = x + len(columns) * col_w
        label((x + group_end) / 2, 7.5, f"{change:g}", 8.2, bold=True, align="center")
        ax.plot([x + 0.4, group_end - 0.4], [14.8, 14.8], color=RULE, lw=0.65)
        for j in columns:
            center = x + col_w / 2
            label(center, 23.0, f"{pairs[j][1]:g}", 7.0, color=MUTED, align="center")
            for i, value in enumerate(scores[:, j]):
                y = top + i * row_h
                face = ZERO if value == 0 else colors(scale(value))
                ax.add_patch(Rectangle(
                    (x, y), col_w, row_h, facecolor=face,
                    edgecolor="white", linewidth=0.6,
                ))
                if value == 0:
                    ax.plot([center - 1.9, center + 1.9],
                            [y + row_h / 2 + 1.8, y + row_h / 2 - 1.8],
                            color=MUTED, lw=0.65)
                elif value == highest[j]:
                    ax.plot(center, y + row_h / 2, marker="D", ms=4.1,
                            mfc="white", mec="#0F172A", mew=0.72, linestyle="none")
            x += col_w
        x += gap

    for i, name in enumerate(names):
        label(2, top + (i + 0.5) * row_h, name, 7.8,
              bold=(name == "Weighted KNN"), color=INK)

    # Vertical colorbar on the right matching the heatmap height
    cb_x, cb_w = 435, 7.5
    cb_h = 12 * row_h
    bands = 96
    for i in range(bands):
        yb = top + cb_h * (1.0 - (i + 1) / bands)
        ax.add_patch(Rectangle((cb_x, yb), cb_w, cb_h / bands + 0.08,
                               facecolor=colors(i / (bands - 1)), lw=0))
    ax.add_patch(Rectangle((cb_x, top), cb_w, cb_h,
                           facecolor="none", edgecolor=RULE, lw=0.6))
    label(cb_x + cb_w / 2, 22.5, "Mean F1", 7.6, bold=True, color=INK, align="center")
    for val in np.linspace(scale.vmin, scale.vmax, 5):
        yy = top + cb_h * (1.0 - scale(val))
        ax.plot([cb_x + cb_w, cb_x + cb_w + 2.2], [yy, yy], color=RULE, lw=0.6)
        label(cb_x + cb_w + 4.2, yy, f"{val:.2f}", 7.0, color=MUTED, align="left")

    # Clean compact legend underneath the heatmap
    leg_y = top + cb_h + 13.5
    ax.plot(left + 4, leg_y, marker="D", ms=4.4, mfc="white", mec="#0F172A", mew=0.75)
    label(left + 12, leg_y, "Highest mean F1 in column", 7.6, color=INK)

    zx = left + 148
    ax.add_patch(Rectangle((zx, leg_y - 3.6), 9.5, 7.2, facecolor=ZERO, edgecolor="#CBD5E1", lw=0.5))
    ax.plot([zx + 2.8, zx + 6.7], [leg_y + 2.0, leg_y - 2.0], color=MUTED, lw=0.7)
    label(zx + 13.5, leg_y, "F1 = 0", 7.6, color=INK)

    fig.savefig(OUT / "budget-sensitivity.pdf")
    fig.savefig(OUT / "budget_sensitivity.png", dpi=250)
    plt.close(fig)


if __name__ == "__main__":
    draw()
