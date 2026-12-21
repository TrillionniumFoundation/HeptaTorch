"use strict";
function restoreLinearF64OrderedImageReturn(metadata,originalSources,bodySources,S,U){
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const need=(v,m)=>{if(!v)throw Error(m);};
 const sources={};
 for(const name of metadata.complete_source_order){
  const raw=bodySources[name];need(typeof raw==="string","whole body provider "+name);
  if(name==="rng03"||name==="owners"){sources[name]=raw;continue;}
  const p=S.parse(raw),row=metadata.complete_unit_rows.find(r=>r.name===name),defs={};
  for(const f of p.rows.filter(r=>!r.external))defs[f.name]=S.body(raw,f);
  need(row.defined_order.length===Object.keys(defs).length&&row.defined_order.every(n=>defs[n]),"entire unchanged body population "+name);
  const header=metadata.complete_source_prefixes[name];need(typeof header==="string","complete emitted prefix");
  const result=header+row.defined_order.map(n=>defs[n]).join("");
  need(same(U.identity(result),row.identity),"complete reordered source "+name);
  sources[name]=result;
 }
 const out={};
 for(const [key,value] of Object.entries(metadata)){
  if(key==="complete_source_order"||key==="complete_source_prefixes")continue;
  if(key==="complete_sources"){out[key]=sources;continue;}
  if(key==="complete_unit_derivations"){
   out[key]=value.map(row=>{const r={};for(const [k,v] of Object.entries(row))r[k]=k==="complete_before"?originalSources[row.name]:k==="complete_after"?sources[row.name]:v;need(same(U.identity(r.complete_before),r.before_identity)&&same(U.identity(r.complete_after),r.after_identity),"both whole derivation texts");return r;});continue;
  }
  out[key]=value;
 }
 return out;
}