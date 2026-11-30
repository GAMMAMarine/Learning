'use strict';
const { keyResponse } = require('../functions/src/marking.js');
const R = n => Math.floor(Math.random() * n);
function slots(q){ if(q.type==='igm'){const o=[];String(q.text_with_gaps||'').replace(/\[\s*([0-9A-Za-z]+)\s*\]/g,(m,g)=>{o.push(String(g));return m});return o} return (q.positions||[]).map(String) }
function randomResponse(q){
  const t=q.type;
  if(t==='mc') return R((q.options||[]).length);
  if(t==='mr') return (q.options||[]).map((o,i)=>i).filter(()=>Math.random()<0.4);
  if(t==='tf_set') return (q.statements||[]).map(()=>Math.random()<0.5);
  if(t==='mp'){const r={};(q.rows||[]).forEach((x,i)=>r[i]=String(R(q.columns.length)));return r}
  if(t==='ic'){const r={};(q.dropdowns||[]).forEach(d=>r[d.gap]=d.choices[R(d.choices.length)]);return r}
  if(t==='hs'){const reg=q.regions||[];return Array.isArray(q.key)?reg.filter(()=>Math.random()<0.4).map(String):String(reg[R(reg.length)])}
  const pool=q.objects||q.tokens||[];const r={};
  if(q.key_format==='object_to_zone'){slots(q).forEach(s=>r[s]=[]);pool.forEach(o=>{const s=slots(q)[R(slots(q).length)];r[s].push(o)});return r}
  slots(q).forEach(s=>r[s]=pool[R(pool.length)]);return r;
}
function nearMiss(q){
  const k=keyResponse(q);const t=q.type;
  if(t==='mc') return (k+1)%(q.options.length);
  if(t==='mr') return k.length>1?k.slice(1):[...k,(k[0]+1)%q.options.length];
  if(t==='tf_set'){const r=[...k];r[0]=!r[0];return r}
  if(t==='mp'){const r={...k};r[0]=String((+r[0]+1)%q.columns.length);return r}
  if(t==='ic'){const r={...k};const d=q.dropdowns[0];r[d.gap]=d.choices.find(c=>c!==k[d.gap]);return r}
  if(t==='hs'){const reg=q.regions.map(String);return Array.isArray(k)?k.slice(1):reg.find(x=>x!==k)}
  if(q.key_format==='object_to_zone') return {};
  const r={...k};const s=slots(q);if(s.length>1){const a=r[s[0]];r[s[0]]=r[s[1]];r[s[1]]=a}else r[s[0]]='zzz';return r;
}
module.exports={randomResponse,nearMiss,slots};
