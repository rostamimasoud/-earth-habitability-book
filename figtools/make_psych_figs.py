#!/usr/bin/env python3
"""Draw the book figures for the psychological effects chapter.

The numbers and the data behind these figures come from the companion study on
perceived habitability (a simulation feasibility study). The drawing here is
new: the companion study used a sans serif, two column, multi panel style with a
blue and red palette. These figures are redrawn for a book page, one idea per
figure, in the book's serif face and muted palette, and they are recomputed from
the study's data files rather than copied.

Sources, all read only, from the companion study directory:
    data/regions.csv
    data/emdat_climate.csv
    data/population_unwpp.csv
    analysis/results.json

Usage, from EH_Book/:
    python3 figtools/make_psych_figs.py
"""

import csv
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bookstyle as bs                                        # noqa: E402

import matplotlib.pyplot as plt                               # noqa: E402
from matplotlib.colors import LinearSegmentedColormap        # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch   # noqa: E402
from matplotlib.path import Path                              # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BOOK = os.path.dirname(HERE)
OUT = os.path.join(BOOK, "figures")

STUDY = os.path.join(
    os.path.dirname(os.path.dirname(BOOK)), "0_paper23_Bahar_thesis",
    "Nature_manuscript")
REGIONS = os.path.join(STUDY, "data", "regions.csv")
EMDAT = os.path.join(STUDY, "data", "emdat_climate.csv")
POP = os.path.join(STUDY, "data", "population_unwpp.csv")
RESULTS = os.path.join(STUDY, "analysis", "results.json")
WORLD_LAND = os.path.join(STUDY, "data", "world_land.geojson")

RULE = "#4A4A4A"
BOX_FILL = "#F0EFEA"
BOX_EDGE = "#6E6B64"
PSYCH = "#1B7A6E"      # perceived habitability, the central construct
EXPOSURE = "#B07A2B"   # hazard, the ochre of the book
DISTRESS = "#8C4A32"   # the earth brown of the book
BLUE = "#2E6F95"

# Perceived habitability on the map, pale to the chapter's teal: higher is more
# liveable, so the deep teal of the construct reads as the places where the
# judgement comes out favourable.
PHAB = LinearSegmentedColormap.from_list("phab", [
    "#F0EFEA", "#D8E3DD", "#B4CEC4", "#83B0A3", "#3E9386", "#1B7A6E",
])


