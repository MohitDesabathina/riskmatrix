# RiskMatrix · Portfolio Risk

Estimate value at risk (VaR) and expected shortfall, then backtest the forecasts against held-out losses. Compare exception counts with the size and clustering of the losses that breached the threshold.

[Implementation](engine.py) · [Tests](tests/test_episodes.py) · [Specification](SPEC.md) · [Screenshot](docs/light.png) · [CI runs](https://github.com/MohitDesabathina/riskmatrix/actions/workflows/ci.yml)

[Regression test](https://github.com/MohitDesabathina/riskmatrix/blob/33734ecf8fe36850df28cb81aa1969a9b4cded92/tests/test_episodes.py#L7) · Compare isolated and consecutive breaches to see how the model counts episodes and their duration.

> **Project history.** Published on GitHub in December 2026. The commit history includes reconstructed milestones. [Development notes](STATUS.md) explain the dates and the scope of the tests.

Exception review covers all 1,500 out-of-sample days, including observations before the
recent chart. Only losses strictly above VaR count. Sort by severity, recency or the full
length of a consecutive run. Run length is descriptive in hindsight. It never enters
the forecast or the tests. Expected shortfall is a conditional mean, not a loss limit.

## Local installation

On Windows x64 run setup.bat online then run.bat. Open http://127.0.0.1:8813/ and stop with Ctrl+C. Run verify.bat fast or verify.bat full. For macOS use sh setup.sh online, sh run.sh and sh verify.sh full. Both macOS targets are unverified and depend on compatible wheels. Full checks require Chrome for the DevTools pipe. Node 24.22.3 and the browser build dependencies are installed locally by setup.

For offline setup copy .tools/cache/runtime and .tools/cache/wheels, the Node distribution archive in .tools and .tools/npm/_cacache from a verified installation on the same platform into matching paths in a fresh extraction and pass offline to setup. Setup verifies the archive before extraction, builds a virtual environment and installs from a hash-locked wheel cache. Run the PowerShell 7 release script from the project directory with -Online -StageBase followed by a short existing staging path for clean source checks. It retains fresh installations, stage logs and hashes under .runtime.

Only save synthetic settings. Settings live in .runtime/scenario.db. Keep the loopback server private. Anyone with local access can modify settings. If a save conflicts, reload before retrying. Preserve a damaged settings file and use a fresh directory for recovery.

## Experiment

Choose equity weight, seed, confidence in parts per thousand and an even path count. Calculate or save the scenario. Rates, credit and gold split the remaining weight 45/35/20. All returns and loss rates are synthetic. The trailing Gaussian backtest uses 500 days of prior data on each of 1,500 forecast dates. The exceedance residual and limitations are described in SPEC.md. Tables can scroll horizontally on phones. No capital or regulatory conclusions.
