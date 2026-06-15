from pathlib import Path
import matplotlib.pyplot as plt

# ===== output path =====
output_dir = Path("reports/figures/github_final")
output_dir.mkdir(parents=True, exist_ok=True)

output_path = output_dir / "research_framework.png"

# ===== workflow =====
steps = [
    "Rolling High",
    "Event Detection",
    "Forward Return Analysis",
    "Recovery Analysis",
    "Empirical Regimes",
    "Scoring System",
    "Recommendation System",
    "Strategy Evaluation",
]

# ===== figure =====
fig, ax = plt.subplots(figsize=(8, 8))

# transparent background
fig.patch.set_alpha(0)
ax.set_facecolor("none")

ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.axis("off")

# position
x = 0.5
y0 = 0.93
dy = 0.12

# colors
box_color = "#EAF2FF"      # light blue
edge_color = "#4A76C9"
arrow_color = "#4A76C9"

for i, step in enumerate(steps):

    y = y0 - i * dy

    # node
    ax.text(
        x,
        y,
        step,
        ha="center",
        va="center",
        fontsize=20,
        fontweight="bold",
        color="#1A1A1A",
        bbox=dict(
            boxstyle="round,pad=0.45",
            facecolor=box_color,
            edgecolor=edge_color,
            linewidth=2,
        ),
    )

    # arrow
    if i < len(steps) - 1:
        ax.annotate(
            "",
            xy=(x, y - 0.1),
            xytext=(x, y - 0.035),
            arrowprops=dict(
                arrowstyle="-|>",
                lw=3,
                color=arrow_color,
                shrinkA=5,
                shrinkB=5,
            ),
        )

# save
plt.tight_layout()

plt.savefig(
    output_path,
    dpi=300,
    transparent=True,
    bbox_inches="tight",
    # pad_inches=0.02,
)

plt.close()

print(f"Saved to: {output_path}")