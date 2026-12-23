# Transmon Gate Fidelity Lab

![Model-generated cover showing decoherence-limited X-gate infidelity over relaxation and coherence times](assets/transmon-cover.png)

A reproducible, interactive simulation of single-qubit transmon gate fidelity under relaxation and pure dephasing. The project translates a two-level Lindblad model into both a Python scientific implementation and a dependency-free browser simulator.

**Scope:** synthetic, decoherence-limited model. No laboratory data, hardware calibration, multilevel leakage or experimentally measured fidelity.

## Explore the model

Open [demo/index.html](demo/index.html) from a local checkout, or start a local static server:

```bash
python -m http.server 8765 --directory demo
```

Navigate to <http://localhost:8765>. No external APIs, dependencies or accounts are needed for the browser demo (the server merely serves files).

- Compare X and Hadamard target gates.
- Vary pulse duration, T₁ and T₂ while respecting T₂ ≤ 2T₁.
- Inspect ideal and dissipative Bloch trajectories, state-resolved overlaps and the exact average infidelity vs duration.
- Compare with the first-order short-time approximation and export the complete numerical run as JSON.

The drive is rescaled when pulse duration changes. Time units are explicit (µs for coherence times, ns for pulses). The simulator is not deployed publicly yet; the local HTML is the executable companion.

## Mathematical foundations and results

[Full derivation, model assumptions and references](docs/MATHEMATICS.md) · [Verification record](VALIDATION.md) · [Cross-language numerical results](docs/browser_verification.json)

The Python engine uses the complex 4×4 column-major Liouvillian exponential. The browser independently implements the real affine Bloch propagator, including the relaxation-induced translation. Six Pauli eigenstate overlaps exactly reproduce the Haar average for this trace-preserving qubit channel.

Representative parameters: T₁ = 50 µs, T₂ = 80 µs.

| Target | Pulse duration | Model average fidelity | Model infidelity |
|---|---:|---:|---:|
| X | 20 ns | 99.985002% | 1.49977 × 10⁻⁴ |
| Hadamard | 30 ns | 99.977505% | 2.24948 × 10⁻⁴ |

These are computed model values, not measurements. Comparing the two gates at different durations does not establish that one gate is intrinsically more accurate.

## Reproduce

Python 3.12 and Node.js 20+ are recommended. The local verification used NumPy 2.3.5, SciPy 1.17.0, Matplotlib 3.10.8 and Node.js 24.

```bash
python -m pip install numpy==2.3.5 scipy==1.17.0 matplotlib==3.10.8
python -m pip install -e . --no-deps
python -m unittest discover -s tests -v
node --test tests/browser_model.test.cjs
python scripts/verify_browser_model.py
python scripts/make_cover.py
transmon-fidelity
```

For the independent QuTiP parity check, additionally install the optional backend with `python -m pip install -e '.[qutip]'` and rerun the Python suite. See the CI evidence in VALIDATION.md. The cover is generated from the scientific model; it is not a stock illustration. To generate a single self-contained offline HTML file, use `python scripts/build_standalone.py transmon-lab.html`. The current CI includes the optional Chromium smoke test. The software is MIT-licensed (see LICENSE).

## Scientific boundaries

The transmon is approximated by a driven two-level system with zero-temperature Markovian relaxation and pure dephasing. Real-device accuracy requires finite-anharmonicity/leakage modelling, calibrated control pulses, thermal populations, noise characterization and experimental validation. This is an implementation of established physics, not a claim of a novel fidelity theorem. Generative AI assistance was used in code, documentation and numerical review.

**Author:** Dhrithi Maria


### Browser access and single-file fallback (v0.2.1 interface)

Open `demo/index.html` in a normal JavaScript-enabled browser, or download `demo/standalone.html` and open it directly (no local server). Some document/file previews block JavaScript and can display the controls without running the engine. A startup notice distinguishes that case. Decimal pulse durations, numerical results independent of plotting, invalid inputs, and the standalone Run button are checked by the browser smoke test. Regenerate the standalone version using `python scripts/build_standalone.py`. The physical model remains unchanged.
