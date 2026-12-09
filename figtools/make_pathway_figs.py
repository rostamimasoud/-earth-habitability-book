#!/usr/bin/env python3
"""Draw the two pathway figures for the pathway chapter.

The chapter closes with two questions about removing carbon. The first asks how
much a temporary store is worth when the gas it offsets is methane, and the
answer, from a companion study, is that the number depends on the accounting
period as much as on the store. The second asks what fire does to a portfolio of
forest carbon, and the answer is that guaranteeing the promised cooling against
fire costs a multiple of the fire free cost, a multiple that grows as the
guarantee is tightened. The numbers are read from the companion studies' tables;
the drawings are new, at book measure, in the book's serif face and sphere
palette.

Usage, from EH_Book/:
    python3 figtools/make_pathway_figs.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bookstyle as bs                                          # noqa: E402
import matplotlib.pyplot as plt                                 # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BOOK = os.path.dirname(HERE)
OUT = os.path.join(BOOK, "figures")

METHANE = bs.SPHERE["ocean"]       # the short lived gas being offset
PERMANENT = "#8C4A32"              # the reference permanent store
FIRE = "#A8402F"                   # the fire exposed cost
FIREPROOF = bs.SPHERE["hydrosphere"]  # the fire proof share

# Compensation ratio for offsetting one kilogram of methane, in kilograms of
# carbon dioxide, for five stores of increasing average storage time, over three
# accounting horizons. From the companion study's tabulated ratios.
CDR_STORES = [
    ("soil carbon, 25 years", 25, 119.854, 123.698, 181.165),
    ("wood products, 55 years", 55, 99.9453, 64.3093, 81.7545),
    ("afforestation, 120 years", 120, 91.6835, 43.0571, 37.5848),
    ("biochar, 350 years", 350, 87.2871, 33.319, 16.3649),
    ("permanent removal", 800, 85.0494, 28.8655, 8.56902),
]
CDR_HORIZONS = [20, 100, 500]

# Cost premium of a fire aware portfolio over a fire free one, as a multiple,
# against the required confidence, for the two fire prone regions of the study.
WILDFIRE_PREMIUM = {
    "western United States": [2.14977, 2.37443, 2.61815, 2.74985, 2.89593,
                              3.08379, 3.39834, 4.14664, 5.10295, 5.69762],
    "boreal Canada": [2.21754, 2.49339, 2.77162, 2.91193, 3.0652,
                      3.27288, 3.61832, 4.41359, 5.3707, 5.61067],
}
WILDFIRE_CONFIDENCE = [0.5, 0.6, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 0.975, 0.99]

# Share of the portfolio placed in measures fire cannot reach, for the western
# United States, at the same confidence levels.
WILDFIRE_PROTECTED = [0.357186, 0.405339, 0.468859, 0.504489, 0.542546,
                      0.559461, 0.581091, 0.647469, 0.762282, 1.0]


def cdr_compensation(path):
    """How much storage offsets methane, against the accounting period."""
    bs.apply()
    fig, ax = bs.figure(ratio=0.62)
    ax.axhline(0, color="#4A4A4A", lw=0.7)
    for name, _store, t20, t100, t500 in CDR_STORES:
        style = dict(lw=1.3, marker="o", ms=4.0)
        if "permanent" in name:
            ax.plot(CDR_HORIZONS, [t20, t100, t500], color=PERMANENT, ls=(0, (4, 3)),
                    label=name, **style)
        else:
            ax.plot(CDR_HORIZONS, [t20, t100, t500], color=METHANE, alpha=0.75,
                    **style)
            ax.annotate(name, (CDR_HORIZONS[2], [t20, t100, t500][2]),
                        textcoords="offset points", xytext=(-3, 2),
                        fontsize=6.0, color=METHANE, ha="right")
    ax.annotate("permanent removal", (CDR_HORIZONS[2], 8.56902),
                textcoords="offset points", xytext=(-3, -10),
                fontsize=6.0, color=PERMANENT, ha="right")
    ax.set_xscale("log")
    ax.set_xticks(CDR_HORIZONS)
    ax.set_xticklabels(["20", "100", "500"])
    ax.set_xlabel("accounting horizon (years)")
    ax.set_ylabel("storage needed per kilogram of methane\n(kilograms of carbon dioxide)")
    ax.set_ylim(0, 200)
    ax.set_title("A temporary store offsets methane almost as well at short horizons",
                 fontsize=7.6, loc="left", color=bs.RULE)
    return bs.finish(fig, path)


def wildfire_premium(path):
    """What fire costs a forest carbon portfolio, and how the fix grows."""
    bs.apply()
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(bs.TEXT_WIDTH, bs.TEXT_WIDTH * 0.46),
        gridspec_kw={"wspace": 0.45})

    for i, (region, values) in enumerate(WILDFIRE_PREMIUM.items()):
        colour = FIRE if i == 0 else "#8A5E1F"
        ax1.plot(WILDFIRE_CONFIDENCE, values, color=colour, lw=1.4,
                 marker="o", ms=3.6, label=region)
    ax1.set_xlabel("required confidence")
    ax1.set_ylabel("cost multiple over a fire free portfolio")
    ax1.set_ylim(0, 6.4)
    ax1.set_title("a. Cost of the guarantee", fontsize=7.6, loc="left",
                  color=bs.RULE)
    ax1.legend(fontsize=6.0, loc="upper left", frameon=False)

    ax2.plot(WILDFIRE_CONFIDENCE, WILDFIRE_PROTECTED, color=FIREPROOF, lw=1.4,
             marker="o", ms=3.6)
    ax2.set_xlabel("required confidence")
    ax2.set_ylabel("share held where fire cannot reach it")
    ax2.set_ylim(0, 1.05)
    ax2.set_title("b. Fire proof share", fontsize=7.6,
                  loc="left", color=bs.RULE)

    return bs.finish(fig, path)


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (("cdr_compensation", cdr_compensation),
                     ("wildfire_premium", wildfire_premium)):
        path = os.path.join(OUT, name + ".pdf")
        fn(path)
        print("  %-24s %7.1f kB" % (name, os.path.getsize(path) / 1024.0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
