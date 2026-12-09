#!/usr/bin/env python3
"""Draw the extra Antarctic figures for the merged cryosphere chapter.

These two figures carry the part of the Antarctic basal melt study that the book
had not yet shown: what a melt field emulator sees and what it misses. The
numbers come from the study's own output files, read only. The drawing is new,
in the book's serif face and muted palette, and it is a single idea per figure,
which the study's multi panel originals are not.

Sources, read only, from the companion study directory:
    local_runs/runs/analysis/response.json   (emulator sweep, open loop)
    local_runs/runs/analysis/controls.json   (intervention sensitivities)

Usage, from EH_Book/:
    python3 figtools/make_antarctic_figs.py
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
    os.path.dirname(os.path.dirname(BOOK)), "0_paper18_Antarctic_basalMelt",
    "local_runs", "runs")
RESPONSE = os.path.join(STUDY, "analysis", "response.json")
CONTROLS = os.path.join(STUDY, "analysis", "controls.json")

RULE = "#4A4A4A"
MELT = "#1B7A6E"       # the melt field, a cool colour
HEAT = "#A8402F"       # thermal driving, the one variable that barely moves
SHAPE = "#2E6F95"      # cavity geometry, the variables that take over

FEATURE_NAMES = {
    "S": "salinity",
    "T": "in cavity temperature",
    "bed_depth": "bed depth",
    "coriolis": "Coriolis term",
    "dist_front": "distance to front",
    "dist_gl": "distance to grounding line",
    "ice_draft": "ice draft",
    "slope_bed": "bed slope",
    "slope_ice": "ice draft slope",
    "thermal_driving": "thermal driving",
    "water_column": "water column thickness",
}


def _load(name):
    with open(name, encoding="utf-8") as fh:
        return json.load(fh)


def cryo_emulator_single(path):
    """The emulator's melt response is a smooth, single valued curve."""
    rows = _load(RESPONSE)
    gat = [r for r in rows if r["arch"] == "gat"]
    picks = [r for r in gat if r["shelf"] in ("Filchner-Ronne", "Pine Island")]

    bs.apply()
    fig, ax = bs.figure(ratio=0.72)
    for r in picks:
        warm = r["simulation"].endswith("bi646")
        ax.plot(r["offsets"], r["melt"], lw=1.5,
                color="#A8402F" if warm else "#2E6F95",
                label="%s, %s" % (r["shelf"], "warm" if warm else "control"))
    ax.axhline(0, color="#B9B6AF", lw=0.8)
    ax.set_xlabel("thermal driving offset")
    ax.set_ylabel("predicted melt (m per year)")
    ax.legend(frameon=False, fontsize=7.0, loc="upper left")
    ax.text(0.98, 0.04,
            "forward and reverse sweeps coincide: no threshold appears",
            transform=ax.transAxes, fontsize=7.0, color=RULE,
            ha="right", va="bottom")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    bs.finish(fig, path)
    return path


def cryo_emulator_shift(path):
    """Under warming the emulator leans on cavity shape, not on heat content."""
    ctrl = _load(CONTROLS)
    shift = ctrl["gat_scenario_shift"]
    names = [FEATURE_NAMES.get(k, k) for k in shift]
    vals = np.array([shift[k] for k in shift])

    order = np.argsort(vals)
    names = [names[i] for i in order]
    vals = vals[order]
    colours = [HEAT if n == "thermal driving" else SHAPE for n in names]

    bs.apply()
    fig, ax = bs.figure(ratio=0.82)
    y = np.arange(len(names))
    ax.barh(y, vals, 0.6, color=colours, edgecolor="none")
    for i, v in enumerate(vals):
        ax.text(v + (0.06 if v >= 0 else -0.06), i, "%+.2f" % v,
                va="center", ha="left" if v >= 0 else "right", fontsize=6.6,
                color=RULE)
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=7.2)
    ax.axvline(0, color="#B9B6AF", lw=0.8)
    ax.set_xlabel("change in influence when the ocean warms")
    ax.set_xlim(-1.6, 3.9)
    ax.text(0.98, 0.02,
            "cavity shape gains influence; thermal driving barely moves",
            transform=ax.transAxes, fontsize=6.8, color=RULE,
            ha="right", va="bottom")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    bs.finish(fig, path)
    return path


FIGURES = {
    "cryo_emulator_single": cryo_emulator_single,
    "cryo_emulator_shift": cryo_emulator_shift,
}


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, fn in FIGURES.items():
        path = os.path.join(OUT, name + ".pdf")
        fn(path)
        print("  %-22s %7.1f kB" % (name, os.path.getsize(path) / 1024.0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
