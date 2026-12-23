import unittest
import numpy as np
from scipy.linalg import expm
from transmon_fidelity.physics import collapse_ops, drive_hamiltonian, ideal_unitary
from transmon_fidelity.simulation import generator,PROBE_STATES,simulate_channel
from transmon_fidelity.fidelity import average_gate_fidelity
class TestExtended(unittest.TestCase):
    def test_variable_duration_ideal(self):
        for gate in ("X","H"):
            for t in (1,20,1000):
                self.assertAlmostEqual(average_gate_fidelity(gate,np.inf,np.inf,duration=t),1,places=12)
    def test_invalid_coherence_and_duration(self):
        for t1,t2 in [(1,2.00001),(1,np.inf),(0,1),(np.nan,1)]:
            with self.assertRaises(ValueError):collapse_ops(t1,t2)
        for t in (0,-1,np.inf,np.nan):
            with self.assertRaises(ValueError):drive_hamiltonian("X",t)
    def test_first_order(self):
        for gate in ("X","H"):
            t=10.;T1=200000.;T2=300000.
            leading=t*(1/T1+2/T2)/6
            exact=1-average_gate_fidelity(gate,T1,T2,duration=t)
            self.assertLess(abs(leading-exact),2e-9)
    def test_complete_positivity(self):
        for gate in ("X","H"):
            S=expm(30*generator(drive_hamiltonian(gate,30),collapse_ops(5,3)))
            def evolve(a):return (S@a.reshape(4,order="F")).reshape(2,2,order="F")
            J=np.block([[evolve(np.eye(2)[[i]].T@np.eye(2)[[j]]) for j in range(2)] for i in range(2)])/2
            np.testing.assert_allclose(J,J.conj().T,atol=1e-12)
            self.assertGreaterEqual(np.linalg.eigvalsh(J).min(),-1e-12)
            np.testing.assert_allclose(np.trace(J.reshape(2,2,2,2),axis1=1,axis2=3),np.eye(2)/2,atol=1e-12)
