# Numerical validation (23 December 2026)

4 core tests passed; optional QuTiP parity skipped (dependency unavailable). Numerical model is SciPy Liouvillian plus optional QuTiP.

Python 3.12; local dependencies: NumPy 2.3.5, SciPy 1.17.0; where used scikit-learn 1.8.0 and Matplotlib 3.10.8. Reproduce in a fresh environment:

```bash
pip install numpy==2.3.5 scipy==1.17.0 matplotlib==3.10.8
python -m pip install -e . --no-deps
python -m unittest discover -s tests -v
```

Validation is conditional on the mathematical model and test set; not hardware validation or independent peer review. Historical outputs from the old version are superseded.

## GitHub Actions backend verification

The complete second test run passed **5/5 tests, with no skips**, including SciPy–QuTiP channel-output parity for both X and H gates at the tested T1/T2 values (absolute tolerance 2e-8). The first run without QuTiP passed four core tests and skipped the optional backend check. The runner installed QuTiP 5.4.0 and SciPy 1.18.1 for the second run. [CI evidence](https://github.com/DhrithiAlex/transmon-gate-fidelity-qutip/actions/runs/51354802190) (tested commit `ffeb25656fb50bd766e493a29cf01659850d279b`). This confirms software parity for the tested cases, not device fidelity or hardware verification.

## Version 0.2 scientific and browser-model verification

23 December 2026. A second implementation based on the real affine Bloch matrix (see docs/MATHEMATICS.md) was evaluated against the complex SciPy Liouvillian. Tests sampled 176 bounded, physical X/H configurations (including strong-dephasing boundaries), seeded 20261223, with separate endpoint and partial-pulse comparisons. Results from Python 3.12.16 / NumPy 2.3.5 / SciPy 1.17.0 / Node.js 24.24.0:

| Check | Result |
| --- | ---: |
| Endpoint affine map maximum absolute difference | 9.881e-15 |
| 37% pulse affine map maximum absolute difference | 2.032e-14 |
| Average fidelity maximum absolute difference | 1.499e-15 |
| Six overlaps maximum absolute difference | 4.913e-15 |
| Minimum normalized Choi eigenvalue (SciPy) | 4.044e-08 |
| Output partial-trace error maximum (SciPy) | 1.166e-15 |

The comparison tolerance was 2e-10. See docs/browser_verification.json and scripts/verify_browser_model.py. The expanded local Python suite ran nine tests: eight passed, one optional QuTiP test was skipped because the local dependency is unavailable. The five Node regression tests passed. The earlier separate GitHub Actions backend result is recorded above. The new CI workflow reruns the extended tests with the optional QuTiP backend.

The full SciPy heatmap was regenerated and the README cover is produced directly from the same model. Default X and H model fidelities at T1=50 us, T2=80 us, 20 and 30 ns respectively are 0.999850022810159 and 0.9997750516476128.

A Chromium desktop/mobile smoke test script is included in CI; the local Chromium executable was unavailable and the private live preview could not connect. Local browser interaction was therefore not verified in this environment. No claim is made about cross-browser or real-device performance. The browser engine itself was run independently in Node. See CI for the complete current revision's results.

The tests cover selected physical cases, not a proof of absence of bugs for arbitrary inputs. No hardware validation, independent peer review or quantum advantage is claimed.
