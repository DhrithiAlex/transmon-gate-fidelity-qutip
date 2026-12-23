"""Cross-check the dependency-free browser engine against complex SciPy dynamics."""
import json
from pathlib import Path
import subprocess
import numpy as np
from scipy.linalg import expm
from transmon_fidelity.physics import drive_hamiltonian, collapse_ops, ideal_unitary
from transmon_fidelity.simulation import generator, PROBE_STATES, X, Y, Z, I
from transmon_fidelity.fidelity import six_state_average

ROOT=Path(__file__).resolve().parents[1]
P=[X,Y,Z]
def propagate(S,r):
    return (S@r.reshape(4,order="F")).reshape(2,2,order="F")

def affine(S):
    basis=[I,*P]
    R=np.array([[np.trace(a@propagate(S,b)).real/2 for b in basis] for a in basis])
    order=[1,2,3,0]
    return R[np.ix_(order,order)]

def check():
    rng=np.random.default_rng(20261223)
    cases=[]
    for gate in ("X","H"):
        for t1,t2,duration in [(50,80,20),(50,80,30),(.01,.01,1000),(1000,1000,1),(.01,.02,1000),(1000,.01,1000),(20,40,1),(50,100,1000)]:
            cases.append(dict(gate=gate,t1=t1,t2=t2,duration=duration))
        for _ in range(80):
            t1=float(10**rng.uniform(-2,3))
            t2=float(10**rng.uniform(-2,np.log10(min(2*t1,1000))))
            duration=float(10**rng.uniform(0,3))
            cases.append(dict(gate=gate,t1=t1,t2=t2,duration=duration))
    runner="""const fs=require('node:fs'),m=require('./demo/model.js');const cases=JSON.parse(fs.readFileSync(0,'utf8'));process.stdout.write(JSON.stringify(cases.map(p=>({result:m.calculate(p),partial:m.propagate(p,.37*p.duration)}))));"""
    actual=json.loads(subprocess.run(["node","-e",runner],input=json.dumps(cases),text=True,capture_output=True,check=True,cwd=ROOT).stdout)
    err={"affine_max_abs":0.,"partial_affine_max_abs":0.,"fidelity_max_abs":0.,"six_probe_max_abs":0.}
    min_eig=1.;tp_error=0.
    for p,out in zip(cases,actual):
        t=p["duration"];H=drive_hamiltonian(p["gate"],t)
        L=generator(H,collapse_ops(1000*p["t1"],1000*p["t2"]))
        S=expm(t*L); S_mid=expm(.37*t*L)
        E=affine(S);r=out["result"]
        U=ideal_unitary(p["gate"]); outputs=[propagate(S,q) for q in PROBE_STATES]
        f=six_state_average(U,outputs)
        overlap=[float(np.trace(U@q@U.conj().T@o).real) for q,o in zip(PROBE_STATES,outputs)]
        errors=[np.max(np.abs(E-np.array(r["E"]))),np.max(np.abs(affine(S_mid)-np.array(out["partial"]))),abs(f-r["fidelity"]),np.max(np.abs(np.array(overlap)-r["stateFidelities"]))]
        for key,value in zip(err,errors):err[key]=max(err[key],float(value))
        # Full map check rather than positivity on six probes alone.
        J=np.block([[propagate(S,np.eye(2)[[i]].T@np.eye(2)[[j]]) for j in range(2)] for i in range(2)])/2
        min_eig=min(min_eig,float(np.linalg.eigvalsh((J+J.conj().T)/2).min()))
        tp_error=max(tp_error,float(np.max(np.abs(np.trace(J.reshape(2,2,2,2),axis1=1,axis2=3)-I/2))))
    assert max(err.values())<2e-10,err
    assert min_eig>=-2e-10 and tp_error<2e-10,(min_eig,tp_error)
    return dict(seed=20261223,cases=len(cases),gate_types=["X","H"],t1_t2_us=[.01,1000],duration_ns=[1,1000],absolute_tolerance=2e-10,**err,choi_min_eigenvalue=min_eig,trace_preservation_max_abs=tp_error)
if __name__=="__main__":
    print(json.dumps(check(),indent=2))
