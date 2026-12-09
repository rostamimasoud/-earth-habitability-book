#!/usr/bin/env python3
"""Draw the earthquake livability figure for the solid Earth chapter.

The companion study asks what better institutions would have bought, after a
specific earthquake, by holding each event fixed and replacing the affected
country's governance with a benchmark. The gain that results flows through five
routes, and the study splits them. Two of those routes are permanent: people who
leave and do not come back, and a chronic mental health burden that does not
heal. A third is the faster closing of the recoverable loss. The study's central
finding is that the permanent routes carry most of the gain, about three fifths
against one quarter for faster recovery. The numbers are read from the study's
text; the drawing is new, at book measure, in the book's serif face and sphere
palette.

Usage, from EH_Book/:
    python3 figtools/make_eali_fig.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bookstyle as bs                                          # noqa: E402
import matplotlib.pyplot as plt                                 # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BOOK = os.path.dirname(HERE)
OUT = os.path.join(BOOK, "figures")

SOLID = bs.SPHERE["solid"]       # the permanent loss, the sphere's signature
RECOVER = bs.SPHERE["hydrosphere"]  # the recoverable loss closing
EQUITY = "#9AA7B1"               # the distributional share

# Median share of the counterfactual gain carried by each channel group, in
# per cent, from the companion study's reported decomposition.
SHARES = [
    ("losses that never close", 60, SOLID),
    ("losses that close sooner", 25, RECOVER),
    ("losses that fall unequally", 9, EQUITY),
]


def eali_channels(path):
    """Where a governance gain actually comes from."""
    bs.apply()
    fig, ax = bs.figure(ratio=0.5)
    order = [2, 1, 0]
    labels = [SHARES[i][0] for i in order]
    values = [SHARES[i][1] for i in order]
    colours = [SHARES[i][2] for i in order]
    bars = ax.barh([2, 1, 0], values, color=colours, alpha=0.55,
                   edgecolor=colours, linewidth=1.0, height=0.6)
    for yv, v, c in zip([2, 1, 0], values, colours):
        ax.text(v + 1.5, yv, str(v), va="center", ha="left",
                fontsize=7.5, color=c, weight="bold")
    ax.set_yticks([2, 1, 0])
    ax.set_yticklabels(labels, fontsize=7.2)
    ax.set_xlim(0, 72)
    ax.set_xlabel("median share of the gain from better governance (per cent)")
    ax.set_title("Better governance avoids loss that never closes",
                 fontsize=8.0, loc="left", color=bs.RULE)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    return bs.finish(fig, path)


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "eali_channels.pdf")
    eali_channels(path)
    print("  %-24s %7.1f kB" % ("eali_channels", os.path.getsize(path) / 1024.0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
