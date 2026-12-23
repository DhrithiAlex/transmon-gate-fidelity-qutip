import unittest
import numpy as np
from scipy.linalg import expm
from transmon_fidelity.physics import collapse_ops,ideal_unitary
from transmon_fidelity.simulation import generator,PROBE_STATES,simulate_channel
from transmon_fidelity.fidelity import six_state_average,average_gate_fidelity

class TestFidelity(unittest.TestCase):
    def test_ideal(self):
        for g in ("X","H"):self.assertAlmostEqual(average_gate_fidelity(g,np.inf,np.inf),1,places=12)
    def test_replacement_and_depolarizing(self):
        r=np.diag([1.,0.]);I=np.eye(2)
        self.assertAlmostEqual(six_state_average(I,[r]*6),.5)
        for a in (0,.4,1):
            self.assertAlmostEqual(six_state_average(I,[a*r+(1-a)*I/2 for r in PROBE_STATES]),(1+a)/2)
    def test_idle_analytic(self):
        t=3.;T1=11.;T2=17.
        S=expm(t*generator(np.zeros((2,2)),collapse_ops(T1,T2)))
        def evolve(r):return (S@r.reshape(4,order="F")).reshape(2,2,order="F")
        self.assertAlmostEqual(evolve(np.diag([0.,1.]))[1,1].real,np.exp(-t/T1))
        self.assertAlmostEqual(evolve(np.ones((2,2))/2)[0,1].real,np.exp(-t/T2)/2)
    def test_states(self):
        for r in simulate_channel("X",10,15):
            self.assertAlmostEqual(np.trace(r).real,1)
            np.testing.assert_allclose(r,r.conj().T,atol=1e-12)
            self.assertGreaterEqual(np.linalg.eigvalsh(r).min(),-1e-12)
        with self.assertRaises(ValueError):collapse_ops(10,21)
    def test_optional_qutip(self):
        try:import qutip
        except ImportError:self.skipTest("QuTiP not installed")
        for g in ("X","H"):
            np.testing.assert_allclose(simulate_channel(g,40,60),simulate_channel(g,40,60,backend="qutip"),atol=2e-8)
