const test=require('node:test');
const assert=require('node:assert/strict');
const M=require('../demo/model.js');
const p={gate:'X',t1:50,t2:80,duration:20};
test('physical condition and bounded input',()=>{
  for(const q of [{...p,t2:101},{...p,t1:0},{...p,duration:Infinity},{...p,t1:NaN},{...p,gate:'bad'}, {...p,duration:1001}])assert.throws(()=>M.calculate(q));
  assert.doesNotThrow(()=>M.calculate({...p,t2:100}));
});
test('six states agree with trace formula',()=>{
  for(const gate of ['X','H']){
    const r=M.calculate({...p,gate});
    assert.ok(Math.abs(r.stateFidelities.reduce((a,b)=>a+b,0)/6-r.fidelity)<1e-13);
    assert.ok(r.fidelity>0 && r.fidelity<1);
  }
});
test('zero time identity and ideal target',()=>{
  assert.deepEqual(M.propagate(p,0),[[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]]);
  assert.ok(Math.abs(M.ideal('X',[0,0,1])[2]+1)<1e-12);
  assert.ok(Math.abs(M.ideal('H',[0,0,1])[0]-1)<1e-12);
});
test('strong decay physical state',()=>{
  for(const gate of ['X','H']){
    const q={gate,t1:.01,t2:.01,duration:1000},r=M.calculate(q);
    for(const state of M.probes)assert.ok(Math.hypot(...M.apply(r.E,state))<=1+1e-11);
  }
});
test('short-time approximation and repeatability',()=>{
  const q={gate:'H',t1:200,t2:300,duration:10};
  const r=M.calculate(q);
  assert.ok(Math.abs(r.infidelity-r.firstOrder)<2e-9);
  assert.deepEqual(r,M.calculate(q));
});
