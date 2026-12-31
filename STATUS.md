# Development notes

GitHub records December 30, 2026 (UTC) as the creation date of this repository. Earlier commit dates include reconstructed milestones and cannot establish the original development timeline.

OpenAI Codex assisted with documentation and CI configuration. See the [workflow](.github/workflows/ci.yml) for the checks it runs and [GitHub Actions](https://github.com/MohitDesabathina/riskmatrix/actions/workflows/ci.yml) for results by commit. The [benchmark notes](BENCHMARK.md) describe the available measurements.

## Historical log

The entries below retain the original build notes. Pending tasks, local paths and packaging results reflect those runs. Some referenced files are outside this repository. Follow the [README](README.md) for current instructions.

# 13 · Building

Read approval row and portfolio. Checked for an existing project and completed the design self-review. Reusing platform tooling with isolated caches.

## Baseline

Hash-locked setup.bat online exited 0 with Numba 0.68.1 and NumPy 2.5.5. scripts/baseline.py exited 0. NumPy 30-run p50/p95/p99 were 28.210/38.676/75.307 ms for 9,500 rolling forecasts. Raw samples retained in docs/baseline.json. Target set before timing Numba.

## Integrated checks

verify.bat full exited 0 with 10 tests, including API validation, numerical invariants, settings corruption, contention and interrupted transactions. Chrome launched the real app twice and confirmed persisted keyboard edits. Inspected light desktop and dark mobile views from browser-z9tqc0j1. scripts/audit.py and npm audit reported zero findings. Retain the Starlette deprecation warning for the test client. scripts/measure.py exited 0 twice with different sampler sets. Nine model and storage checks passed before adding the API. Retained both results and added a setup-time binary dependency probe.

## Next action

Run scripts/release.ps1 -Online -StageBase ../../.. and compare the extracted copies. Hold for independent review.
