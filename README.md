# Single-qubit transmon gate fidelity

A synthetic two-level rotating-frame Lindblad model for X and Hadamard pulses. No leakage levels or hardware calibration data are included. Times are ns. Relaxation uses sqrt(1/T1) sigma_minus, pure dephasing uses sqrt(gamma_phi/2) Z with gamma_phi=1/T2−1/(2T1); require 0<T2≤2T1. The propagator is computed by a 4×4 Liouvillian exponential in SciPy; optional QuTiP mesolve provides an independent backend.

Average gate fidelity is the mean overlap of the six Pauli eigenstate outputs with ideal outputs. These states form a qubit projective 2-design. This quantity is already the Haar average; it must not be converted again from entanglement fidelity. The old four-probe calculation and old figures are superseded.

Install `python -m pip install -e .`; run `transmon-fidelity` and `python -m unittest discover -s tests -v`. For the QuTiP parity check install `python -m pip install -e '.[qutip]'`. The tests cover ideal gates, replacement and depolarizing limits, analytic idle T1/T2 decay and CPTP behavior. QuTiP parity requires optional dependency. No claim of device accuracy beyond the stated model.
