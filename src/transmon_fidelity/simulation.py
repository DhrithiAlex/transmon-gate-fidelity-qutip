import numpy as np
from scipy.linalg import expm
from .physics import collapse_ops,drive_hamiltonian,GATE_DURATION_X,GATE_DURATION_H,X,Z
I=np.eye(2,dtype=complex)
Y=np.array([[0,-1j],[1j,0]])
PROBE_STATES=[(I+s*a)/2 for a in (X,Y,Z) for s in (1,-1)]

def generator(H,c_ops):
    '''Column-major vectorization of the Lindblad master equation.'''
    L=-1j*(np.kron(I,H)-np.kron(H.T,I))
    for c in c_ops:
        a=c.conj().T@c
        L+=np.kron(c.conj(),c)-(np.kron(I,a)+np.kron(a.T,I))/2
    return L

def simulate_channel(gate,T1,T2,n_steps=200,backend="scipy",duration=None):
    if duration is None:duration=GATE_DURATION_X if gate=="X" else GATE_DURATION_H
    H=drive_hamiltonian(gate,duration);cs=collapse_ops(T1,T2)
    if backend=="scipy":
        S=expm(duration*generator(H,cs))
        return [(S@r.reshape(4,order="F")).reshape(2,2,order="F") for r in PROBE_STATES]
    if backend=="qutip":
        import qutip as qt
        return [qt.mesolve(qt.Qobj(H),qt.Qobj(r),np.linspace(0,duration,n_steps),
            c_ops=[qt.Qobj(c) for c in cs], options={"rtol":1e-10,"atol":1e-12}).states[-1].full() for r in PROBE_STATES]
    raise ValueError("backend must be scipy or qutip")