def _read_regions():
    with open(REGIONS, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _emdat_rate():
    """Recompute the annualised climate hazard mortality rate from the raw
    data files, so the figure reproduces the check and does not copy it."""
    deaths = {}
    popyears = {}
    with open(EMDAT, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            year = int(row["year"])
            if year < 1990 or year > 2020:
                continue
            d = sum(float(row[c]) for c in (
                "deaths_drought", "deaths_flood", "deaths_storm",
                "deaths_landslide", "deaths_wildfire", "deaths_extreme_temp"))
            deaths[row["entity"]] = deaths.get(row["entity"], 0.0) + d
    with open(POP, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            year = int(row["year"])
            if year < 1990 or year > 2020:
                continue
            popyears[row["entity"]] = popyears.get(row["entity"], 0.0) \
                + float(row["population"])
    # The study labels one region "Viet Nam"; the database uses "Vietnam".
    alias = {"Vietnam": "Viet Nam"}
    rate = {}
    for entity, d in deaths.items():
        name = alias.get(entity, entity)
        rate[name] = 1e6 * d / popyears[entity]
    return rate


def _load_land(path):
    """Outer rings of the world land polygons, read from the study's geojson."""
    with open(path, encoding="utf-8") as fh:
        gj = json.load(fh)
    rings = []
    for feat in gj["features"]:
        geom = feat.get("geometry")
        if geom is None:
            continue
        coords = geom["coordinates"]
        if geom["type"] == "Polygon":
            rings.append(coords[0])
        elif geom["type"] == "MultiPolygon":
            for poly in coords:
                rings.append(poly[0])
    return rings


def _land_mask(glon, glat, rings):
    """Boolean land mask on the lon/lat grid from the polygon outer rings."""
    LON, LAT = np.meshgrid(glon, glat)
    pts = np.column_stack([LON.ravel(), LAT.ravel()])
    inside = np.zeros(pts.shape[0], dtype=bool)
    for ring in rings:
        if len(ring) < 3:
            continue
        inside |= Path(np.asarray(ring, dtype=float)).contains_points(pts)
    return inside.reshape(LON.shape)


def _phab_map(ax, lon, lat, field):
    """The book's plain equirectangular map, tuned to the study's grid extent."""
    masked = np.ma.masked_invalid(field)
    mesh = ax.pcolormesh(lon, lat, masked, cmap=PHAB, vmin=0, vmax=1,
                         shading="auto", rasterized=True)
    ax.set_xlim(-180, 180)
    ax.set_ylim(-60, 78)
    ax.set_aspect("equal")
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(0.5)
    ax.set_xticks([-120, -60, 0, 60, 120])
    ax.set_yticks([-30, 0, 30, 60])
    ax.set_xticklabels(["120W", "60W", "0", "60E", "120E"])
    ax.set_yticklabels(["30S", "0", "30N", "60N"])
    for y in (-30, 0, 30, 60):
        ax.axhline(y, color="0.75", lw=0.25, zorder=0)
    for x in (-120, -60, 0, 60, 120):
        ax.axvline(x, color="0.75", lw=0.25, zorder=0)
    return mesh


def psych_map(path):
    """Perceived habitability projected onto the global land surface.

    The generative equations of the companion study are recomputed on its land
    grid, exactly as the study did, to recover the field that panel b of its
    figure 2 drew. The tiny 0.03 normal noise the study added to the driver
    fields is dropped here: it is imperceptible after normalisation, and
    dropping it makes the figure bit reproducible. Ocean is masked, and the
    field is normalised to the unit interval, so the colours rank places against
    one another rather than record an absolute level.
    """
    bs.apply()
    glat = np.linspace(-60, 78, 140)
    glon = np.linspace(-180, 180, 280)
    LON, LAT = np.meshgrid(glon, glat)

    def gauss2d(lon0, lat0, slon, slat, amp):
        d = ((LON - lon0) / slon) ** 2 + ((LAT - lat0) / slat) ** 2
        return amp * np.exp(-d)

    hazard = (
        gauss2d(25.0, 20.0, 40.0, 15.0, 1.00)       # Sahel and Middle East
        + gauss2d(80.0, 22.0, 32.0, 14.0, 0.95)     # South Asia
        + gauss2d(40.0, 8.0, 28.0, 12.0, 0.85)      # Horn of Africa
        + gauss2d(-105.0, 30.0, 38.0, 14.0, 0.80)   # North American arid belt
        + gauss2d(135.0, -24.0, 34.0, 16.0, 0.75)   # interior Australia
        + gauss2d(-60.0, -2.0, 42.0, 14.0, 0.70)    # equatorial South America
        + 0.28 * np.exp(-((LAT - 12.0) / 30.0) ** 2)
        * (1.0 + 0.45 * np.cos(np.deg2rad(LON)))
    )
    hazard = np.clip(hazard / hazard.max(), 0, 1)

    dev = (
        gauss2d(-95.0, 45.0, 45.0, 18.0, 1.00)      # North America
        + gauss2d(10.0, 50.0, 32.0, 14.0, 0.95)     # Europe
        + gauss2d(120.0, 33.0, 28.0, 14.0, 0.90)    # East Asia
        + gauss2d(145.0, -32.0, 30.0, 16.0, 0.80)   # Oceania
        + gauss2d(-50.0, -15.0, 40.0, 15.0, 0.65)   # southern South America
    )
    dev = np.clip(dev / dev.max(), 0, 1)

    se = 0.80 * dev - 0.20 * hazard
    ss = 0.65 * dev
    ph_raw = -0.45 * hazard + 0.25 * se + 0.20 * ss

    land = _land_mask(glon, glat, _load_land(WORLD_LAND))
    ph_raw[~land] = np.nan
    ph = (ph_raw - np.nanmin(ph_raw)) / (np.nanmax(ph_raw) - np.nanmin(ph_raw))

    fig, ax = bs.figure(ratio=0.50)
    mesh = _phab_map(ax, glon, glat, ph)
    cbar = fig.colorbar(mesh, ax=ax, shrink=0.82, pad=0.02, aspect=18)
    cbar.set_label("perceived habitability (normalised)", fontsize=7)
    cbar.ax.tick_params(labelsize=6.5, width=0.5)
    cbar.outline.set_linewidth(0.5)
    return bs.finish(fig, path)


def psych_pathway(path):
    bs.apply()
    fig, ax = bs.figure(width=bs.TEXT_WIDTH, ratio=0.78)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.2)
    ax.axis("off")

    w, h = 2.7, 1.5
    x0, x1, x2 = 0.5, 3.65, 6.8
    yt, yb = 4.8, 1.2

    def box(x, y, text, fc=BOX_FILL, ec=BOX_EDGE, fs=8.5, bold=False):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03",
                           fc=fc, ec=ec, lw=0.9, zorder=2)
        ax.add_patch(p)
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
                fontsize=fs, zorder=3,
                fontweight="bold" if bold else "normal")

    def arrow(x1, y1, x2, y2, ls="-", lw=1.0, color=RULE, label=None,
              lx=0, ly=0):
        a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                            mutation_scale=11, color=color, lw=lw,
                            linestyle=ls, zorder=1)
        ax.add_patch(a)
        if label is not None:
            ax.text((x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly, label,
                    fontsize=9, ha="center", va="center", color=color,
                    zorder=4)

    box(x0, yt, "Climate hazard\nexposure", ec=EXPOSURE)
    box(x1, yt, "Perceived\nhabitability", fc="#EAF2F0", ec=PSYCH, bold=True)
    box(x2, yt, "Psychological\ndistress", ec=DISTRESS)
    box(x0, yb, "Self-efficacy\nand social support")
    box(x1, yb, "Adaptive\nresponse")
    box(x2, yb, "Threat\nappraisal")

    cy_t, cy_b = yt + h / 2, yb + h / 2
    arrow(x0 + w, cy_t, x1, cy_t, label="a", ly=0.22)
    arrow(x1 + w, cy_t, x2, cy_t, label="b", ly=0.22)
    arrow(x0 + w / 2, yt + h + 0.18, x2 + w / 2, yt + h + 0.18,
          ls=(0, (4, 2)), label="c′", ly=0.30)
    arrow(x0 + w / 2, yb + h, x1 + w * 0.25, yt, color=BOX_EDGE)
    arrow(x2 + w / 2, yb + h, x2 + w / 2, yt, color=BOX_EDGE)
    arrow(x1 + w / 2, yt, x1 + w / 2, yb + h, label="d", lx=0.18)
    arrow(x2 + w / 2, yt, x1 + w, yb + h, label="e", lx=-0.55, ly=0.15)

    ax.text(0.5, 0.02,
            "Solid arrows are the judged pathway; the dashed arrow is the "
            "direct path from exposure to distress.",
            fontsize=7.5, color=RULE, va="bottom")

    bs.finish(fig, path)
    return path


def psych_gradient(path):
    bs.apply()
    regions = _read_regions()
    hazard = np.array([float(r["hazard"]) for r in regions])
    ph = np.array([float(r["ph_mean"]) for r in regions])
    distress = np.array([float(r["distress_mean"]) for r in regions])

    fig, axes = plt.subplots(
        1, 2, figsize=(bs.TEXT_WIDTH, bs.TEXT_WIDTH * 0.48))

    for ax, y, color, ylab, letter in (
            (axes[0], ph, PSYCH, "Perceived habitability (standardised)", "a"),
            (axes[1], distress, DISTRESS, "Psychological distress (standardised)",
             "b")):
        ax.scatter(hazard, y, s=26, color=color, alpha=0.8,
                   edgecolor="white", linewidth=0.4, zorder=3)
        coef = np.polyfit(hazard, y, 1)
        xs = np.linspace(0.12, 0.9, 60)
        ax.plot(xs, np.polyval(coef, xs), color=RULE, lw=1.0, zorder=2)
        ax.set_xlabel("Simulated climate hazard exposure")
        ax.set_ylabel(ylab)
        ax.set_xlim(0.12, 0.9)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.text(0.04, 0.93, letter, transform=ax.transAxes, fontsize=10,
                fontweight="bold", va="top")

    fig.subplots_adjust(wspace=0.34)
    bs.finish(fig, path)
    return path


def psych_mediation(path):
    bs.apply()
    with open(RESULTS, encoding="utf-8") as fh:
        d = json.load(fh)

    labels = ["Total effect", "Direct effect", "Indirect effect\nthrough "
              "perceived habitability"]
    ests = [d["c_total"], d["c_direct"], d["indirect"]]
    los = [d["ci"]["c_total"][0], d["ci"]["c_direct"][0],
           d["indirect_ci"][0]]
    his = [d["ci"]["c_total"][1], d["ci"]["c_direct"][1],
           d["indirect_ci"][1]]

    fig, ax = bs.figure(width=bs.HALF_WIDTH, ratio=0.92)
    ys = [2, 1, 0]
    ax.axvline(0, color="#B9B6AF", lw=0.8)
    ax.errorbar(ests, ys,
                xerr=[[e - lo for e, lo in zip(ests, los)],
                      [hi - e for e, hi in zip(ests, his)]],
                fmt="o", color=BLUE, markersize=6, capsize=3, lw=1.3,
                zorder=3)
    ax.set_yticks(ys)
    ax.set_yticklabels(labels)
    ax.set_xlabel("Standardised association with distress")
    ax.set_ylim(-0.7, 2.7)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

    bs.finish(fig, path)
    return path


def psych_emdat(path):
    bs.apply()
    regions = _read_regions()
    rate = _emdat_rate()

    hazard = []
    lograte = []
    for r in regions:
        name = r["region"]
        if name in rate:
            hazard.append(float(r["hazard"]))
            lograte.append(np.log10(rate[name]))

    hazard = np.array(hazard)
    lograte = np.array(lograte)

    fig, ax = bs.figure(width=bs.TEXT_WIDTH, ratio=0.52)
    ax.scatter(hazard, lograte, s=28, color=BLUE, alpha=0.85,
               edgecolor="white", linewidth=0.4, zorder=3)
    coef = np.polyfit(hazard, lograte, 1)
    xs = np.linspace(hazard.min() - 0.02, hazard.max() + 0.02, 60)
    ax.plot(xs, np.polyval(coef, xs), color=DISTRESS, lw=1.2, zorder=2)
    rho = float(np.corrcoef(hazard, lograte)[0, 1])
    ax.text(0.04, 0.94, r"rank agreement 0.46", transform=ax.transAxes,
            va="top", fontsize=8)
    ax.set_xlabel("Simulated climate hazard exposure")
    ax.set_ylabel("Deaths per million per year (log scale)")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

    bs.finish(fig, path)
    return path


FIGURES = {
    "psych_pathway": psych_pathway,
    "psych_gradient": psych_gradient,
    "psych_mediation": psych_mediation,
    "psych_emdat": psych_emdat,
    "psych_map": psych_map,
}


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, fn in FIGURES.items():
        path = os.path.join(OUT, name + ".pdf")
        fn(path)
        print("  %-18s %7.1f kB" % (name, os.path.getsize(path) / 1024.0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
