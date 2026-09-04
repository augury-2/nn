"""Generates Figure 1, the visibility-capability theoretical model."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

FONT = {"fontname": "DejaVu Serif"}

fig, ax = plt.subplots(figsize=(7.2, 4.0), dpi=300)
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")


def box(x, y, w, h, text, fill="#ffffff", bold=False):
    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.06,rounding_size=0.10",
            linewidth=1.1, edgecolor="#222222", facecolor=fill,
        )
    )
    ax.text(
        x + w / 2, y + h / 2, text,
        ha="center", va="center", fontsize=8.4,
        fontweight="bold" if bold else "normal", **FONT,
    )


def arrow(x1, y1, x2, y2, dashed=False, rad=0.0):
    ax.add_patch(
        FancyArrowPatch(
            (x1, y1), (x2, y2), arrowstyle="-|>",
            connectionstyle=f"arc3,rad={rad}",
            mutation_scale=11, linewidth=1.1, color="#222222",
            linestyle="--" if dashed else "-",
            shrinkA=1, shrinkB=1,
        )
    )


# Compliance path
box(0.20, 4.30, 2.45, 0.95, "Sustainability\nvisibility", fill="#e8eff7", bold=True)
box(3.60, 4.30, 2.55, 0.95, "Performance pressure\nand managerial attention", fill="#f5f8fc")
box(7.05, 4.30, 2.75, 0.95, "Observable compliance\nand reporting", fill="#e8eff7")
arrow(2.70, 4.78, 3.55, 4.78)
arrow(6.20, 4.78, 7.00, 4.78)

# Capability path
box(0.20, 1.60, 2.45, 0.95, "Buyer capability\nsupport", fill="#e6f4ec", bold=True)
box(3.60, 1.60, 2.55, 0.95, "Feasibility and\ncapability formation", fill="#f3fbf6")
box(7.05, 1.60, 2.75, 0.95, "Substantive sustainability\ntransformation", fill="#e6f4ec")
arrow(2.70, 2.08, 3.55, 2.08)
arrow(6.20, 2.08, 7.00, 2.08)

# Interaction term
arrow(1.42, 4.25, 3.90, 2.60, dashed=True, rad=-0.18)
ax.text(1.15, 3.30, "visibility x capability support",
        ha="left", va="center", fontsize=8.0, style="italic",
        bbox=dict(boxstyle="square,pad=0.18", facecolor="white",
                  edgecolor="none"), **FONT)

# Boundary conditions
box(3.55, 0.20, 2.65, 0.70,
    "Supplier resource scarcity\nRelational trust", fill="#fdf4e8")
arrow(4.88, 0.95, 4.88, 1.55, dashed=True)
ax.add_patch(FancyArrowPatch((6.25, 0.55), (8.42, 0.55), arrowstyle="-",
                             linewidth=1.0, linestyle="--", color="#222222"))
arrow(8.42, 0.55, 8.42, 1.55, dashed=True)

ax.text(0.20, 5.62, "Compliance path", fontsize=8.6, style="italic", **FONT)
ax.text(0.20, 2.90, "Capability path", fontsize=8.6, style="italic", **FONT)

fig.tight_layout(pad=0.2)
fig.savefig("/projects/sandbox/ft50_scan/figure1_model.png",
            bbox_inches="tight", facecolor="white")
print("figure written")
