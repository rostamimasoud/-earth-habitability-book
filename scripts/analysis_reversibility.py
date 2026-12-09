"""Reversibility of committed habitability loss: peak-and-hold vs peak-and-decline.

Runs the calibrated emulator (posterior mean) forward under custom forcing and CO2
pathways that the released SSP tables do not provide. Not part of the package; a
standalone analysis that reproduces the reversibility numbers reported in the
manuscript.

Requires the pipeline output ``outputs/metrics.json`` (produced by a prior run of
``python -m eh_shallow.run``); that file is regenerated, not committed.

Scenario definitions, all sharing the historical record and the SSP5-8.5 rise to
2100:
  hold     - forcing and CO2 frozen at their 2100 values from 2100 to 2300
  reversal - forcing and CO2 decline linearly to preindustrial over 2100-2200,
             then held there to 2300
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

from eh_shallow import chs, data, emulator, grid, whi  # noqa: E402

METRICS = os.path.join(REPO, "outputs", "metrics.json")

with open(METRICS) as f:
    m = json.load(f)
theta = {k: float(v["mean"]) for k, v in m["posterior"].items()}
ow = m["objective_weights"]
weights = {k: float(v) for k, v in ow["weights"][ow["primary_method"]].items()}

years = np.arange(1750, 2301)

print("climate core  :", emulator.climate_core(years))
print("chemistry core:", emulator.chemistry_core())
print("theta         :", theta)
print("weights       :", {k: round(v, 3) for k, v in weights.items()})

# --- grid with the real gridded WHI baseline, exactly as the pipeline does ---
G = grid.build()
B_whi, cov, _ = whi.load_whi_field(G)
grid.set_baseline(B_whi, G)
print("WHI coverage  : %.3f" % cov)
print("tau           : %.6f" % grid.tau_of(90.0, G))
print("n_land cells  : %d" % G["n_land"])

# --- reference scales from the SSP2-4.5 posterior-mean run (pipeline standard) ---
ref = emulator.run_emulator(theta, years, ssp="ssp245")
scales = chs.reference_scales(ref)


def haf_of(out):
    sT, U = chs.tier_series(out, weights=weights, scales=scales)
    return chs.haf_ensemble(sT[None, :], U[None, :], years, 90)[0]


# --- sanity check: reproduce the published single-draw scenario HAF ---------
print("\n-- published scenarios (sanity) --")
for ssp in data.SSPS:
    o = emulator.run_emulator(theta, years, ssp=ssp)
    h = haf_of(o)
    print(f"  {ssp}: HAF 2100 = {h[years == 2100][0]:.4f}  2300 = {h[years == 2300][0]:.4f}")


def run_custom(erf, co2):
    """run_emulator with an explicit forcing/CO2 path (bypasses the SSP tables)."""
    if emulator._HAS_FAIR and emulator._uniform_annual(years):
        T, N = emulator._climate_fair(theta["ecs"], theta["gamma"], erf, len(years))
    else:
        T, N = emulator._climate_twobox(theta["ecs"], theta["gamma"], erf, years)
    flux_to_J = N * emulator.SECONDS_PER_YEAR * emulator.EARTH_AREA * emulator.OCEAN_FRAC
    ohc = np.cumsum(flux_to_J) / 1e21
    sst = 0.87 * T
    ph, omega = emulator.ocean_chemistry(co2, sst, full=emulator._HAS_PYCO2SYS)
    return {"year": years, "gmst": T, "ohc": ohc, "co2": co2,
            "ph": ph, "omega": omega, "sst": sst, "toa_imbalance": N}


erf_585 = data.total_erf(years, "ssp585")
co2_585 = data.co2_pathway(years, "ssp585")
i2100 = int(np.argmin(np.abs(years - 2100)))
i2200 = int(np.argmin(np.abs(years - 2200)))

# HOLD: freeze at 2100
erf_hold = erf_585.copy()
co2_hold = co2_585.copy()
erf_hold[i2100:] = erf_585[i2100]
co2_hold[i2100:] = co2_585[i2100]

# REVERSAL: decline to preindustrial (0 W m-2, 278 ppm) over 2100-2200, hold
erf_rev = erf_585.copy()
co2_rev = co2_585.copy()
m_dec = (years >= 2100) & (years <= 2200)
frac = (years[m_dec] - 2100) / 100.0
erf_rev[m_dec] = erf_585[i2100] * (1.0 - frac)
co2_rev[m_dec] = co2_585[i2100] * (1.0 - frac) + data.CO2_PI * frac
erf_rev[i2200:] = 0.0
co2_rev[i2200:] = data.CO2_PI

print("\n-- custom scenarios --")
for name, (erf, co2) in {"hold": (erf_hold, co2_hold),
                         "reversal": (erf_rev, co2_rev)}.items():
    o = run_custom(erf, co2)
    h = haf_of(o)
    gm = data.rebaseline(years, o["gmst"])
    print(f"  {name:8s}: HAF 2100/2200/2300 = "
          f"{h[years == 2100][0]:.4f} / {h[years == 2200][0]:.4f} / {h[years == 2300][0]:.4f}")
    print(f"          GMST 2100/2200/2300 = "
          f"{gm[years == 2100][0]:.2f} / {gm[years == 2200][0]:.2f} / {gm[years == 2300][0]:.2f} K")

# --- headline reversibility numbers ----------------------------------------
h_ref = haf_of(emulator.run_emulator(theta, years, ssp="ssp585"))
h_pi = float(np.mean(h_ref[(years >= 1750) & (years <= 1800)]))
print("\n-- headline --")
print("HAF preindustrial = %.4f" % h_pi)
print("HAF ssp585 2100   = %.4f" % h_ref[years == 2100][0])
print("HAF ssp585 2300   = %.4f" % h_ref[years == 2300][0])
