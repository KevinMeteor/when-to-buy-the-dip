from __future__ import annotations

import matplotlib.pyplot as plt


# 單圖、比較圖：STANDARD
# heatmap、多線圖：WIDE
# bar / summary 圖：COMPACT

# ----------------------------
# Global figure size presets
# ----------------------------
FIGSIZE_STANDARD = (8, 5)
FIGSIZE_WIDE = (9, 5)
FIGSIZE_COMPACT = (7, 4.5)

# ----------------------------
# Save settings
# ----------------------------
SAVEFIG_DPI = 150

# ----------------------------
# Font / layout settings
# ----------------------------
TITLE_SIZE = 13
LABEL_SIZE = 11
TICK_SIZE = 10
LEGEND_SIZE = 10


def apply_plot_style() -> None:
    """
    Apply consistent matplotlib style across the project.
    """
    plt.rcParams["axes.titlesize"] = TITLE_SIZE
    plt.rcParams["axes.labelsize"] = LABEL_SIZE
    plt.rcParams["xtick.labelsize"] = TICK_SIZE
    plt.rcParams["ytick.labelsize"] = TICK_SIZE
    plt.rcParams["legend.fontsize"] = LEGEND_SIZE
    plt.rcParams["figure.dpi"] = 100
    plt.rcParams["savefig.dpi"] = SAVEFIG_DPI


def finalize_figure(fig, save_path=None):
    """
    Apply tight layout and optionally save the figure.
    """
    fig.tight_layout()

    if save_path is not None:
        from pathlib import Path

        save_path = Path(save_path)
        save_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, dpi=SAVEFIG_DPI, bbox_inches="tight")
