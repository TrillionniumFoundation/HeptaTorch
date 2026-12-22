function composePermuteGradientVersionUnits(I,B,H){
 const checks=[];function need(v,label){checks.push({label,passed:!!v});if(!v)throw Error(label);}
 const ident=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),encode=x=>JSON.stringify(x,null,2)+"\n";
 const read=p=>{const raw=B[p.blob_sha];need(typeof raw==="string","complete physical input "+p.path);need(same(H.identity(raw),ident(p)),"three identities "+p.path);return raw;};
 const S=JSON.parse(read(I.base_source)),R=JSON.parse(read(I.retained_component)),V=JSON.parse(read(I.version_component)),RI=JSON.parse(read(I.retained_source_input));
 need(same(RI.base_source,I.base_source),"retained construction exact current SOURCE");need(same(RI.component,I.retained_component),"retained component complete input");
 need(R.changed_functions.length===2&&R.added_functions.length===0&&R.moves.length===0,"retained exact two changes only");
 need(V.changed_functions.length===4&&V.added_functions.length===5,"Version exact four replacements five helpers");
 const replacementNames=["f64ad_accumulate","f64ad_retained_sum","f64permview_plain_v1","f64mixed3128_linear_step","f64clonejoin_previous_backward","sd_permute_tensor"];
 const helperNames=["f64permute_axes_valid_v1","f64permute_grad_alias_v1","f64permute_seed_v1","f64permute_pullback_v1","f64permute_accumulate_v1"];
 need(same(R.changed_functions.concat(V.changed_functions).map(e=>e.name),replacementNames),"exact six original functions");
 need(same(V.added_functions.map(e=>e.name),helperNames),"exact five helper names");
 function parse(raw){
  const header=/^hia-asm\.v1 hepta\.hia\.program\.v8 [A-Za-z_][A-Za-z_0-9]*\n/.exec(raw);need(!!header,"complete HIA unit header");
  let at=header[0].length;const ex=/^exports\(([^\n]*)\)\n/.exec(raw.slice(at));need(!!ex,"complete exports");at+=ex[0].length;
  const names=[],defs={},imports=[],external={},signatures={},headers={};
  while(at<raw.length){
   const h=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\([A-Za-z_][A-Za-z_0-9]*\))\n/.exec(raw.slice(at));
   need(!!h,"complete HIA signature");const name=h[1];need(!(name in signatures),"unique whole unit signature");
   signatures[name]=[h[2]?h[2].split(",").map(x=>x.split(":")[1]):[],h[3]?h[3].split(","):[],h[4]?h[4].split(",").sort():[]];headers[name]=h[0];
   need(signatures[name][0].length<=16&&signatures[name][1].length<=3,"original ABI bounds");
   if(h[5]==="external()"){imports.push(name);external[name]=h[0];at+=h[0].length;}
   else{const end=raw.indexOf("\nend\n",at+h[0].length);need(end>=0,"whole function body");defs[name]=raw.slice(at,end+5);names.push(name);at=end+5;}
  }
  return {header:header[0],exports:ex[1].split(","),names,defs,imports,external,signatures,headers};
 }
 const calls=body=>{const cs=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(m=>m[1]);need(cs.length===body.split(" = call(").length-1,"all actual call sites");return cs;};
 const records=S.complete_units.map(p=>({pin:p,raw:read(p)}));for(const r of records)r.parsed=parse(r.raw);
 need(records.length===64,"exact 64 physical original units");
 const oldCore={},providers={},ordinal=Object.fromEntries(records.map((r,i)=>[r.pin.name,i]));
 for(const r of records){
  if(!["rng03","owners"].includes(r.pin.name))for(const n of r.parsed.names){need(!(n in oldCore),"unique original 4005 definition");oldCore[n]={unit:r.pin.name,source:r.parsed.defs[n]};}
  for(const n of r.parsed.exports){need(!(n in providers)&&n in r.parsed.defs,"unique real exported provider");providers[n]={unit:r.pin.name,header:r.parsed.headers[n],signature:r.parsed.signatures[n]};}
 }
 need(Object.keys(oldCore).length===4005&&Object.keys(providers).length===4016,"complete original core/export populations");
 const changed=R.changed_functions.concat(V.changed_functions).map((e,i)=>{
  const row=records.find(r=>r.pin.name===e.unit);need(!!row,"changed function actual unit");
  need(row.parsed.defs[e.name]===e.before.source,"whole original function "+e.name);
  need(same(H.identity(e.before.source),ident(e.before))&&same(H.identity(e.after.source),ident(e.after)),"whole changed function three identities "+e.name);
  need(e.before.source.slice(0,e.before.source.indexOf("\n"))===e.after.source.slice(0,e.after.source.indexOf("\n")),"original complete ABI header preserved "+e.name);
  return {name:e.name,unit:e.unit,unit_before:row.pin,offset:row.raw.indexOf(e.before.source),before:e.before,after:e.after,parent_component:i<2?I.retained_component:I.version_component,literal_edits:e.literal_edits};
 });
 const additions=V.added_functions;
 for(const e of additions){
  need(!(e.name in oldCore)&&!(e.name in providers),"new helper no original collision "+e.name);
  need(same(H.identity(e.raw),ident(e)),"whole exact helper "+e.name);
  const m=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(([A-Za-z_][A-Za-z_0-9]*)\)\n/.exec(e.raw);need(!!m&&m[1]===e.name,"new helper full header");
  providers[e.name]={unit:e.unit,header:m[0],signature:[m[2]?m[2].split(",").map(x=>x.split(":")[1]):[],m[3]?m[3].split(","):[],m[4]?m[4].split(",").sort():[]]};
 }
 for(const e of changed.map(e=>({name:e.name,raw:e.after.source})).concat(additions)){
  const h=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(([A-Za-z_][A-Za-z_0-9]*)\)\n/.exec(e.raw);
  need(!!h&&h[1]===e.name,"exact modified function header "+e.name);
  const blocks=[...e.raw.matchAll(/^block ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\)\n/gm)];
  const entry=blocks.filter(b=>b[1]===h[5]);need(entry.length===1&&entry[0][2]===h[2],"complete entry parameter names order types "+e.name);
  const blockNames=blocks.map(b=>b[1]);need(blocks.length>0&&blocks.length<=256&&new Set(blockNames).size===blockNames.length,"unique bounded block labels "+e.name);
 }
 const targets=["main_callforward_3908_v1_32","main_callforward_3908_v1_41","main_callforward_3908_v1_42","main_callforward_3908_v1_49","main_callforward_3908_v1_54"];
 need(same([...new Set(changed.map(e=>e.unit).concat(additions.map(e=>e.unit)))].sort(),targets),"exact five changed units");
 const unitChanges=[],newByUnit={};
 for(const name of targets){
  const r=records.find(r=>r.pin.name===name),old=r.parsed,defs={...old.defs},localChanges=changed.filter(e=>e.unit===name),localAdded=additions.filter(e=>e.unit===name);
  for(const e of localChanges)defs[e.name]=e.after.source;
  for(const e of localAdded)defs[e.name]=e.raw;
  const roots=old.names.concat(localAdded.map(e=>e.name)),local=new Set(roots),active=new Set(),done=new Set(),order=[];
  function visit(n){if(done.has(n))return;need(!active.has(n),"candidate local DFS cycle refusal");active.add(n);for(const c of calls(defs[n]))if(local.has(c))visit(c);active.delete(n);done.add(n);order.push(n);}
  for(const n of roots)visit(n);
  const imports=[...new Set(roots.flatMap(n=>calls(defs[n])).filter(n=>!local.has(n)))].sort();
  const decls=imports.map(n=>{const p=providers[n];need(!!p&&ordinal[p.unit]<ordinal[name],"real earlier exported import "+name+"/"+n);return p.header.replace(/entry\([A-Za-z_][A-Za-z_0-9]*\)\n$/,"external()\n");});
  const exports=old.exports.concat(localAdded.map(e=>e.name)),raw=old.header+"exports("+exports.join(",")+")\n"+decls.join("")+order.map(n=>defs[n]).join("");
  const next=parse(raw);need(same(next.names,order)&&same(next.imports,imports)&&same(next.exports,exports),"complete reconstructed unit tables");
  const blockCount=(raw.match(/^block /gm)||[]).length,instructions=(raw.match(/ = /g)||[]).length;
  need(H.utf8(raw).length<=1048576&&Object.keys(next.signatures).length<=256&&blockCount<=2560&&instructions<=8192,"original whole-unit compiler bounds "+name);
  for(const n of old.names)if(!localChanges.some(e=>e.name===n))need(next.defs[n]===old.defs[n],"every other old body unchanged "+name+"/"+n);
  const restored={...next.defs};for(const e of localChanges)restored[e.name]=e.before.source;for(const e of localAdded)delete restored[e.name];
  const inverse=old.header+"exports("+old.exports.join(",")+")\n"+old.imports.map(n=>old.external[n]).join("")+old.names.map(n=>restored[n]).join("");
  need(inverse===r.raw,"whole original unit inverse "+name);
  const rp=RI.candidate_units.find(e=>e.name===name),retainedRaw=rp?read(rp.after):r.raw,retained=parse(retainedRaw),retainRestore={...next.defs};
  for(const e of V.changed_functions.filter(e=>e.unit===name))retainRestore[e.name]=e.before.source;for(const e of localAdded)delete retainRestore[e.name];
  const inverseToRetained=retained.header+"exports("+retained.exports.join(",")+")\n"+retained.imports.map(n=>retained.external[n]).join("")+retained.names.map(n=>retainRestore[n]).join("");
  need(inverseToRetained===retainedRaw,"whole retained-only parent inverse "+name);
  const pin={path:I.output_prefix+"units/"+name+".hepta",...H.identity(raw)};
  unitChanges.push({name,production_path:r.pin.path,before:r.pin,after:pin,complete_before:r.raw,complete_after:raw,complete_inverse:inverse,complete_retained_inverse:inverseToRetained,retained_parent:rp?rp.after:r.pin,original_definition_order:old.names,candidate_definition_order:order,original_imports:old.imports,candidate_imports:imports,original_exports:old.exports,candidate_exports:exports,metrics:{definitions:next.names.length,signatures:Object.keys(next.signatures).length,blocks:blockCount,instructions}});newByUnit[name]={raw,parsed:next,pin};
 }
 let allCalls=0,externalCalls=0,nativeDefinitions=0,coreFunctions=0;
 const completeMetrics=[],unchanged=[],newCore={};
 for(const r of records){
  const cur=newByUnit[r.pin.name]||r,p=cur.parsed;nativeDefinitions+=p.names.length;
  for(const n of p.names){const cs=calls(p.defs[n]);for(const c of cs)need(c in p.signatures,"whole composed call declared "+r.pin.name+"/"+n+"/"+c);allCalls+=cs.length;externalCalls+=cs.filter(c=>p.imports.includes(c)).length;}
  if(!["rng03","owners"].includes(r.pin.name))for(const n of p.names){need(!(n in newCore),"composed unique core");newCore[n]=p.defs[n];coreFunctions++;}
  if(!newByUnit[r.pin.name])unchanged.push(r.pin);
  completeMetrics.push({name:r.pin.name,pin:cur.pin||r.pin,definitions:p.names.length,imports:p.imports.length,exports:p.exports.length,signatures:Object.keys(p.signatures).length});
 }
 for(const n of Object.keys(oldCore))if(!replacementNames.includes(n))need(newCore[n]===oldCore[n].source,"whole unchanged 3999 function "+n);
 for(const e of R.changed_functions)need(newCore[e.name]===e.after.source,"retained function survives full Version composition "+e.name);
 for(const e of V.changed_functions)need(newCore[e.name]===e.after.source,"Version replacement survives retained composition "+e.name);
 for(const e of additions)need(newCore[e.name]===e.raw,"special/overlap helper survives exact "+e.name);
 need(nativeDefinitions===4038&&coreFunctions===4010&&Object.keys(providers).length===4021&&unchanged.length===59,"complete composed populations");
 need(allCalls===45363&&externalCalls<32768,"complete calls from actual bodies and original external budget");
 const component={schema:"heptatorch.permute-gradient-version.complete-composed-functions.v1",status:"SOURCE_COMPOSED_NOT_NATIVE_QUALIFIED",base_source:I.base_source,base_SOURCE_snapshot:I.base_SOURCE_snapshot,parent_retained_component:I.retained_component,parent_version_component:I.version_component,parent_retained_source_input:I.retained_source_input,changed_functions:changed,added_functions:additions,moves:[],candidate_units:unitChanges.map(x=>({name:x.name,production_path:x.production_path,before:ident(x.before),after:x.after})),scope:{retained:R.scope,Version:V.scope,changed_original_functions:6,added_helpers:5,all_other_original_functions_unchanged:3999,objects:64,ordinary_111_and_all_Owner_source_unchanged:true},counts:{core_functions:coreFunctions,native_definitions:nativeDefinitions,global_exports:Object.keys(providers).length,all_calls:allCalls,external_calls:externalCalls,objects:64},actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false};
 const componentRaw=encode(component),componentPin={path:I.output_prefix+"complete-composed-component.json",...H.identity(componentRaw)};
 return {schema:"heptatorch.permute-gradient-version.complete-unit-composition-return.v1",status:"PASS_COMPLETE_UNIT_COMPOSITION_SOURCE_ONLY",input:I,checked:checks.length,component:{pin:componentPin,complete_source:componentRaw},unit_changes:unitChanges,complete_unit_metrics:completeMetrics,whole_unchanged_units:unchanged,original_core_count:4005,composed_counts:component.counts,changed_original_functions:replacementNames,whole_unchanged_original_function_count:3999,added_function_names:helperNames,complete_whole_inverse_to_original:true,complete_whole_inverse_to_retained_parent:true,retained_two_functions_both_exact:true,full64_callgraph_replayed:false,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,refs_modified:false};
}
