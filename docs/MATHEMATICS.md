# Mathematical model: single-qubit transmon gate fidelity

## 1. Physical reduction and assumptions

A transmon derives from the Cooper-pair-box Hamiltonian
$H=4E_C(\hat n-n_g)^2-E_J\cos\hat\varphi$. A large $E_J/E_C$ suppresses charge dispersion while leaving finite anharmonicity [1]. This project **does not solve that multilevel Hamiltonian**. It assumes selective driving of the two lowest levels, a rotating frame, a constant resonant effective drive, a zero-temperature Markovian relaxation channel and independent pure dephasing. Set $\hbar=1$; durations are in ns, inverse time rates in ns⁻¹. Browser coherence inputs are µs and converted to ns.

For a target $U\in\{X,H\}$, $H=(X+Z)/\sqrt2$ denotes the Hadamard gate (not the drive Hamiltonian). Both target unitaries square to identity. Let $\mathbf n_X=(1,0,0)$, $\mathbf n_H=(1,0,1)/\sqrt2$. For a pulse of duration $\tau$,

$$
H_d=\frac{\pi}{2\tau}\,\mathbf n\cdot\boldsymbol\sigma.
$$

Then $e^{-iH_d\tau}=-i\mathbf n\cdot\boldsymbol\sigma=-iU$, so the isolated pulse implements the target up to a global phase. Changing $\tau$ changes the drive amplitude while retaining the same target. The effective Hadamard is a tilted-axis drive assumption, not a prescribed calibrated microwave waveform.

## 2. Dissipative dynamics

The GKSL/Lindblad equation [2,3] is

$$
\dot\rho=-i[H_d,\rho]+\sum_{k=1,\phi}
\left(L_k\rho L_k^\dagger-\tfrac12\{L_k^\dagger L_k,\rho\}\right),
$$

with $\sigma_-=|0\rangle\langle 1|$, $L_1=\sqrt{\gamma_1}\sigma_-$, $L_\phi=\sqrt{\gamma_\phi/2}Z$, $\gamma_1=1/T_1$, and

$$\gamma_2=1/T_2=\gamma_1/2+\gamma_\phi.$$

The factor of one-half in the dephasing collapse-operator coefficient is essential: $\mathcal D[Z]\rho$ doubles the decay of the off-diagonal entries. Nonnegative $\gamma_\phi$ requires $0<T_2\le2T_1$. The model permits infinite coherence times in the Python ideal-limit test, but the browser deliberately accepts finite bounded times only. Complete positivity and trace preservation follow from the finite-dimensional GKSL generator with nonnegative rates and Hermitian Hamiltonian.

Without drive the solution is $\rho_{11}(t)=e^{-t/T_1}\rho_{11}(0)$ and $\rho_{01}(t)=e^{-t/T_2}\rho_{01}(0)$; this independently checks the collapse-operator convention.

## 3. Two equivalent propagators

For column-major vectorization, $\operatorname{vec}(A\rho B)=(B^T\otimes A)\operatorname{vec}(\rho)$. The SciPy engine evaluates

$$
\mathcal L=-i(I\otimes H_d-H_d^T\otimes I)+
\sum_k\left(L_k^*\otimes L_k-
\tfrac12[I\otimes L_k^\dagger L_k+(L_k^\dagger L_k)^T\otimes I]\right),
\quad \operatorname{vec}\rho(t)=e^{t\mathcal L}\operatorname{vec}\rho(0).
$$

For the browser, set $\rho=(I+\mathbf r\cdot\boldsymbol\sigma)/2$, $\mathbf r=(x,y,z)^T$. Commutation of Pauli matrices gives the drive term $\Omega\mathbf n\times\mathbf r$, with $\Omega=\pi/\tau$. Relaxation and dephasing contribute $(-\gamma_2 x,-\gamma_2 y,-\gamma_1z+\gamma_1)$. Thus

$$
\frac{d}{dt}
\begin{pmatrix}x\\y\\z\\1\end{pmatrix}
=G\begin{pmatrix}x\\y\\z\\1\end{pmatrix},\qquad
G=\begin{pmatrix}
-\gamma_2&-\Omega n_z&0&0\\
\Omega n_z&-\gamma_2&-\Omega n_x&0\\
0&\Omega n_x&-\gamma_1&\gamma_1\\
0&0&0&0
\end{pmatrix}.
$$

