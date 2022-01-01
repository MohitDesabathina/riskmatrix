# RiskMatrix · synthetic market risk

NumPy, Numba, FastAPI and React on loopback. Simulate four correlated exposures with Student-t innovations and alternating volatility regimes. All results are one-day loss estimates, expressed in percent of current value. No real portfolio, capital or trading decisions.

## Acceptance

1. Compare exact-mass historical VaR and ES, Gaussian parametric estimates, covariance-matched Student-t Monte Carlo, and generalized Pareto peaks-over-threshold tails. Expose confidence, seed, equity share and scenario size. Use deterministic antithetic pairs, compare independent replications with equal simulation budgets and report observed variance ratios even if they disappoint. No promise of improvement.
2. Report analytical Gaussian marginal and Euler component VaR and ES. Verify sums, finite differences and signs. Provide several joint stress vectors, total loss and factor attribution. Identify covariance or tail-fit failures and heavy-tail shape estimates incompatible with finite ES.
3. Walk through trailing 500-day windows, forecast the next day and compare breaches to predicted probabilities. Report Kupiec likelihood ratio, Christoffersen independence and combined conditional coverage with boundary cases flagged. Backtest the mean of ES minus VaR minus positive excess loss divided by the tail probability. This identification residual has expectation zero for a calibrated continuous VaR/ES pair, uses all dates and measures tail severity. Use Bartlett HAC errors and an asymptotic two-sided z test. It assesses unconditional joint calibration, cannot isolate ES error when VaR is wrong, and has limited power with few breaches. [Nolde and Ziegel](https://arxiv.org/abs/1608.05498) [Christoffersen](https://users.ssc.wisc.edu/~behansen/718/Christoffersen1998.pdf)
4. Validate against known distributions, zero/rare breach sequences, synthetic shifts and portfolio conservation. Establish a measured NumPy baseline before setting a Numba timing target for the same rolling forecasts. The measured NumPy median was 28.210 ms. Target warmed median below 14 ms on the same data. Separate first compilation. Record hardware and raw samples.
5. Keyboard-editable, dark and mobile dashboard with scenario persistence. Loopback, origin and size checks. Test input failures, SQLite transactions, corruption, concurrent revisions, launcher restart and forced interruption. Include archive digests, wheel and npm locks, audit and license records, scripts for both platforms and fresh Windows source checks under 60 s for fast mode.

## Self-review

Use positive loss signs consistently. ES must be at least VaR even for fractional tail sizes. Student-t scale and covariance are different. No future rows enter rolling forecasts. Regime shifts violate simple stationary assumptions. Explain failed backtests, report sample counts and avoid extrapolating synthetic performance.
