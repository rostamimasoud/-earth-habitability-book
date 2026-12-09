#!/usr/bin/env python3
"""Draw the marginal seas figure for the ocean chapter.

The figure carries the headline of the companion study in the form of a
mechanism rather than a map. A marginal sea is pulled two ways, by the air above
it through its surface and by the open ocean through its straits, and the balance
of the two sets whether the sea warms with the land's air or with the ocean that
feeds it. The drawing is new and conceptual, in the book's serif face and sphere
palette, and one idea per figure.

Usage, from EH_Book/:
    python3 figtools/make_marginal_seas_fig.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bookstyle as bs                                          # noqa: E402
import matplotlib.pyplot as plt                                 # noqa: E402
from matplotlib.patches import FancyBboxPatch                   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BOOK = os.path.dirname(HERE)
OUT = os.path.join(BOOK, "figures")

AIR = bs.SPHERE["atmosphere"]      # blue, the air above the sea
WATER = bs.SPHERE["ocean"]         # teal, the source water through the strait
BASIN = "#EAF3F1"


def _panel(ax, air_lw, water_lw, tagline):
    """Draw one regime panel: the two couplings with the dominant one thick."""
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    basin = FancyBboxPatch((0.34, 0.30), 0.34, 0.34,
                           boxstyle="round,pad=0.015,rounding_size=0.045",
                           transform=ax.transAxes, facecolor=BASIN,
                           edgecolor=bs.RULE, linewidth=0.7, zorder=1)
    ax.add_patch(basin)
    ax.text(0.51, 0.47, "marginal\nsea", transform=ax.transAxes,
            ha="center", va="center", fontsize=7.4, color=bs.RULE, zorder=2)

    # the air, entering through the surface from above
    ax.annotate("", xy=(0.51, 0.67), xytext=(0.51, 0.93),
                xycoords="axes fraction", textcoords="axes fraction",
                arrowprops=dict(arrowstyle="-|>", color=AIR, lw=air_lw,
                                mutation_scale=6 + air_lw, shrinkA=0,
                                shrinkB=0), zorder=3)
    ax.text(0.51, 0.955, "air", transform=ax.transAxes, ha="center",
            va="bottom", fontsize=7.2, color=AIR)

    # the source water, entering through the strait from the left
    ax.annotate("", xy=(0.325, 0.47), xytext=(0.03, 0.47),
                xycoords="axes fraction", textcoords="axes fraction",
                arrowprops=dict(arrowstyle="-|>", color=WATER, lw=water_lw,
                                mutation_scale=6 + water_lw, shrinkA=0,
                                shrinkB=0), zorder=3)
    ax.text(0.03, 0.40, "source water", transform=ax.transAxes, ha="left",
            va="top", fontsize=7.2, color=WATER)

    ax.text(0.51, 0.05, tagline, transform=ax.transAxes, ha="center",
            va="center", fontsize=7.8, color=bs.RULE, style="italic")


def marginal_regime(path):
    """The two couplings, and the regime each one sets."""
    bs.apply()
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(bs.TEXT_WIDTH, bs.TEXT_WIDTH * 0.55))
    _panel(ax1, air_lw=6.0, water_lw=1.2, tagline="the air sets the warming")
    _panel(ax2, air_lw=1.5, water_lw=6.0,
           tagline="the source water sets the warming")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.96, bottom=0.05,
                        wspace=0.06)
    bs.finish(fig, path)
    return path


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "marginal_seas_regime.pdf")
    marginal_regime(path)
    print("  %-24s %7.1f kB" % ("marginal_seas_regime",
                                 os.path.getsize(path) / 1024.0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