Exponentiation yields $e^{tG}=\begin{pmatrix} A(t)&\mathbf b(t)\\0&1\end{pmatrix}$, so $\mathbf r(t)=A(t)\mathbf r(0)+\mathbf b(t)$. The augmented fourth component preserves the non-unital translation from relaxation; omitting it gives wrong individual outputs. The JavaScript matrix exponential uses a Taylor series scaled to infinity norm at most 1/2, then squaring, without a time-stepping approximation. Given the scaling, the absolute norm of the omitted tail after term $m$ is bounded by the exponential series for a scalar of norm 1/2. Floating-point error is assessed separately by the cross-language comparison, not inferred from that truncation bound.

## 4. Average gate fidelity

For a pure input $\mathbf r$, the ideal target output is $R\mathbf r$, where the π rotation matrix is $R=2\mathbf n\mathbf n^T-I$. The overlap of the actual output with the ideal pure output is

$$F(\mathbf r)=\frac12\left[1+(R\mathbf r)^T(A\mathbf r+\mathbf b)\right].$$

The uniformly distributed Bloch vector has $\langle\mathbf r\rangle=0$ and $\langle\mathbf r\mathbf r^T\rangle=I/3$. The average over the six Pauli eigenstates $\{\pm\mathbf e_x,\pm\mathbf e_y,\pm\mathbf e_z\}$ has the same moments. Therefore the exact Haar average [4] is

$$
\boxed{F_{\rm avg}=\frac12+\frac16\operatorname{tr}(R^T A(\tau))
=\frac16\sum_{\mathbf r\in\{\pm\mathbf e_x,\pm\mathbf e_y,\pm\mathbf e_z\}}F(\mathbf r).}
$$

The translation cancels in the average, **not** in individual overlaps. The quantity is already average gate fidelity, not entanglement fidelity; applying the entanglement-fidelity conversion again would be incorrect.

## 5. Short-pulse error estimate

In the interaction picture of the ideal drive, the first-order error matrix is the integral of a rotated damping matrix $D=\operatorname{diag}(-\gamma_2,-\gamma_2,-\gamma_1)$. Its trace is invariant under rotation, giving

$$1-F_{\rm avg}=\frac{\tau}{6}(\gamma_1+2\gamma_2)+O((\tau\max(\gamma_1,\gamma_2))^2).$$

This holds for the stated model with $\tau/T_1,\tau/T_2\ll1$, regardless of whether the ideal π axis is X or the tilted Hadamard axis. It is not a rigorous bound on arbitrary pulses. The browser plots this estimate separately from the computed propagator; in strong damping it can exceed one and is not clipped.

## 6. Numerical verification and limitations

Run the Python unit tests, Node tests and $\texttt{scripts/verify_browser_model.py}$ as documented in the README. The latter independently compares complex SciPy and real JavaScript affine maps at endpoints and 37% of the pulse, their Haar average and all six overlaps, and checks the normalized Choi matrix for complete positivity and its output partial trace for trace preservation. The test samples are finite, not an exhaustive correctness guarantee. See the JSON result and validation notes.

This is a decoherence-only educational simulator and diagnostic planning tool. Real transmon fidelity depends on leakage, finite anharmonicity, pulse distortion, control error, Hamiltonian calibration, thermal excitation, correlated or non-Markovian noise, readout and experimental uncertainty. The model's outputs must not be interpreted as measured fidelity or a hardware performance prediction. No quantum advantage or original theorem is claimed.

## References

1. J. Koch et al., *Charge-insensitive qubit design derived from the Cooper pair box*, Phys. Rev. A 76, 042319 (2007), [arXiv:cond-mat/0703002](https://arxiv.org/abs/cond-mat/0703002).
2. G. Lindblad, *On the generators of quantum dynamical semigroups*, Commun. Math. Phys. 48, 119–130 (1976), [DOI](https://doi.org/10.1007/BF01608499).
3. V. Gorini, A. Kossakowski and E. C. G. Sudarshan, *Completely positive dynamical semigroups of N-level systems*, J. Math. Phys. 17, 821 (1976), [DOI](https://doi.org/10.1063/1.522979).
4. M. A. Nielsen, *A simple formula for the average gate fidelity of a quantum dynamical operation*, Phys. Lett. A 303, 249–252 (2002), [arXiv:quant-ph/0205035](https://arxiv.org/abs/quant-ph/0205035).

The model and derivations explain established methods; the contribution of this repository is an implementation, reproducibility checks, and interactive educational demonstration. Generative AI assistance was used in code, documentation and numerical review; the author is responsible for review of the final repository.
