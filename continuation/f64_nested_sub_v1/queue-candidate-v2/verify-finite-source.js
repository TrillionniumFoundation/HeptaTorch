function verifyNestedSubFiniteSource(I,B,U) {
"use strict";
const checks=[];
function need(ok,label){if(!ok)throw Error("nested source control: "+label);checks.push(label);}
function pin(raw,p,label){const v=U.identity(raw);need(v.blob_sha===p.blob_sha&&v.bytes===p.bytes&&v.sha256===p.sha256,"whole identities "+label);return v;}
function fields(s){if(!s)return [];return s.split(",").map(x=>{const m=/^([A-Za-z_][A-Za-z0-9_]*):([A-Za-z0-9_]+)$/.exec(x);need(m!==null,"typed SSA field "+x);return {name:m[1],type:m[2]};});}
function args(s){return s?s.split(","):[];}
const C=JSON.parse(B.component);pin(B.component,I.component,"component");
const sources=new Map(),headers=new Map();
for(const row of I.candidate_units){
 const raw=B.units[row.name];pin(raw,row.after,"candidate "+row.name);
 for(const m of raw.matchAll(/^fn ([A-Za-z0-9_]+)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (entry\(([^)]*)\)|external\(\))\n/gm)){
  const h={name:m[1],parameters:fields(m[2]),results:args(m[3]),effects:args(m[4]),entry:m[6]};
  const key=row.name+":"+h.name;headers.set(key,h);
  if(h.entry){const end=raw.indexOf("\nend\n",m.index)+5;need(end>m.index,"complete concrete SSA body "+key);sources.set(key,raw.slice(m.index,end));}
 }
}
const selected=C.changed_functions.map(x=>({name:x.name,body:x.after.source,unit:C.moves.find(m=>m.name===x.name)?.to_unit||x.unit}))
 .concat(C.added_functions.map(x=>({name:x.name,body:x.raw,unit:x.unit})));
for(const selectedRow of selected){
 const key=selectedRow.unit+":"+selectedRow.name,raw=sources.get(key),header=headers.get(key);
 need(raw===selectedRow.body,"whole selected actual after "+key);
 const lines=raw.split("\n"),blocks=new Map();let block=null;
 for(const line of lines.slice(1)){
  let m=/^block ([A-Za-z0-9_]+)\(([^)]*)\)$/.exec(line);
  if(m){need(!blocks.has(m[1]),"unique block "+key+"/"+m[1]);block={name:m[1],params:fields(m[2]),lines:[]};blocks.set(m[1],block);continue;}
  if(line==="end"||line==="")continue;
  need(block!==null&&line.startsWith("  "),"complete selected block line "+key);
  block.lines.push(line.slice(2));
 }
 need(blocks.has(header.entry),"declared entry block "+key);
 need(header.parameters.length<=16&&header.results.length<=16&&blocks.size<=256,"selected compiler signature/block caps "+key);
 need(JSON.stringify(header.parameters.map(x=>x.type))===JSON.stringify(blocks.get(header.entry).params.map(x=>x.type)),"exact entry ABI "+key);
 function branchTo(name,a,env,label){
  need(blocks.has(name),"existing branch target "+label+"/"+name);
  const dest=blocks.get(name);need(dest.params.length===a.length,"exact branch arity "+label+"/"+name);
  for(let i=0;i<a.length;i++)need(env.get(a[i])===dest.params[i].type,"exact branch argument type "+label+"/"+name+"/"+i);
 }
 for(const b of blocks.values()){
  need(b.params.length<=16&&b.lines.length>0,"bounded nonempty block "+key+"/"+b.name);
  const env=new Map();for(const p of b.params){need(!env.has(p.name),"unique block parameter "+key+"/"+b.name+"/"+p.name);env.set(p.name,p.type);}
  let ended=false;
  for(const line of b.lines){
   const label=key+"/"+b.name;
   need(!ended,"no instruction after terminator "+label);
   let m=/^jump ([A-Za-z0-9_]+)\(([^)]*)\)$/.exec(line);
   if(m){branchTo(m[1],args(m[2]),env,label);ended=true;continue;}
   m=/^branch ([A-Za-z0-9_]+) ([A-Za-z0-9_]+)\(([^)]*)\) ([A-Za-z0-9_]+)\(([^)]*)\)$/.exec(line);
   if(m){need(env.get(m[1])==="bool","typed branch predicate "+label);branchTo(m[2],args(m[3]),env,label);branchTo(m[4],args(m[5]),env,label);ended=true;continue;}
   m=/^ret\(([^)]*)\)$/.exec(line);
   if(m){const a=args(m[1]);need(a.length===header.results.length,"exact result arity "+label);for(let i=0;i<a.length;i++)need(env.get(a[i])===header.results[i],"exact result type "+label+"/"+i);ended=true;continue;}
   m=/^(.+?) = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (.+))?$/.exec(line);
   need(m!==null,"actual selected SSA instruction "+label+"/"+line);
   const output=m[1]==="_"?[]:fields(m[1]),op=m[2],a=args(m[3]),meta=m[4]?JSON.parse(m[4]):null;
   for(const n of a)need(env.has(n),"defined SSA operand "+label+"/"+n);
   if(op==="call"){
    need(meta&&typeof meta.function==="string","exact callee metadata "+label);
    const h=headers.get(selectedRow.unit+":"+meta.function);
    need(h!==undefined,"declared actual callee "+label+"/"+meta.function);
    need(a.length===h.parameters.length,"exact callee arity "+label+"/"+meta.function);
    for(let i=0;i<a.length;i++)need(env.get(a[i])===h.parameters[i].type,"exact callee argument type "+label+"/"+meta.function+"/"+i);
    if(output.length){need(output.length===h.results.length,"exact callee result arity "+label);for(let i=0;i<output.length;i++)need(output[i].type===h.results[i],"exact callee result type "+label+"/"+i);}
   }else if(op.startsWith("compare.")){
    need(a.length===2&&output.length===1&&output[0].type==="bool"&&env.get(a[0])===env.get(a[1]),"typed comparison "+label);
   }else if(op.startsWith("bool.")){
    need(output.length===1&&output[0].type==="bool"&&a.every(n=>env.get(n)==="bool"),"typed boolean "+label);
   }else if(op==="select"){
    need(a.length===3&&env.get(a[0])==="bool"&&env.get(a[1])===env.get(a[2])&&output.length===1&&output[0].type===env.get(a[1]),"typed selection "+label);
   }
   for(const x of output){need(!env.has(x.name),"single SSA definition "+label+"/"+x.name);env.set(x.name,x.type);}
  }
  need(ended,"every selected block terminates "+key+"/"+b.name);
 }
}
need(C.scope.binary_depth_max===2&&C.scope.root_node_id_max===65535&&C.scope.reachable_node_bound===65535,"exact candidate bounded scope");
need(C.scope.queue_slots_max===65536&&C.scope.queue_bytes_max===56+40*65536,"exact original work allocation bound");
return {schema:"heptatorch.f64.nested-sub.finite-source-SSA-controls.v1",status:"PASS_FINITE_STATIC_SOURCE_CONTROLS",component:I.component,selected_functions:selected.map(x=>({name:x.name,unit:x.unit,identity:U.identity(x.body)})),checks_count:checks.length,checks,actual_compiler:false,actual_CPython:false,actual_native:false,actual_Torch:false};
}