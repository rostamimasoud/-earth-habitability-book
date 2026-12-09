#!/usr/bin/env python3
"""Two book figures for the ultraviolet extension reported in Chapter 21.

The numbers come from the companion study that reconstructs biologically
effective surface ultraviolet radiation and carries it as a seventh variable in
the composite hazard score. Both figures are re rendered in the book's own
colour scheme, deliberately unlike the source, so they sit beside the other
figures in the book.

    uv_weights.pdf   independently estimated CRITIC weights, six variables
                     against seven, showing how adding ultraviolet reweights
                     the original six.
    uv_drivers.pdf   the ozone, cloud and aerosol contributions to the score
                     through the ultraviolet term, mid and late century.

Usage, from EH_Book/:
    python3 figtools/make_uv_figs.py
"""

import os

import numpy as np

from bookstyle import apply, finish, figure, TEXT_WIDTH

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "figures")

# Sphere colours, reused from bookstyle so the reader reads by colour.
ATMOS = "#2E6F95"   # atmosphere
OCEAN = "#1B7A6E"   # ocean
HYDRO = "#B07A2B"   # surface hydrosphere
SOLID = "#8C4A32"   # solid Earth
UV    = "#6A3D9A"   # the new ultraviolet channel
GREY  = "#C9C4B8"   # a quiet fill for the six-variable bars


def weights_figure():
    # Independently estimated CRITIC weights (2015 to 2100 SSP2 4.5 window).
    names = ["Surface temperature", "Carbon dioxide",
             "Sea surface temperature", "Ocean heat",
             "Ocean pH", "Aragonite saturation", "Ultraviolet"]
    six = [0.1160, 0.1084, 0.1160, 0.4428, 0.1084, 0.1084, 0.0000]
    seven = [0.1020, 0.1027, 0.1020, 0.1819, 0.1027, 0.1027, 0.3060]
    cols = [ATMOS, ATMOS, OCEAN, OCEAN, OCEAN, OCEAN, UV]

    y = np.arange(len(names))[::-1]
    fig, ax = figure(width=TEXT_WIDTH, ratio=0.72)

    ax.barh(y + 0.19, six, height=0.34, color=GREY,
            label="Six variables")
    ax.barh(y - 0.19, seven, height=0.34, color=cols,
            label="Seven, with ultraviolet")

    ax.set_yticks(y)
    ax.set_yticklabels(names)
    ax.set_xlabel("CRITIC weight")
    ax.set_xlim(0, 0.52)
    ax.axvline(0, color="0.3", lw=0.6)
    ax.legend(loc="upper right", frameon=False, handlelength=1.2, ncol=1)

    fig.tight_layout()
    return finish(fig, os.path.join(OUT, "uv_weights.pdf"))


def drivers_figure():
    # Ozone, cloud and aerosol contributions to the score through the UV term,
    # SSP2 4.5, land area weighted, in score units. Mid century 2041 to 2060,
    # late century 2081 to 2100. Each lets one input move while the rest stay at
    # their 2015 to 2025 climatology.
    drivers = ["Ozone", "Clouds", "Aerosols"]
    mid = [-0.096, 0.233, 0.131]
    late = [-0.073, 0.445, 0.272]
    cols = [ATMOS, GREY, HYDRO]

    x = np.arange(len(drivers))
    fig, ax = figure(width=TEXT_WIDTH, ratio=0.62)

    ax.bar(x - 0.19, mid, width=0.34, color=cols, alpha=0.55,
           label="2041 to 2060")
    ax.bar(x + 0.19, late, width=0.34, color=cols,
           label="2081 to 2100")

    ax.axhline(0, color="0.3", lw=0.6)
    ax.set_xticks(x)
    ax.set_xticklabels(drivers)
    ax.set_ylabel("Contribution to score, SSP2 4.5")
    ax.legend(loc="upper left", frameon=False, handlelength=1.2)

    fig.tight_layout()
    return finish(fig, os.path.join(OUT, "uv_drivers.pdf"))


if __name__ == "__main__":
    apply()
    print(weights_figure())
    print(drivers_figure())
