# Local benchmark

Run .venv/Scripts/python.exe scripts/baseline.py and scripts/measure.py from the root in single-threaded BLAS mode. Raw measurements and host metadata in docs. A 10,000-day synthetic panel yields 9,500 rolling forecasts. Median NumPy 28.210 ms over 30 runs. Initial Numba first call 2.330 s including compilation in docs/raw.json. Final warmed Numba p50/p95/p99 0.150/0.315/0.528 ms across 30 runs in docs/stratified.json. Maximum absolute forecast difference 4.51e-17. Full 2,000-day model including EVT and 24 replications per sampler measured 187.57/232.36/247.67 ms over 30 seeds.

Plain divided by antithetic variance was 0.414 for VaR and 0.700 for ES. Stratification produced ratios of 4614 and 773 respectively. These ratios are sensitive to sample size and quantile alignment with strata, especially for a one-dimensional inverse transform.

Use a disposable working copy for a rerun. `scripts/baseline.py` writes [baseline.json](docs/baseline.json) and `scripts/measure.py` writes [stratified.json](docs/stratified.json). Both overwrite tracked snapshots. The earlier [raw.json](docs/raw.json) is a separate run. NumPy uses linear interpolation for the reported percentiles.
