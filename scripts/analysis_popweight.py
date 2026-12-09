"""Population-weighted HAF: fraction of the 2020 global population living on
habitable land, versus the area-weighted HAF the headline metric reports.

Uses the HYDE 3.3 total-population grid for 2020 (30-arcmin, ~0.5 deg) as
redistributed by ISIMIP2a, aligned onto the model's own 0.5 deg grid and
restricted to the same ice-free land cells. Not part of the package; a standalone
analysis that reproduces the population-weighted habitability numbers reported in
the manuscript.

Requires the pipeline output ``outputs/metrics.json`` (produced by a prior run of
``python -m eh_shallow.run``) and the HYDE population NetCDF. The population file
is obtained from:

  https://files.isimip.org/ISIMIP2a/InputData/landuse_humaninfluences/population/HYDE/population_histsoc_30arcmin_annual_1901_2020.nc

and its path is given by the environment variable ``HYDE_POP_NC`` (falling back to
a file of that name next to this script).
"""
import json
import os
import sys

import netCDF4
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

from eh_shallow import chs, data, emulator, grid, whi  # noqa: E402

METRICS = os.path.join(REPO, "outputs", "metrics.json")
POP_NC = os.environ.get(
    "HYDE_POP_NC", os.path.join(HERE, "population_30arcmin_1901_2020.nc"))

with open(METRICS) as f:
    m = json.load(f)
theta = {k: float(v["mean"]) for k, v in m["posterior"].items()}
ow = m["objective_weights"]
weights = {k: float(v) for k, v in ow["weights"][ow["primary_method"]].items()}

years = np.arange(1750, 2301)

# --- grid with the real gridded WHI baseline, exactly as the pipeline does ---
G = grid.build()
B_whi, cov, _ = whi.load_whi_field(G)
grid.set_baseline(B_whi, G)
tau = grid.tau_of(90.0, G)
P, B, area = G["P"], G["B"], G["area"]
land2d = G["land2d"]
print("WHI coverage : %.3f" % cov)
print("tau          : %.6f" % tau)
print("n_land cells : %d" % G["n_land"])

# --- population grid, aligned to the model's ascending-lat 720x360 frame ---
nc = netCDF4.Dataset(POP_NC, "r")
pop_lon = nc.variables["lon"][:]
pop_lat = nc.variables["lat"][:]
popc = nc.variables["popc"][-1].astype(np.float64)   # 2020 (last time slice)
nc.close()
assert np.allclose(pop_lon, G["lon"]), "population lon frame differs from model"
# HYDE lat is descending; the model lat is ascending -> flip the latitude axis.
assert pop_lat[0] > pop_lat[-1], "expected descending HYDE latitude"
popc = popc[::-1, :]
assert np.allclose(pop_lat[::-1], G["lat"]), "population lat frame differs from model"
pop_land = popc[land2d]                              # land-only, model cell order
world_total = float(popc.sum())
land_total = float(pop_land.sum())
print("HYDE 2020 world total : %.3f billion" % (world_total / 1e9))
print("on model land cells   : %.3f billion (%.1f%%)"
      % (land_total / 1e9, 100 * land_total / world_total))
print("pop > 0 land cells    : %d" % int((pop_land > 0).sum()))

# --- reference scales from the SSP2-4.5 posterior-mean run ---
ref = emulator.run_emulator(theta, years, ssp="ssp245")
scales = chs.reference_scales(ref)


def haf_both(out):
    """Area- and population-weighted HAF time series for one scenario."""
    sT, U = chs.tier_series(out, weights=weights, scales=scales)
    field = P[:, None] * sT[None, :] + B[:, None] + U[None, :]   # [n_land, n_time]
    habitable = field < tau
    haf_area = (area[:, None] * habitable).sum(0) / area.sum()
    haf_pop = (pop_land[:, None] * habitable).sum(0) / land_total
    return haf_area, haf_pop


def at(x, yr):
    return float(x[years == yr][0])


print("\n-- scenario table (area-weighted vs population-weighted) --")
print("%-8s %-6s %9s %9s %9s %9s" % ("SSP", "year", "HAF_area", "HAF_pop", "lost_area", "lost_pop"))
for ssp in data.SSPS:
    o = emulator.run_emulator(theta, years, ssp=ssp)
    ha, hp = haf_both(o)
    for yr in (2100, 2300):
        print("%-8s %-6d %9.4f %9.4f %9.4f %9.4f"
              % (ssp, yr, at(ha, yr), at(hp, yr),
                 1.0 - at(ha, yr), 1.0 - at(hp, yr)))

# present-day and preindustrial (all scenarios share the historical record)
o0 = emulator.run_emulator(theta, years, ssp="ssp245")
ha0, hp0 = haf_both(o0)
pi = (years >= 1750) & (years <= 1800)
print("\n-- baseline --")
print("PI   : area %.4f   pop %.4f" % (float(ha0[pi].mean()), float(hp0[pi].mean())))
print("2020 : area %.4f   pop %.4f" % (at(ha0, 2020), at(hp0, 2020)))

# people living on land that is habitable preindustrially but lost by 2100
print("\n-- newly exposed population by 2100 (relative to preindustrial) --")
sT_pi, U_pi = chs.tier_series(o0, weights=weights, scales=scales)
field_pi = P * float(sT_pi[pi].mean()) + B + float(U_pi[pi].mean())
hab_pi = field_pi < tau
for ssp in data.SSPS:
    o = emulator.run_emulator(theta, years, ssp=ssp)
    ha, hp = haf_both(o)
    field2100 = P * float(chs.tier_series(o, weights=weights, scales=scales)[0][years == 2100][0]) \
        + B + float(chs.tier_series(o, weights=weights, scales=scales)[1][years == 2100][0])
    hab2100 = field2100 < tau
    lost = hab_pi & ~hab2100
    print("  %-7s: %.3f billion people (%.1f%% of 2020 population)"
          % (ssp, pop_land[lost].sum() / 1e9,
             100.0 * pop_land[lost].sum() / land_total))
