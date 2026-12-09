#!/usr/bin/env python3
"""Draw the marginal seas data figure for the ocean chapter.

The companion study reports, from two independent surface temperature records
over 1993 to 2020, that the eighteen major marginal seas warmed by anywhere from
a small fraction of a degree to more than half a degree per decade, against a
global ocean that warmed by about a fifth of a degree per decade, and that the
seas on average warmed faster than the source water entering them through their
straits. This figure turns those reported values into a measured statement
rather than the schematic carried elsewhere in the chapter. The numbers are read
from the study's text; the drawing is new, at book measure, in the book's serif
face and sphere palette.

Usage, from EH_Book/:
    python3 figtools/make_marginal_seas_data_fig.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bookstyle as bs                                          # noqa: E402
import matplotlib.pyplot as plt                                 # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BOOK = os.path.dirname(HERE)
OUT = os.path.join(BOOK, "figures")

OCEAN = bs.SPHERE["ocean"]      # teal, the open ocean reference
SEAS = bs.SPHERE["hydrosphere"]  # ochre, the enclosed seas
R0 = "#A8402F"                  # red, the source water contrast

# Reported surface warming of the eighteen marginal seas and of the global ocean,
# 1993 to 2020, in kelvin per decade, from the study's text. The seas span the
# range below; the global ocean (60 S to 60 N) is the single reference value.
SEAS_LO = 0.05
SEAS_HI = 0.57
GLOBAL_OCEAN = 0.20

# Mean excess of the seas over their source water (sea minus source water trend),
# with its 95 percent interval, in kelvin per decade.
EXCESS = [
    ("reanalysis", 0.07, 0.04, 0.11, OCEAN),
    ("NOAA analysis", 0.08, 0.05, 0.10, R0),
]


def marginal_seas_data(path):
    """The measured warming of the seas against two references."""
    bs.apply()
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(bs.TEXT_WIDTH, bs.TEXT_WIDTH * 0.72),
        gridspec_kw={"height_ratios": [1.0, 0.85], "hspace": 0.62})

    # Top panel: the range of the seas against the global ocean.
    ax1.axvline(GLOBAL_OCEAN, color=OCEAN, lw=1.4)
    ax1.text(GLOBAL_OCEAN, 0.72, "global ocean,\n60 S to 60 N",
             transform=ax1.get_xaxis_transform(), ha="center", va="bottom",
             fontsize=7.0, color=OCEAN)
    ax1.barh(0.35, SEAS_HI - SEAS_LO, left=SEAS_LO, height=0.28,
             color=SEAS, alpha=0.35, edgecolor=SEAS, linewidth=1.0)
    ax1.plot([SEAS_LO, SEAS_HI], [0.35, 0.35], color=SEAS, lw=0, marker="|",
             ms=9, mew=1.4)
    ax1.text((SEAS_LO + SEAS_HI) / 2, 0.53, "eighteen marginal seas,\n1993 to 2020",
             ha="center", va="bottom", fontsize=7.0, color="#8A5E1F")
    ax1.set_xlim(0, 0.62)
    ax1.set_ylim(0, 1)
    ax1.set_yticks([])
    ax1.set_xlabel("surface warming trend (K per decade)")
    ax1.set_title("a.  The seas span the open ocean's rate", fontsize=8.0,
                  loc="left", color=bs.RULE)
    ax1.spines["left"].set_visible(False)
    ax1.spines["top"].set_visible(False)

    # Bottom panel: the mean excess over source water, with its interval.
    labels = [e[0] for e in EXCESS]
    mean = [e[1] for e in EXCESS]
    lo = [e[1] - e[2] for e in EXCESS]
    hi = [e[3] - e[1] for e in EXCESS]
    colours = [e[4] for e in EXCESS]
    y = [0, 1]
    ax2.axvline(0, color="#4A4A4A", lw=0.8, ls=(0, (4, 3)))
    for yi, mn, l, h, c, lab in zip(y, mean, lo, hi, colours, labels):
        ax2.errorbar(mn, yi, xerr=[[l], [h]], fmt="o", ms=5.5, lw=1.3,
                     color=c, capsize=3.5, mew=1.2, zorder=3)
        ax2.text(0.005, yi + 0.24, lab, ha="left", va="bottom",
                 fontsize=7.0, color=c)
    ax2.set_yticks([])
    ax2.set_ylim(-0.6, 1.7)
    ax2.set_xlim(-0.02, 0.13)
    ax2.set_xlabel("sea minus its source water (K per decade)")
    ax2.set_title("b.  The seas warm faster than the water that feeds them",
                  fontsize=8.0, loc="left", color=bs.RULE)
    ax2.spines["left"].set_visible(False)
    ax2.spines["top"].set_visible(False)

    bs.finish(fig, path)
    return path


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "marginal_seas_data.pdf")
    marginal_seas_data(path)
    print("  %-24s %7.1f kB" % ("marginal_seas_data",
                                 os.path.getsize(path) / 1024.0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
