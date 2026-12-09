#!/usr/bin/env python3
"""Draw the AMOC data figure for the ocean chapter.

The companion study decomposes the recent change in the South Atlantic
overturning freshwater transport, the established fingerprint of Atlantic
Meridional Overturning Circulation stability, and finds two facts this chapter
needs. The upper three hundred metres of the South Atlantic have become saltier
by about five hundredths of a practical salinity unit per decade, in three
independent observation based products. And the climate models that agree on the
weakening do not agree on why: the models in which the salt redistribution
drives the change project a median weakening of about 54 percent by 2100, against
42 percent for the models in which the circulation itself drives it. The numbers
are read from the study's text; the drawing is new, at book measure, in the
book's serif face and sphere palette.

Usage, from EH_Book/:
    python3 figtools/make_amoc_fig.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bookstyle as bs                                          # noqa: E402
import matplotlib.pyplot as plt                                 # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BOOK = os.path.dirname(HERE)
OUT = os.path.join(BOOK, "figures")

OCEAN = bs.SPHERE["ocean"]       # the circulation's own colour
SALT = "#A8402F"                 # the salt driven mechanism
CIRC = bs.SPHERE["hydrosphere"]  # the circulation driven mechanism

# Observed upper three hundred metre salinification of the South Atlantic, in
# practical salinity units per decade, agreed across three independent products.
SALINIFICATION = 0.05

# Median projected weakening of the AMOC by 2100 in the two CMIP6 mechanism
# classes, in per cent.
WEAKENING = [
    ("salt redistribution drives it", 54, SALT),
    ("the circulation itself drives it", 42, CIRC),
]


def amoc_split(path):
    """The observed salt fingerprint and the two model futures it divides."""
    bs.apply()
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(bs.TEXT_WIDTH, bs.TEXT_WIDTH * 0.72),
        gridspec_kw={"height_ratios": [0.8, 1.0], "hspace": 0.66})

    # Top panel: the observed upper ocean salinification.
    ax1.axvline(0, color="#4A4A4A", lw=0.8, ls=(0, (4, 3)))
    ax1.barh(0.0, SALINIFICATION, height=0.55, color=SALT, alpha=0.35,
             edgecolor=SALT, linewidth=1.0)
    ax1.text(SALINIFICATION, 0.32, "upper three hundred metres,\nSouth Atlantic",
             ha="right", va="bottom", fontsize=7.0, color=SALT)
    ax1.set_xlim(-0.02, 0.075)
    ax1.set_ylim(-0.6, 1.0)
    ax1.set_yticks([])
    ax1.set_xlabel("salinity change (practical salinity units per decade)")
    ax1.set_title("a.  The observed fingerprint is a saltier upper ocean",
                  fontsize=8.0, loc="left", color=bs.RULE)
    ax1.spines["left"].set_visible(False)
    ax1.spines["top"].set_visible(False)

    # Bottom panel: the two CMIP6 futures.
    labels = [w[0] for w in WEAKENING]
    values = [w[1] for w in WEAKENING]
    colours = [w[2] for w in WEAKENING]
    bars = ax2.bar([0, 1], values, color=colours, alpha=0.55,
                   edgecolor=colours, linewidth=1.0, width=0.6)
    for i, (v, c) in enumerate(zip(values, colours)):
        ax2.text(i, v + 1.5, str(v), ha="center", va="bottom",
                 fontsize=7.5, color=c, weight="bold")
        ax2.text(i, -4.0, labels[i], ha="center", va="top",
                 fontsize=7.0, color="#3A3A3A")
    ax2.set_xlim(-0.6, 1.6)
    ax2.set_ylim(0, 62)
    ax2.set_xticks([])
    ax2.set_ylabel("projected weakening by 2100 (per cent)")
    ax2.set_title("b.  The models split on what drives the weakening",
                  fontsize=8.0, loc="left", color=bs.RULE)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.spines["bottom"].set_visible(False)

    bs.finish(fig, path)
    return path


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "amoc_split.pdf")
    amoc_split(path)
    print("  %-24s %7.1f kB" % ("amoc_split", os.path.getsize(path) / 1024.0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
