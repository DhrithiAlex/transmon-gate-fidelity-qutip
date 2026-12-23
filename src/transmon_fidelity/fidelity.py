import numpy as np
from .simulation import simulate_channel,PROBE_STATES
from .physics import ideal_unitary

def six_state_average(unitary,output_states):
    if len(output_states)!=6:raise ValueError("six Pauli eigenstate outputs required")
    # Pure ideal outputs: overlap is fidelity. Six Pauli eigenstates are a qubit 2-design.
    vals=[np.trace(unitary@rho@unitary.conj().T@out).real for rho,out in zip(PROBE_STATES,output_states)]
    return float(np.mean(vals))

def average_gate_fidelity(gate,T1,T2,backend="scipy",duration=None):
    return six_state_average(ideal_unitary(gate),simulate_channel(gate,T1,T2,backend=backend,duration=duration))
