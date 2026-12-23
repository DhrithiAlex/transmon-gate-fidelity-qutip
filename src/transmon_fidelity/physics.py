import numpy as np
GATE_DURATION_X=20.0
GATE_DURATION_H=30.0
X=np.array([[0,1],[1,0]],complex)
Z=np.diag([1.,-1.]).astype(complex)
SM=np.array([[0,1],[0,0]],complex)

def collapse_ops(T1,T2):
    '''Rates in inverse ns; coherence decay = 1/(2 T1)+gamma_phi.'''
    if T1<=0 or T2<=0 or np.isnan(T1) or np.isnan(T2) or T2>2*T1:
        raise ValueError("require T1,T2>0 and T2<=2*T1")
    gamma1=1/T1;gamma_phi=max(1/T2-gamma1/2,0.)
    return [np.sqrt(gamma1)*SM,np.sqrt(gamma_phi/2)*Z]

def ideal_unitary(gate):
    if gate=="X":return X
    if gate=="H":return (X+Z)/np.sqrt(2)
    raise ValueError("gate must be X or H")

def drive_hamiltonian(gate,duration):
    if not np.isfinite(duration) or duration<=0:raise ValueError("finite positive duration required")
    return np.pi*ideal_unitary(gate)/(2*duration)
