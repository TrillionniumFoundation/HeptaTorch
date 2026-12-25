function createSharedUASourceIntegration(H,F,K) {
 "use strict";
 const SOURCE="tools/current_runtime/source/",RUNTIME=SOURCE+"runtime.hepta",MANIFEST=SOURCE+"manifest.json",UNIT="scan3920v1_28",UP=SOURCE+"units/"+UNIT+".hepta",HELPER="shared_ua_entry_dispatch_v1";
 const canon=x=>x&&typeof x==="object"?(Array.isArray(x)?x.map(canon):Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])]))):x;
 const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b)),enc=x=>JSON.stringify(canon(x),null,2)+"\n",id2=x=>({bytes:x.bytes,sha256:x.sha256});
 const demand=(x,m)=>{if(!x)throw Error("shared-UA full SOURCE: "+m);};
 function start(before,clients,PD,CD){
  let checks=0;const need=(x,m)=>{checks++;demand(x,m);},hash=x=>H.identity(x),targets=CD.entry_modes.map(r=>r.name);
  need(Object.keys(before).length===82&&Object.keys(clients).length===14,"whole82/14 path populations");
  for(const[p,b]of Object.entries(before))need(same(hash(b),PD.source82_after[p]),"complete parent source "+p);
  for(const[p,b]of Object.entries(clients))need(same(hash(b),PD.client14[p]),"complete unchanged public client "+p);
  need(same(PD.after_counts,CD.parent_counts)&&same(PD.original14_limits,CD.original14_limits),"exact complete parent and original14 limits");
  const local=K.derive(before[UP],before[CD.owner_original_path]),edits=CD.complete_literal_edits;
  need(same(local.edits,edits)&&same(local.before_census,CD.before_census)&&same(local.after_census,CD.after_census),"original whole component algorithm");
  need(same(local.old_audit,CD.complete_old_and_new_audits.before)&&same(local.new_audit,CD.complete_old_and_new_audits.after)&&same(local.mode_projections,CD.full_mode_projections),"all original/new typed effects and six whole projections");
  const after={...before},once=(s,b,a,m)=>{need(b&&a&&b!==a&&s.split(b).length===2,"unique complete replacement "+m);const n=s.replace(b,a);need(n.split(a).length===2&&n.replace(a,b)===s,"complete inverse "+m);return n;};
  const old=F.parseCompleteHIA(before[RUNTIME]);
  need(!Object.hasOwn(old.signatures,HELPER)&&!old.definitions[HELPER],"aggregate helper new name");
  for(const row of edits.function_routes){need(old.definitions[row.name]===row.before,"whole aggregate target before");after[RUNTIME]=once(after[RUNTIME],row.before,row.after,row.name);}
  need(after[RUNTIME].endsWith("end\n")&&!after[RUNTIME].includes(local.helper),"helper complete append");
  after[RUNTIME]+=local.helper;after[UP]=local.after;
  const next=F.parseCompleteHIA(after[RUNTIME]),manifest=JSON.parse(before[MANIFEST]),suffix="-shared-ua-entry-v1";
  manifest.name+=suffix;for(const k of["functions","blocks","instructions"])manifest.runtime[k]=next.stats[k];
  manifest.runtime.sha256=hash(after[RUNTIME]).sha256;for(const u of manifest.units)u.sha256=hash(after[SOURCE+u.path]).sha256;after[MANIFEST]=enc(manifest);
  need(old.order.length===4396&&next.order.length===4397&&same(next.order,[...old.order,HELPER]),"all original core order plus one helper");
  for(const n of old.order){need(same(old.signatures[n],next.signatures[n])&&old.definitions[n].split("\n")[0]===next.definitions[n].split("\n")[0],"every original ABI "+n);need(next.definitions[n]===(targets.includes(n)?local.wrappers[n]:old.definitions[n]),"all complete original function bodies "+n);}
  need(next.definitions[HELPER]===local.helper,"whole helper in aggregate");
  for(const row of PD.changed_functions)need(!targets.includes(row.name)&&old.definitions[row.name]===next.definitions[row.name]&&same(hash(next.definitions[row.name]),row.after),"seven whole parent corrections retained");
  const inverse={...after};inverse[RUNTIME]=inverse[RUNTIME].slice(0,-local.helper.length);
  for(const row of [...edits.function_routes].reverse())inverse[RUNTIME]=once(inverse[RUNTIME],row.after,row.before,"aggregate "+row.name);
  inverse[UP]=local.inverse(after[UP]);const im=JSON.parse(after[MANIFEST]);need(im.name.endsWith(suffix),"manifest suffix");im.name=im.name.slice(0,-suffix.length);for(const k of["functions","blocks","instructions"])im.runtime[k]=old.stats[k];im.runtime.sha256=hash(inverse[RUNTIME]).sha256;for(const u of im.units)u.sha256=hash(inverse[SOURCE+u.path]).sha256;inverse[MANIFEST]=enc(im);
  for(const[p,b]of Object.entries(before))need(inverse[p]===b,"all82 exact inverse "+p);
  const changedPaths=Object.keys(before).filter(p=>before[p]!==after[p]).sort();need(same(changedPaths,[RUNTIME,MANIFEST,UP].sort()),"only three physical files");
  const pack=p=>({order:p.order,offsets:p.offsets,lengths:Object.fromEntries(p.order.map(n=>[n,p.definitions[n].length])),stats:p.stats,call_count:Object.values(p.callSites).reduce((s,v)=>s+v.length,0)});
  return {after,checks,global:{before:pack(old),after:pack(next)},source82Before:Object.fromEntries(Object.entries(before).map(([p,b])=>[p,hash(b)])),source82After:Object.fromEntries(Object.entries(after).map(([p,b])=>[p,hash(b)])),client14:Object.fromEntries(Object.entries(clients).map(([p,b])=>[p,hash(b)])),changedSourcePaths:changedPaths,manifestNameSuffix:suffix,component_proof:{old_audit:local.old_audit,new_audit:local.new_audit,mode_projections:local.mode_projections},changedFunctions:edits.function_routes.map(r=>({name:r.name,owner:UNIT,source_path:UP,before:hash(r.before),after:hash(r.after)})),addedFunction:{name:HELPER,owner:UNIT,source_path:UP,identity:hash(local.helper),component_definition_pin:CD.inputs.helper}};
 }
 function unit(index,before,start,PD,CD){
  let checks=0;const need=(x,m)=>{checks++;demand(x,m);},manifest=JSON.parse(before[MANIFEST]),u=manifest.units[index],p=SOURCE+u.path,b=before[p],a=start.after[p];
  const old=F.parseCompleteHIA(b,true),next=b===a?old:F.parseCompleteHIA(a,true),tracked=[...new Set([...CD.entry_modes.map(r=>r.name),HELPER,"so_saved_live",...CD.entry_modes.flatMap(r=>[r.frame,r.typed,r.optimizer])])].sort();
  need(H.identity(b).sha256===u.sha256&&same(H.identity(b),PD.source82_after[p]),"whole manifest parent unit "+u.name);
  need(!Object.hasOwn(old.signatures,HELPER)&&!old.exports.includes(HELPER)&&!Object.values(old.callSites).some(v=>v.includes(HELPER)),"complete old64 name collision "+u.name);
  if(u.name===UNIT){
   need(same(next.order,[...old.order,HELPER])&&same(next.exports,[...old.exports,HELPER])&&same(Object.keys(next.imports),Object.keys(old.imports).filter(n=>n!=="so_saved_live")),"whole unit28 function/import/export order");
   need(old.stats.functions===94&&old.stats.imports===162&&next.stats.functions===95&&next.stats.imports===161&&old.stats.signatures===256&&next.stats.signatures===256,"explicit unchanged256 signature capacity");
   for(const[n,s]of Object.entries(old.signatures))if(n!=="so_saved_live")need(same(next.signatures[n],s),"retained local full ABI");
  }else need(a===b,"all63 other units whole unchanged");
  function pack(parsed,raw,kind){
   const g=start.global[kind],aggregate=kind==="before"?before[RUNTIME]:start.after[RUNTIME],detailed=Object.fromEntries(tracked.map(n=>[n,{}])),logical={};
   if(!["owners","rng03"].includes(u.name))need(parsed.exports.length===parsed.order.length&&same(parsed.exports.slice().sort(),parsed.order.slice().sort()),"all actual unit definitions exported");
   if(!["owners","rng03"].includes(u.name))for(const n of parsed.order)need(Object.hasOwn(g.offsets,n)&&aggregate.slice(g.offsets[n],g.offsets[n]+g.lengths[n])===parsed.definitions[n],"complete core body equality "+n);
   let external=0;for(const n of parsed.order){
    const counts={};for(const t of parsed.callSites[n]){if(Object.hasOwn(parsed.imports,t))external++;(logical[t]??=new Set).add(n);if(Object.hasOwn(detailed,t))counts[t]=(counts[t]||0)+1;}
    for(const[t,count]of Object.entries(counts))detailed[t][u.name+"::"+n]={function:id2(H.identity(parsed.definitions[n])),call_count:count,typed_ABI:parsed.signatures[n]};
   }
   const names=Object.keys(parsed.signatures),ord=Object.fromEntries(names.map((n,i)=>[n,i]));
   return {record:{name:u.name,path:u.path,identity:H.identity(raw),counts:parsed.stats,external_calls:external},
    definitions:parsed.order,signatures:parsed.signatures,exports:parsed.exports,imports:parsed.imports,
    graph:{signature_order:names,local_calls:Object.fromEntries(parsed.order.map(n=>[n,parsed.calls[n].map(t=>ord[t])]))},
    detailed_callers:detailed,logical_callers:Object.fromEntries(Object.entries(logical).map(([k,v])=>[k,[...v].sort()]))};
  }
  return {index,name:u.name,checks,before:pack(old,b,"before"),after:pack(next,a,"after")};
 }

 function graph(units,kind){
  const providers={},nodes={},edges={},parents={},self=[],need=demand;
  for(const row of units){const p=row[kind],names=p.graph.signature_order;for(const n of p.exports){need(!Object.hasOwn(providers,n)&&p.definitions.includes(n),"unique whole exported graph provider");providers[n]=row.index+":"+names.indexOf(n);}}
  for(const row of units){const p=row[kind],names=p.graph.signature_order;
   for(let ordinal=0;ordinal<names.length;ordinal++){const n=names[ordinal],key=row.index+":"+ordinal,imported=Object.hasOwn(p.imports,n);let targets;
    if(imported){need(Object.hasOwn(providers,n),"all imports have actual export provider");targets=new Set([providers[n]]);}
    else{const calls=p.graph.local_calls[n];need(Array.isArray(calls)&&calls.every(v=>Number.isInteger(v)&&v>=0&&v<names.length),"complete local signature edge");if(calls.includes(ordinal))self.push(key);targets=new Set(calls.filter(i=>i!==ordinal).map(i=>row.index+":"+i));}
    nodes[key]=[n,imported,[...targets].sort()];edges[key]=targets;for(const t of targets)(parents[t]??=new Set).add(key);
   }
  }
  need(Object.values(edges).every(v=>[...v].every(t=>Object.hasOwn(edges,t))),"all complete graph targets");
  const pending=Object.fromEntries(Object.entries(edges).map(([k,v])=>[k,v.size])),ready=Object.keys(edges).filter(k=>pending[k]===0),resolved=[];let at=0;
  while(at<ready.length){const key=ready[at++];resolved.push(key);for(const p of [...(parents[key]||[])].sort())if(--pending[p]===0)ready.push(p);}
  if(resolved.length!==Object.keys(edges).length){
   const active=new Set(Object.keys(edges).filter(k=>pending[k]>0)),visited=new Set,gray=new Map;let cycle=null;
   for(const start of active){if(visited.has(start))continue;const stack=[{key:start,next:0,targets:[...edges[start]].filter(x=>active.has(x))}],path=[start];gray.set(start,0);
    while(stack.length&&!cycle){const f=stack.at(-1);if(f.next===f.targets.length){visited.add(f.key);gray.delete(f.key);stack.pop();path.pop();continue;}const to=f.targets[f.next++];if(gray.has(to)){cycle=path.slice(gray.get(to)).concat(to).map(k=>({key:k,unit:units[Number(k.split(":")[0])].name,node:nodes[k]}));break;}if(!visited.has(to)){gray.set(to,path.length);path.push(to);stack.push({key:to,next:0,targets:[...edges[to]].filter(x=>active.has(x))});}}
    if(cycle)break;
   }
   const e=new Error("complete source call graph cycle "+JSON.stringify(cycle));e.complete_cycle=cycle;e.graph_kind=kind;throw e;
  }
  return {schema:"heptatorch.complete-source-callgraph-original-stack-edges.v1",unit_order:units.map(u=>u.name),node_value_fields:["name","imported","targets"],nodes,node_count:Object.keys(nodes).length,edge_count:Object.values(edges).reduce((s,v)=>s+v.size,0),complete_acyclic_topological_resolution:resolved,source_direct_self_calls_excluded_by_original_inspector:self,edge_construction_matches_original_inspect_longest:true,mode_specialization_used_for_graph:false,compiled_frames_or_stack_bytes_supplied:false,original_physical_object_inspect_and_longest_required:true};
 }
 function finish(start,units,PD,CD,C){
  let checks=start.checks;const need=(x,m)=>{checks++;demand(x,m);};
  need(units.length===64&&units.every((u,i)=>u.index===i),"all64 independently processed physical units");
  checks+=units.reduce((s,u)=>s+u.checks,0);
  const oldOwners={},newOwners={},providers={before:{},after:{}},maps={before:{},after:{}},logical={before:{},after:{}},details={before:{},after:{}},records={before:[],after:[]};
  for(const row of units)for(const kind of["before","after"]){const p=row[kind];records[kind].push(p.record);maps[kind][row.name]=p.imports;
   if(!["owners","rng03"].includes(row.name))for(const n of p.definitions){const owners=kind==="before"?oldOwners:newOwners;need(!Object.hasOwn(owners,n),"unique whole core owner");owners[n]=row.name;}
   for(const n of p.exports){need(!Object.hasOwn(providers[kind],n),"unique actual export");providers[kind][n]={owner:row.name,signature:p.signatures[n]};}
   for(const[n,callers]of Object.entries(p.logical_callers))for(const c of callers)(logical[kind][n]??=new Set).add(c);
   for(const[n,callers]of Object.entries(p.detailed_callers)){const out=details[kind][n]??={};for(const[k,v]of Object.entries(callers)){need(!Object.hasOwn(out,k),"unique detailed whole caller");out[k]=v;}}
  }
  need(Object.keys(oldOwners).length===4396&&Object.keys(newOwners).length===4397&&same(newOwners,{...oldOwners,[HELPER]:UNIT}),"all4396 original core owners plus one helper");
  function deps(kind){return Object.fromEntries(Object.entries(maps[kind]).map(([u,im])=>{const ds=new Set;for(const[n,s]of Object.entries(im)){const p=providers[kind][n];need(p&&p.owner!==u&&same(s,p.signature),"every complete imported type/result/effect ABI");ds.add(p.owner);}return[u,[...ds].sort()];}));}
  const dependencies=deps("after");need(same(dependencies,deps("before"))&&same(dependencies,PD.module_plan.dependencies),"entire original module DAG unchanged");
  const done=new Set,layers=[];while(done.size<64){const layer=units.map(u=>u.name).filter(n=>!done.has(n)&&dependencies[n].every(d=>done.has(d)));need(layer.length>0,"original module graph acyclic");layers.push(layer);layer.forEach(n=>done.add(n));}need(same(layers,PD.module_plan.topological_layers),"full original module layers");
  const edgeChanges={};for(const n of [...new Set([...Object.keys(logical.before),...Object.keys(logical.after)])].sort()){const b=[...(logical.before[n]||[])].sort(),a=[...(logical.after[n]||[])].sort();if(!same(b,a))edgeChanges[n]={before_count:b.length,after_count:a.length,added:a.filter(x=>!b.includes(x)),removed:b.filter(x=>!a.includes(x))};}
  need(!logical.before[HELPER]&&same([...(logical.after[HELPER]||[])].sort(),CD.entry_modes.map(r=>r.name).sort()),"exactly original six callers of complete helper");
  const counts={};for(const kind of["before","after"]){const p=start.global[kind];counts[kind]={functions:p.stats.functions,blocks:p.stats.blocks,instructions:p.stats.instructions,units:64,external_calls:records[kind].reduce((s,r)=>s+r.external_calls,0)};}
  need(same(counts.before,PD.after_counts)&&same(counts.after,CD.expected_integration_counts),"actual complete population, not arithmetic-only adoption");
  const deltas={runtime_bytes:start.source82After[RUNTIME].bytes-start.source82Before[RUNTIME].bytes,functions:1,blocks:counts.after.blocks-counts.before.blocks,instructions:counts.after.instructions-counts.before.instructions,external_calls:counts.after.external_calls-counts.before.external_calls,call_instructions:start.global.after.call_count-start.global.before.call_count};
  const graphs={before:graph(units,"before"),after:graph(units,"after")};checks+=2;
  const beforeManifest=JSON.parse(JSON.stringify(JSON.parse(start.after[MANIFEST])));beforeManifest.name=beforeManifest.name.slice(0,-start.manifestNameSuffix.length);
  for(const k of["functions","blocks","instructions"])beforeManifest.runtime[k]=counts.before[k];beforeManifest.runtime.sha256=start.source82Before[RUNTIME].sha256;for(const u of beforeManifest.units)u.sha256=start.source82Before[SOURCE+u.path].sha256;
  const objectDomains={before:deriveDomain(C,start.source82Before,beforeManifest,need),after:deriveDomain(C,start.source82After,JSON.parse(start.after[MANIFEST]),need)};
  need(same(objectDomains.before.counts,objectDomains.after.counts),"existing changed-original unit28 keeps every unchanged original-object gate");
  return {checks,counts,deltas,module_plan:{changed_units:[UNIT],unchanged_units:63,complete_units:records.after,dependencies,topological_layers:layers},before_records:records.before,oldOwners,newOwners,beforeCallers:details.before,afterCallers:details.after,edgeChanges,graphs,objectDomains,all64_new_name_collision_checks_passed:true,all63_other_units_byte_identical:true,all14_clients_byte_identical:true,all82_whole_inverse_equal:true,actual_CPython_executed:false,actual_native_executed:false,qualification_transferred:false};
 }

 function deriveDomain(C,source82,m,need){
  need(same(C.build_counts,{complete_core_bodies_matched:4211,functions:4211,units_planned:52})&&Object.keys(C.after_source70).length===70&&Object.keys(C.products).length===56,"whole original4211/52/70/56 authority");
  need(Object.keys(C.limits).length===14&&C.limits.objects===64,"original14 object limits");
  for(const table of[C.after_source70,C.products])for(const[p,v]of Object.entries(table))need(!p.startsWith("/")&&!p.split("/").includes("..")&&same(v,id2(v))&&Number.isSafeInteger(v.bytes)&&v.bytes>0&&/^[0-9a-f]{64}$/.test(v.sha256),"all original two-identity records");
  for(const k of["compiler","linker"])need(same(C[k],id2(C[k]))&&C[k].bytes>0,"whole original tool identity");
  const prefix=SOURCE+"units/",original={};for(const[p,s]of Object.entries(C.after_source70))if(p.startsWith(prefix)){const leaf=p.slice(prefix.length);need(/^[A-Za-z_][A-Za-z0-9_]*\.hepta$/.test(leaf),"exact original unit path");const n=leaf.slice(0,-6);need(!Object.hasOwn(original,n)&&C.products[n+".o"],"unique original object");original[n]={source_path:p,source:s,object:C.products[n+".o"]};}
  need(Object.keys(original).length===52&&same(Object.keys(C.products).sort(),[...Object.keys(original).map(n=>n+".o"),"heptatorch","link.request.bin","manifest.json","runtime.hepta"].sort()),"all52 original objects retained");
  need(Object.keys(source82).length===82&&same(Object.keys(source82).filter(p=>!p.startsWith(prefix)).sort(),Object.keys(C.after_source70).filter(p=>!p.startsWith(prefix)).sort()),"same exact18 nonunit files");
  need(m.schema==="heptatorch.complete-runtime-source.v1"&&same(Object.keys(m).sort(),["name","runtime","schema","units"])&&m.units.length===64&&m.runtime.path==="runtime.hepta"&&m.runtime.sha256===source82[RUNTIME].sha256,"complete64 current manifest and runtime identity");
  const rows=[],names=new Set,paths=new Set;for(const u of m.units){const p=SOURCE+u.path;need(same(Object.keys(u).sort(),["name","path","sha256"])&&/^[A-Za-z_][A-Za-z0-9_]*$/.test(u.name)&&u.path==="units/"+u.name+".hepta"&&!names.has(u.name)&&!paths.has(p)&&source82[p].sha256===u.sha256,"every real unit and exact physical path");names.add(u.name);paths.add(p);rows.push({name:u.name,source_path:p,source:source82[p]});}
  need(same([...paths].sort(),Object.keys(source82).filter(p=>p.startsWith(prefix)).sort())&&Object.keys(original).every(n=>names.has(n)),"all and only64 units preserve all52 originals");
  const unchanged={},changed={},added={};for(const r of rows){const p=original[r.name];if(!p){added[r.name]={source_path:r.source_path,source:r.source,original_object_expectation:null};continue;}need(r.source_path===p.source_path,"same original path");if(same(id2(r.source),p.source))unchanged[r.name]={source_path:r.source_path,source:r.source,object:p.object};else changed[r.name]={source_path:r.source_path,source:r.source,original_source:p.source,historical_original_object:p.object,original_object_expectation:null};}
  const changedUnits=rows.filter(r=>!Object.hasOwn(unchanged,r.name)).map(r=>r.name),n=Object.keys(unchanged).length,c=Object.keys(changed).length,a=Object.keys(added).length;
  need(n+c===52&&n+c+a===64&&changedUnits.length===c+a,"disjoint exhaustive actual original52/current64 domain");
  return {manifest_unit_order:rows.map(r=>r.name),all_original_source52:original,unchanged_original_objects:unchanged,changed_original_units:changed,new_units:added,original_object_names:rows.filter(r=>Object.hasOwn(unchanged,r.name)).map(r=>r.name),changed_units:changedUnits,counts:{original_units:52,current_units:64,unchanged_original_objects:n,changed_original_units:c,new_units:a,without_original_object_equality:changedUnits.length,omitted_original_units:0},all_eligible_original_object_gates_retained:true,original_compiler:C.compiler,original_linker:C.linker,original14_limits:C.limits,new_object_sizes_inferred:false,native_image_size_inferred:false,compiled_objects_observed:false,qualification_transferred:false};
 }
 return {start,unit,finish,graph,deriveDomain};
}
