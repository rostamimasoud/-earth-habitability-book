#!/usr/bin/env python3
"""Draw the heatwave and ENSO figures for the atmosphere chapter.

Both figures are computed from observational records, read only, and redrawn at
book measure in the book's serif face and palette. The first turns the global
monthly temperature record into a count of how often the surface crossed a fixed
hot threshold in each year, which is the quantity the chapter argues matters
more than the annual mean. The second plots the Nino 3.4 index, the observational
state of the El Nino Southern Oscillation.

Sources, read only:
    figtools/_data/gistemp_global.txt   (GISTEMP global monthly anomalies, 0.01 C)
    figtools/_data/nino34.anom.data     (Nino 3.4 monthly anomaly, deg C)

Usage, from EH_Book/:
    python3 figtools/make_heatwave_figs.py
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
DATA = os.path.join(HERE, "_data")

HOT = "#A8402F"          # the heat colour throughout
BASELINE = "#9AA7B1"     # the reference the extremes are measured against
NINO = "#2E6F95"         # the ocean index colour


def _gistemp():
    """Return (years, monthly anomalies in deg C) from the GISTEMP table."""
    path = os.path.join(DATA, "gistemp_global.txt")
    years, rows = [], []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or not line[:4].isdigit():
                continue
            parts = line.split()
            if len(parts) < 13:
                continue
            try:
                yr = int(parts[0])
            except ValueError:
                continue
            vals = []
            for tok in parts[1:13]:
                if tok in ("***", "****"):
                    vals.append(np.nan)
                else:
                    vals.append(float(tok) / 100.0)   # hundredths of a degree
            if np.all(np.isnan(vals)):
                continue
            years.append(yr)
            rows.append(vals)
    return np.array(years), np.array(rows)


def heatwave_frequency(path):
    """How often the planet crossed a fixed hot threshold, year by year.

    The annual mean of the global surface is the number the public sees. The
    hazard is in the tail. For each year the twelve monthly anomalies are
    compared against a threshold set two standard deviations above the 1951 to
    1980 baseline, and the count of months above it is plotted. A threshold
    fixed in the past is the honest way to ask how often the recent climate
    revisits conditions that were once rare.
    """
    years, monthly = _gistemp()
    base = (years >= 1951) & (years <= 1980)
    mean = np.nanmean(monthly[base], axis=0)
    std = np.nanstd(monthly[base], axis=0)
    threshold = mean + 2.0 * std

    counts = np.array([
        int(np.nansum(monthly[i] > threshold)) for i in range(len(years))
    ])

    # A trailing mean so the eye reads the trend and not the noise.
    window = 11
    smooth = np.convolve(counts, np.ones(window) / window, mode="same")

    fig, ax = bs.figure(ratio=0.54)
    ax.fill_between(years, counts, step="mid", color=HOT, alpha=0.22, lw=0)
    ax.plot(years, counts, color=HOT, lw=0.7, alpha=0.85,
            label="months above the fixed threshold, per year")
    ax.plot(years, smooth, color=HOT, lw=1.6,
            label="eleven year trailing mean")
    ax.axhline(np.nanmean(counts[base]), color=BASELINE, lw=0.8, ls=(0, (4, 3)))
    ax.annotate("baseline average", (years[0] + 2, np.nanmean(counts[base])),
                textcoords="offset points", xytext=(2, 4), fontsize=6.2,
                color=BASELINE)
    ax.set_xlim(years[0], years[-1])
    ax.set_ylim(0, 12)
    ax.set_xlabel("year")
    ax.set_ylabel("months above the threshold in that year")
    ax.legend(fontsize=6.4, loc="upper left")
    return bs.finish(fig, path)


def enso_index(path):
    """The observed El Nino Southern Oscillation, from the Nino 3.4 index.

    The index is the sea surface temperature anomaly in a box in the central
    tropical Pacific, and it is the standard way the two states of the
    oscillation are identified. Positive months are El Nino, negative months La
    Nina. The figure is the record itself, with the warm and cool halves shaded
    so the alternation is visible without reading every point.
    """
    raw = []
    with open(os.path.join(DATA, "nino34.anom.data"), encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or not line[:4].isdigit():
                continue
            parts = line.split()
            try:
                yr = int(parts[0])
            except ValueError:
                continue
            vals = [np.nan if float(v) < -90 else float(v) for v in parts[1:13]]
            if len(vals) != 12:
                continue
            raw.append((yr, vals))

    raw = sorted(raw)
    years = np.array([r[0] for r in raw])
    m = np.array([r[1] for r in raw], dtype=float).flatten()
    time = years[0] + np.arange(len(m)) / 12.0
    ok = np.isfinite(m)

    fig, ax = bs.figure(ratio=0.50)
    ax.axhline(0, color="#4A4A4A", lw=0.7)
    ax.fill_between(time, m, 0, where=(m > 0), color=NINO, alpha=0.25, lw=0)
    ax.fill_between(time, m, 0, where=(m < 0), color="#B07A2B", alpha=0.25, lw=0)
    ax.plot(time[ok], m[ok], color=NINO, lw=0.7)
    ax.axhline(0.5, color=NINO, lw=0.6, ls=(0, (3, 3)), alpha=0.7)
    ax.axhline(-0.5, color="#B07A2B", lw=0.6, ls=(0, (3, 3)), alpha=0.7)
    ax.annotate("El Ni\\~no", (time[-1] + 0.4, 0.75), fontsize=6.4,
                color=NINO, ha="right")
    ax.annotate("La Ni\\~na", (time[-1] + 0.4, -0.75), fontsize=6.4,
                color="#8A5E1F", ha="right")
    ax.set_xlim(time[0], time[-1])
    ax.set_ylim(-3.0, 3.0)
    ax.set_xlabel("year")
    ax.set_ylabel("Nino 3.4 anomaly (deg C)")
    return bs.finish(fig, path)


FIGURES = {
    "heatwave_frequency": heatwave_frequency,
    "enso_index": enso_index,
}


def main():
    bs.apply()
    for name, fn in FIGURES.items():
        path = os.path.join(OUT, name + ".pdf")
        fn(path)
        print("  wrote %s.pdf" % name)


if __name__ == "__main__":
    main()
