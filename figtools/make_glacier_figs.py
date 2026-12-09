#!/usr/bin/env python3
"""Draw the glacier figures for the cryosphere chapter.

These two figures carry the part of the glacier study that belongs to the
cryosphere chapter: the decoupling between the mass a glacier loses and the
area its footprint records, and the reason the rolling early warning indicator
cannot see it. The numbers come from the study's own figure caption archive,
read only. The drawing is new, in the book's serif face and muted palette, and
one idea per figure.

Source, read only, from the companion study directory:
    manuscript_anonym/figures/fig1_global_hero.caption_numbers.json

Usage, from EH_Book/:
    python3 figtools/make_glacier_figs.py
"""

import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bookstyle as bs                                        # noqa: E402
import matplotlib.pyplot as plt                               # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BOOK = os.path.dirname(HERE)
OUT = os.path.join(BOOK, "figures")

STUDY = os.path.join(
    os.path.dirname(os.path.dirname(BOOK)), "0_paper6_glaciers",
    "manuscript_anonym", "figures")
FIG1 = os.path.join(STUDY, "fig1_global_hero.caption_numbers.json")

RULE = "#4A4A4A"
SEEN = "#A8402F"       # the area record fires a warning
SILENT = "#9AA7B1"     # the area record stays silent
MEMORY = "#2E6F95"     # glacier response time

# The six constituent regions of the five largest losers, and whether the area
# based early warning indicator cleared the study's preregistered rule.
VERDICT = {
    "Alaska": False,
    "Arctic Canada South": True,
    "Arctic Canada North": False,
    "Greenland Periphery": True,
    "Svalbard": False,
    "Low Latitudes": False,
}

LABEL = {
    "Alaska": "Alaska",
    "Arctic Canada South": "Arctic Canada South",
    "Arctic Canada North": "Arctic Canada North",
    "Greenland Periphery": "Greenland Periphery",
    "Svalbard": "Svalbard",
    "Low Latitudes": "Tropical Andes",
}


def _load():
    with open(FIG1, encoding="utf-8") as fh:
        return json.load(fh)


def cryo_glacier_decoupling(path):
    """Mass loss is large while the area based warning stays silent."""
    spec = _load()
    rows = {r["region"]: r for r in spec["panel_D"]["regions"]}
    order = sorted(LABEL, key=lambda r: rows[r]["cum_smb_m_we"])
    vals = [rows[r]["cum_smb_m_we"] for r in order]
    names = [LABEL[r] for r in order]
    colours = [SEEN if VERDICT[r] else SILENT for r in order]

    bs.apply()
    fig, ax = bs.figure(ratio=0.72)
    y = np.arange(len(order))
    ax.barh(y, vals, 0.62, color=colours, edgecolor="none")
    for i, v in enumerate(vals):
        ax.text(v - 0.5, i, "%.0f m" % abs(v), va="center", ha="right",
                fontsize=6.8, color=RULE)
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=7.4)
    ax.axvline(0, color="#B9B6AF", lw=0.8)
    ax.set_xlabel("ice lost since 1976, metres of water equivalent")
    ax.set_xlim(-36, 4)
    ax.text(0.98, 0.04,
            "the area record fires a warning in only two of the six",
            transform=ax.transAxes, fontsize=7.0, color=RULE,
            ha="right", va="bottom")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    bs.finish(fig, path)
    return path


def cryo_glacier_memory(path):
    """Every glacier's own memory is longer than the watching window."""
    spec = _load()
    rows = {r["region"]: r for r in spec["panel_C"]["regions"]}
    order = sorted(LABEL, key=lambda r: rows[r]["tau_R_years_johannesson"])
    vals = [rows[r]["tau_R_years_johannesson"] for r in order]
    names = [LABEL[r] for r in order]

    bs.apply()
    fig, ax = bs.figure(ratio=0.72)
    y = np.arange(len(order))
    ax.barh(y, vals, 0.62, color=MEMORY, edgecolor="none")
    for i, v in enumerate(vals):
        ax.text(v + 1.5, i, "%.0f yr" % v, va="center", ha="left",
                fontsize=6.8, color=RULE)
    ax.axvline(10, color="#A8402F", lw=1.2, ls="--")
    ax.text(11.0, len(order) - 0.35, "ten year analysis window",
            fontsize=6.6, color="#A8402F", va="center")
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=7.4)
    ax.set_xlabel("glacier response time, years")
    ax.set_xlim(0, 165)
    ax.text(0.98, 0.04,
            "the window is shorter than every glacier it watches",
            transform=ax.transAxes, fontsize=7.0, color=RULE,
            ha="right", va="bottom")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    bs.finish(fig, path)
    return path


FIGURES = {
    "cryo_glacier_decoupling": cryo_glacier_decoupling,
    "cryo_glacier_memory": cryo_glacier_memory,
}


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, fn in FIGURES.items():
        path = os.path.join(OUT, name + ".pdf")
        fn(path)
        print("  %-24s %7.1f kB" % (name, os.path.getsize(path) / 1024.0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
