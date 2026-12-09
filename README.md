# Earth Habitability (scripts)

Code behind the book *Earth Habitability*, a multi-sphere perspective on our
changing planet, by Masoud Rostami and Li-Yun Fu (Springer monograph, shallow
time only, 1750 to 2300 CE). This repository holds the scripts. The manuscript
itself is not distributed here.

## Contents

- `eh_shallow/` — the habitability model (two-box energy-balance emulator,
  tempered SMC calibration, composite hazard score, habitable area fraction)
- `eh_shallow/released/` — released data fields (gridded water hazard field,
  land mask, classifier importances)
- `scripts/` — cluster setup and analysis scripts
- `tests/` — package tests
- `figtools/` — figure generation scripts
- `tools/` — build and checking scripts
- `environment.yml`, `pyproject.toml`, `requirements.txt` — environment

## Running the model

```bash
python -m eh_shallow.run --n-particles 400 --baseline auto --outdir outputs
PYTHONPATH=. python -m pytest tests/test_eh_shallow.py -q
```

The model downloads the observational series on first use and caches them in
`eh_shallow/_cache/`. The released data fields ship with the code, so the land
mask and the water hazard field need no download.
