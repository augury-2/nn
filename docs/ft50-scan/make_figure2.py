"""Generates Figure 2, the field experiment procedure and measurement timeline."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

FONT = {"fontname": "DejaVu Serif"}

fig, ax = plt.subplots(figsize=(7.2, 3.2), dpi=300)
ax.set_xlim(0, 10)
ax.set_ylim(0, 4.4)
ax.axis("off")

# timeline spine
ax.add_patch(FancyArrowPatch((0.35, 1.55), (9.75, 1.55), arrowstyle="-|>",
                             mutation_scale=13, linewidth=1.3, color="#222222"))

stages = [
    (0.75, "Week 0", "Baseline audit\nand survey", "#e8eff7"),
    (2.65, "Week 1", "Stratified\nrandomisation", "#fdf4e8"),
    (4.55, "Weeks 2-6", "Treatment\ndelivery", "#e6f4ec"),
    (6.45, "Week 14", "Midline\nmeasurement", "#e8eff7"),
    (8.60, "Week 26", "Endline audit\nand verification", "#e8eff7"),
]

for x, wk, label, fill in stages:
    ax.plot([x], [1.55], marker="o", markersize=7, color="#222222", zorder=3)
    ax.add_patch(FancyBboxPatch((x - 0.72, 2.15), 1.44, 0.95,
                                boxstyle="round,pad=0.06,rounding_size=0.10",
                                linewidth=1.0, edgecolor="#222222",
                                facecolor=fill))
    ax.text(x, 2.62, label, ha="center", va="center", fontsize=8.2, **FONT)
    ax.text(x, 1.15, wk, ha="center", va="center", fontsize=8.2,
            style="italic", **FONT)
    ax.add_patch(FancyArrowPatch((x, 2.10), (x, 1.70), arrowstyle="-|>",
                                 mutation_scale=9, linewidth=0.9,
                                 color="#555555"))

# measurement families beneath
notes = [
    (0.75, "Pre-treatment\ncovariates"),
    (2.65, "Four cells,\n1:1:1:1"),
    (4.55, "Visibility script,\nsupport package"),
    (6.45, "Administrative\ncompliance"),
    (8.60, "Behavioural adoption\nand capability investment"),
]
for x, txt in notes:
    ax.text(x, 0.45, txt, ha="center", va="center", fontsize=7.6,
            style="italic", color="#333333", **FONT)

ax.text(0.35, 3.85, "Phase 2 field experiment, procedure and measurement points",
        fontsize=8.8, style="italic", **FONT)
ax.text(0.35, 3.45,
        "Phase 1 supplier interviews precede Week 0 and inform the "
        "manipulation and outcome design",
        fontsize=7.8, color="#333333", **FONT)

fig.tight_layout(pad=0.2)
fig.savefig("/projects/sandbox/ft50_scan/figure2_procedure.png",
            bbox_inches="tight", facecolor="white")
print("figure 2 written")
