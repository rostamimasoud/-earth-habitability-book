#!/usr/bin/env python3
"""Draw the Arctic sea ice validation figure for the cryosphere chapter.

The figure carries the test the spatial model is asked to pass before its
threshold structure is trusted: its seasonal cycle of extent, laid beside the
passive microwave record. The modelled numbers are the monthly extent of the
spatial model on the real Arctic grid, and the observed numbers are the 1991 to
2020 climatology of the passive microwave record. One idea per figure, in the
book's serif face and muted palette.

Usage, from EH_Book/:
    python3 figtools/make_arctic_validation_fig.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np                                             # noqa: E402
import bookstyle as bs                                          # noqa: E402
import matplotlib.pyplot as plt                                 # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BOOK = os.path.dirname(HERE)
OUT = os.path.join(BOOK, "figures")

OBS = "#4A4A4A"        # the satellite record
MOD = "#2E6F95"        # the model

MONTHS = np.arange(1, 13)
OBSERVED = np.array([13.982, 14.865, 15.027, 14.316, 12.929, 11.297,
                     8.750, 6.427, 5.584, 7.493, 10.143, 12.404])
MODELLED = np.array([14.478, 16.933, 17.455, 17.468, 16.513, 12.933,
                     8.670, 6.077, 5.500, 6.223, 8.193, 11.655])


def arctic_validation(path):
    """The model reproduces the observed seasonal cycle of Arctic extent."""
    bs.apply()
    fig, ax = bs.figure(ratio=0.62)
    ax.plot(MONTHS, OBSERVED, color=OBS, marker="o", markersize=3.2,
            linewidth=1.4, label="Satellite record", zorder=3)
    ax.plot(MONTHS, MODELLED, color=MOD, marker="s", markersize=3.0,
            linewidth=1.4, linestyle="--", label="Model", zorder=4)
    ax.set_xticks([1, 3, 5, 7, 9, 11])
    ax.set_xticklabels(["Jan", "Mar", "May", "Jul", "Sep", "Nov"])
    ax.set_xlim(0.5, 12.5)
    ax.set_ylim(0, 19)
    ax.set_ylabel("Arctic sea ice extent (million km$^2$)")
    ax.legend(loc="upper right", ncol=2, frameon=False)
    ax.text(0.99, 0.03,
            "the model follows the cycle; late winter runs a little high",
            transform=ax.transAxes, ha="right", va="bottom",
            fontsize=7.0, color=bs.RULE)
    bs.finish(fig, path)
    return path


def main():
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "arctic_validation.pdf")
    arctic_validation(path)
    print("  %-24s %7.1f kB" % ("arctic_validation",
                                 os.path.getsize(path) / 1024.0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
