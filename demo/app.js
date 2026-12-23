(function(){
'use strict';
const $=id=>document.getElementById(id),M=globalThis.TransmonModel,colors=['#2774b8','#c37527','#07867e'];
if(!M){$("status").textContent="The model script did not load. Reload this page in a normal browser.";return;}
let completed=null, dirty=false;
const params=()=>({gate:$('gate').value,t1:$('t1').valueAsNumber,t2:$('t2').valueAsNumber,duration:$('duration').valueAsNumber});
function graph(canvas,series,{xmin,xmax,ymin,ymax,xlabel,ylabel,marker=null,formatY=v=>v.toFixed(1),formatX=v=>Number(v.toPrecision(3)).toString()}){
  const box=canvas.getBoundingClientRect(),w=Math.max(240,box.width),h=Math.max(180,box.height),dpr=window.devicePixelRatio||1;
  canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);
  const c=canvas.getContext('2d');if(!c)return;c.scale(dpr,dpr);
  const pad={l:68,r:16,t:14,b:42},pw=w-pad.l-pad.r,ph=h-pad.t-pad.b;
  const X=x=>pad.l+(x-xmin)/(xmax-xmin)*pw,Y=y=>pad.t+(ymax-y)/(ymax-ymin)*ph;
  c.lineWidth=1;c.font='11px system-ui';c.fillStyle='#627382';c.strokeStyle='#dce4e7';
  for(let i=0;i<=4;i++){const y=ymin+(ymax-ymin)*i/4,py=Y(y);c.beginPath();c.moveTo(pad.l,py);c.lineTo(w-pad.r,py);c.stroke();c.textAlign='right';c.textBaseline='middle';c.fillText(formatY(y),pad.l-8,py);}
  for(let i=0;i<=4;i++){const x=xmin+(xmax-xmin)*i/4,px=X(x);c.beginPath();c.moveTo(px,pad.t);c.lineTo(px,h-pad.b);c.stroke();c.textBaseline='top';c.textAlign='center';c.fillText(formatX(x),px,h-pad.b+6);}
  c.textAlign='center';c.textBaseline='bottom';c.fillText(xlabel,pad.l+pw/2,h-1);
  c.save();c.translate(12,pad.t+ph/2);c.rotate(-Math.PI/2);c.textBaseline='top';c.fillText(ylabel,0,0);c.restore();
  c.save();c.beginPath();c.rect(pad.l,pad.t,pw,ph);c.clip();
  for(const s of series){c.strokeStyle=s.color;c.lineWidth=s.dash?1.4:2.1;c.setLineDash(s.dash?[5,4]:[]);c.beginPath();s.points.forEach(([x,y],i)=>i?c.lineTo(X(x),Y(y)):c.moveTo(X(x),Y(y)));c.stroke();}
  if(marker){c.setLineDash([]);c.fillStyle='#102d41';c.beginPath();c.arc(X(marker[0]),Y(marker[1]),4,0,Math.PI*2);c.fill();}
  c.restore();c.setLineDash([]);
}
function display(){
  if(!completed)return;
  const {p,trajectory,sweep,r}=completed;
  const seq=[];for(let i=0;i<3;i++){seq.push({color:colors[i],points:trajectory.map(a=>[a.t,a.ideal[i]]),dash:true},{color:colors[i],points:trajectory.map(a=>[a.t,a.noisy[i]])});}
  graph($('trajectory'),seq,{xmin:0,xmax:p.duration,ymin:-1.05,ymax:1.05,xlabel:'Pulse time (ns)',ylabel:'Bloch component',formatY:v=>v.toFixed(2)});
  const hi=Math.max(...sweep.map(a=>Math.max(a.infidelity,a.firstOrder)),r.infidelity,1e-12)*1.08;
  graph($('sweep'),[{color:colors[1],dash:true,points:sweep.map(a=>[a.duration,a.firstOrder])},{color:colors[2],points:sweep.map(a=>[a.duration,a.infidelity])}],{xmin:1,xmax:sweep[sweep.length-1].duration,ymin:0,ymax:hi,xlabel:'Pulse duration (ns)',ylabel:'Average infidelity',marker:[p.duration,r.infidelity],formatY:v=>v.toExponential(1)});
}
function run(){
  if(!$("settings").reportValidity())return;
  $("run").disabled=true;$("status").textContent="Computing propagator and sweep…";
  try{
    const p=params(),idx=Number($('probe').value),r=M.calculate(p),probe=M.probes[idx];
    const trajectory=Array.from({length:101},(_,i)=>{const t=p.duration*(i/100);return {t,noisy:M.apply(M.propagate(p,t),probe),ideal:M.ideal(p.gate,probe,i/100)};});
    const max=Math.min(1000,Math.max(10,4*p.duration));
    const sweep=Array.from({length:101},(_,i)=>{const duration=1+(max-1)*i/100,v=M.calculate({...p,duration});return {duration,infidelity:v.infidelity,firstOrder:v.firstOrder};});
    completed={p,probe:idx,r,trajectory,sweep};dirty=false;
    $('fidelity').textContent=(100*r.fidelity).toFixed(5)+'%';$('infidelity').textContent=r.infidelity.toExponential(4);$('gamma').textContent=(1000*r.gammaPhi).toPrecision(4);
    $('probes').replaceChildren(...r.stateFidelities.map((v,i)=>{const tr=document.createElement('tr');for(const t of [['+X','−X','+Y','−Y','+Z','−Z'][i],v.toFixed(9)]){const td=document.createElement('td');td.textContent=t;tr.append(td);}return tr;}));
    $('error').hidden=true;$('status').textContent='Completed · '+p.gate+' gate · '+p.duration+' ns';$('export').disabled=false;try{display();}catch(plotError){$('status').textContent+=' · Plot unavailable: '+plotError.message;}
  }catch(e){$('error').textContent=e.message;$('error').hidden=false;$('status').textContent=completed?'Invalid inputs · results show the last completed run':'Invalid inputs';dirty=true;$('export').disabled=true;}
  finally{$("run").disabled=false;}
}
$('settings').addEventListener('submit',e=>{e.preventDefault();run();});
$('settings').addEventListener('input',()=>{dirty=true;$('status').textContent='Inputs changed · previous results shown until Run simulation';$('export').disabled=true;});
$('settings').addEventListener('invalid',()=>{$('error').textContent='Enter values within the displayed ranges.';$('error').hidden=false;$('status').textContent='Invalid inputs · previous results shown';$('export').disabled=true;},true);
$('gate').addEventListener('change',()=>{$('duration').value=$('gate').value==='X'?20:30;});
$('reset').addEventListener('click',()=>{$('gate').value='X';$('duration').value=20;$('t1').value=50;$('t2').value=80;$('probe').value=4;run();});
$('export').addEventListener('click',()=>{if(!completed||dirty)return;const data={model:'two-level Markovian Lindblad, v0.2.1',units:{t1:'microseconds',t2:'microseconds',duration:'nanoseconds',gammaPhi:'inverse nanoseconds'},...completed};const a=document.createElement('a'),url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));a.href=url;a.download='transmon-fidelity-run.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
window.addEventListener('resize',()=>{try{display();}catch(e){console.warn(e);}});
run();
})();
