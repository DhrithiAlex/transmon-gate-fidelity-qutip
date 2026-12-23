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
