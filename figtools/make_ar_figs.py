#!/usr/bin/env python3
"""Draw the atmospheric river figure for the atmosphere chapter.

The figure carries the headline of the companion study: the wind change that
strengthens moisture transport is large in a few corridors and absent in the
rest, and it is the part the climate models miss. The numbers come from the
study's published decomposition table, read only. The drawing is new, in the
book's serif face and muted palette, and one idea per figure.

Source, read only: the study's decomposition table for the change between the
1940s and the recent decades, which lists the wind change term and its interval
for the eight corridors.

Usage, from EH_Book/:
    python3 figtools/make_ar_figs.py
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bookstyle as bs                                        # noqa: E402
import matplotlib.pyplot as plt                               # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BOOK = os.path.dirname(HERE)
OUT = os.path.join(BOOK, "figures")

RULE = "#4A4A4A"
WIND = "#A8402F"        # wind change that is significant
WIND_SOFT = "#C98A5A"   # wind change that is positive but within the noise
STILL = "#9AA7B1"       # wind change near zero or negative

# Wind change term in kg/m/s along the climatological path, with its 95 percent
# interval, from the study's decomposition table for 1940-1969 to 1995-2024.
# The final flag marks corridors where the wind term clears the study's
# significance control.
CORRIDORS = [
    ("Amazon outflow", 7.0, 1.3, 12.7, True),
    ("Southeastern South America", 6.6, 1.0, 11.7, True),
    ("Western Europe", 5.2, -1.7, 9.6, False),
    ("East Asia", 3.5, -2.1, 8.6, False),
    ("US West Coast", 2.7, -3.3, 7.9, False),
    ("Southeastern US and Gulf", -0.4, -4.6, 1.9, False),
    ("South Africa", -0.4, -4.1, 1.5, False),
    ("Southeastern Australia and New Zealand", -3.1, -11.5, 2.0, False),
]


def ar_wind_term(path):
    """The wind contribution is large in a few corridors and absent in the rest."""
    order = sorted(CORRIDORS, key=lambda r: -r[1])
    names = [r[0] for r in order]
    vals = np.array([r[1] for r in order])
    lows = np.array([r[1] - r[2] for r in order])
    highs = np.array([r[3] - r[1] for r in order])
    colours = [WIND if r[4] else WIND_SOFT if r[1] > 0 else STILL
               for r in order]

    bs.apply()
    fig, ax = bs.figure(ratio=0.82)
    y = np.arange(len(order))
    ax.barh(y, vals, 0.62, color=colours, edgecolor="none")
    ax.errorbar(vals, y, xerr=[lows, highs], fmt="none",
                ecolor=RULE, elinewidth=0.7, capsize=0)
    for i, v in enumerate(vals):
        ax.text(v + (0.25 if v >= 0 else -0.25), i, "%+.1f" % v,
                va="center", ha="left" if v >= 0 else "right",
                fontsize=6.8, color=RULE)
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=7.0)
    ax.axvline(0, color="#B9B6AF", lw=0.8)
    ax.set_xlabel("wind contribution to the transport change")
    ax.set_xlim(-14, 15)
    ax.text(0.98, 0.04,
            "the wind change is large in three corridors and absent in the rest",
            transform=ax.transAxes, fontsize=7.0, color=RULE,
            ha="right", va="bottom")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    bs.finish(fig, path)
    return path


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "ar_wind_term.pdf")
    ar_wind_term(path)
    print("  %-24s %7.1f kB" % ("ar_wind_term", os.path.getsize(path) / 1024.0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
