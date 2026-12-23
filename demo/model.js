/* Real affine Bloch propagator, no external dependencies. Node and browser. */
(function(root,factory){
  const api=factory();
  if (typeof module==='object' && module.exports) module.exports=api;
  else root.TransmonModel=api;
})(typeof globalThis==='undefined'?this:globalThis,function(){
  'use strict';
  const dim=4, I=()=>Array.from({length:dim},(_,i)=>Array.from({length:dim},(_,j)=>+(i===j)));
  const scale=(A,s)=>A.map(r=>r.map(x=>s*x));
  const add=(A,B)=>A.map((r,i)=>r.map((v,j)=>v+B[i][j]));
  const mul=(A,B)=>A.map(r=>B[0].map((_,j)=>r.reduce((s,v,k)=>s+v*B[k][j],0)));
  const norm=A=>Math.max(...A.map(r=>r.reduce((s,x)=>s+Math.abs(x),0)));
  function expm(A){
    // Scaling & squaring with Taylor series: scale infinity norm to <= 1/2.
    const n=norm(A);
    if(!Number.isFinite(n))throw Error('Nonfinite generator');
    const squarings=Math.max(0,Math.ceil(Math.log2(n/0.5)));
    const B=scale(A,2**(-squarings));
    let E=I(), term=I(), converged=false;
    for(let k=1;k<=64;k++){
      term=scale(mul(term,B),1/k); E=add(E,term);
      if(norm(term)<2e-17){converged=true;break;}
    }
    if(!converged)throw Error('Matrix exponential did not converge');
    for(let k=0;k<squarings;k++) E=mul(E,E);
    return E;
  }
  function validate(p){
    if(!['X','H'].includes(p.gate))throw Error('Choose X or H.');
    for(const k of ['t1','t2','duration']){
      if(typeof p[k]!=='number'||!Number.isFinite(p[k]))throw Error('All times must be finite.');
    }
    if(p.t1<0.01||p.t1>1000||p.t2<0.01||p.t2>1000)throw Error('T₁ and T₂ must be 0.01–1000 µs.');
    if(p.duration<1||p.duration>1000)throw Error('Pulse duration must be 1–1000 ns.');
    if(p.t2>2*p.t1)throw Error('Physical constraint: T₂ ≤ 2T₁.');
  }
  function axis(gate){return gate==='X'?[1,0,0]:[Math.SQRT1_2,0,Math.SQRT1_2];}
  function generator(p){
    validate(p);
    const [nx,,nz]=axis(p.gate), w=Math.PI/p.duration, g1=1/(1000*p.t1), g2=1/(1000*p.t2);
    return [[-g2,-w*nz,0,0],[w*nz,-g2,-w*nx,0],[0,w*nx,-g1,g1],[0,0,0,0]];
  }
  function propagate(p,t=p.duration){
    if(!Number.isFinite(t)||t<0||t>p.duration)throw Error('Time outside pulse.');
    return expm(scale(generator(p),t));
  }
  function apply(E,r){return E.slice(0,3).map(row=>row[3]+row.slice(0,3).reduce((s,v,j)=>s+v*r[j],0));}
  function ideal(gate,r,fraction=1){
    const n=axis(gate), angle=Math.PI*fraction,c=Math.cos(angle),s=Math.sin(angle);
    const dot=n.reduce((v,a,i)=>v+a*r[i],0), cross=[-n[2]*r[1],n[2]*r[0]-n[0]*r[2],n[0]*r[1]];
    return r.map((v,i)=>c*v+s*cross[i]+(1-c)*dot*n[i]);
  }
  const probes=[[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]];
  function calculate(p){
    const E=propagate(p), n=axis(p.gate);
    let tr=0;
    for(let i=0;i<3;i++) for(let j=0;j<3;j++) tr+=(2*n[i]*n[j]-(i===j?1:0))*E[i][j];
    const fidelity=0.5+tr/6;
    const stateFidelities=probes.map(r=>0.5*(1+ideal(p.gate,r).reduce((s,v,i)=>s+v*apply(E,r)[i],0)));
    // No blanket clipping; only roundoff at the stated precision is tolerated.
    if(!Number.isFinite(fidelity)||fidelity< -1e-10||fidelity>1+1e-10)throw Error('Unphysical numerical fidelity.');
    const gamma1=1/(1000*p.t1), gamma2=1/(1000*p.t2);
    return {fidelity,infidelity:1-fidelity,firstOrder:p.duration*(gamma1+2*gamma2)/6,gammaPhi:Math.max(0,gamma2-gamma1/2),E,stateFidelities};
  }
  return {calculate,propagate,apply,ideal,probes,validate,expm};
});
