async function reviewSourceJSONBoundary(I, read, identity) {
 const checks=[],cache=new Map();
 function need(ok,name){if(!ok)throw Error(name);checks.push({name,pass:true});}
 function same(a,b){if(a===null||b===null)return a===b;if(typeof a!==typeof b)return false;if(typeof a!=="object")return a===b;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>same(v,b[i]));const x=Object.keys(a).sort(),y=Object.keys(b).sort();return same(x,y)&&x.every(k=>same(a[k],b[k]));}
 async function whole(p){const k=p.path+"@"+p.blob_sha;if(cache.has(k))return cache.get(k).raw;const raw=await read(p);need(same(identity(raw),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole "+p.path+" "+p.blob_sha);cache.set(k,{pin:p,raw});return raw;}
 function regions(raw){const m=Array.from(raw.matchAll(/^(?:def ([A-Za-z_]\w*)\(|if __name__ ==)/gm),x=>({name:x[1]||"__main__",offset:x.index}));return Object.fromEntries(m.filter(x=>x.name!=="__main__").map(x=>{const n=m.find(y=>y.offset>x.offset);return [x.name,raw.slice(x.offset,n?n.offset:raw.length)];}));}
 function jsonRoute(value,operations,inverse,label){let v=JSON.parse(JSON.stringify(value));for(const op of inverse?[...operations].reverse():operations){let o=v;for(const k of op.path.slice(0,-1))o=o[k];const k=op.path.at(-1);
 if(op.kind==="replace"){need(same(o[k],inverse?op.after:op.before),label+" replace "+op.path.join("."));o[k]=inverse?op.before:op.after;}
 else if(op.kind==="add"){if(inverse){need(same(o[k],op.after),label+" inverse add "+op.path.join("."));delete o[k];}else{need(!(k in o),label+" fresh add "+op.path.join("."));o[k]=op.after;}}
 else if(op.kind==="sorted_file_union"){if(inverse){for(const p of op.added){const a=o[k].filter(x=>x.path===p.path);need(a.length===1&&same(a[0],p),label+" inverse complete file "+p.path);}o[k]=o[k].filter(x=>!op.added.some(p=>p.path===x.path));}else{for(const p of op.added)need(!o[k].some(x=>x.path===p.path),label+" absent new path "+p.path);o[k]=[...o[k],...op.added].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);}}
 else throw Error("unknown JSON operation");}return v;}
 const D=JSON.parse(await whole(I.derivation));
 need(D.schema==="heptatorch.i64-native-source-json-boundary.complete-derivation.v1"&&D.code_routes.length===2&&D.json_routes.length===2,"exact two code and two input routes");
 const W=JSON.parse(await whole(D.workflow_integration.base_workflow_input));
 const currentWorkers={},originalWorkers={},currentInputs={};
 for(const r of D.code_routes){
  need(["arithmetic","scalar"].includes(r.family)&&!currentWorkers[r.family],"one complete family");
  const before=await whole(r.before),after=await whole(r.after);
  need(same(r.before,W.families[r.family].native.worker),"original full worker identity "+r.family);
  let current=before;
  for(const e of r.literal_edits){need(e.count===1&&current.split(e.before).length===2,"unique forward "+r.family+" "+e.name);current=current.replace(e.before,e.after);}
  need(current===after,"entire code forward "+r.family);
  for(const e of [...r.literal_edits].reverse()){need(current.split(e.after).length===2,"unique inverse "+r.family+" "+e.name);current=current.replace(e.after,e.before);}
  need(current===before,"entire code inverse "+r.family);
  const f0=regions(before),f1=regions(after);
  need(Object.keys(f0).length===r.original_top_level_functions&&Object.keys(f1).length===r.new_top_level_functions,"complete function census "+r.family);
  const unchanged=Object.keys(f0).filter(n=>!["derive_client","source_controls"].includes(n));
  need(same(unchanged,r.whole_unchanged_functions.map(x=>x.name)),"entire unchanged function roster "+r.family);
  for(const p of r.whole_unchanged_functions)need(f0[p.name]===f1[p.name]&&same(identity(f0[p.name]),p.identity),"whole original function "+r.family+" "+p.name);
  need(same(Object.keys(f1).filter(n=>!(n in f0)),["serialized_source_derivation","source_identity_boundary_controls"]),"only two added functions "+r.family);
  for(const p of r.additional_functions)need(same(identity(f1[p.name]),p.identity),"whole added function "+r.family+" "+p.name);
  need(f1.derive_client.includes("serialized_source_derivation(A, source), paths"),"real derive return invokes boundary "+r.family);
  need(f1.source_controls.includes("boundary = source_identity_boundary_controls(A, root)")&&f1.source_controls.includes("source_identity_boundary_total=11, complete_source_identity_boundary=boundary"),"real original SOURCE entry invokes added controls "+r.family);
  const normal=f1.serialized_source_derivation;
  need(normal.includes('type(row[3]) is tuple and row[3] == ()')&&normal.includes('A.same(row[:3], ["heptatorch/_tensor.py", "Tensor", "_binary"])')&&normal.includes('A.same(saved, expected) and A.encode(saved) == raw'),"strict one-slot and full-byte boundary "+r.family);
  need(f1.source_identity_boundary_controls.includes("original.derive_client(")&&f1.source_identity_boundary_controls.includes("= derive_client(A, custody, root)")&&f1.source_identity_boundary_controls.includes('sum(row["expected_rejection"] for row in controls) == 10'),"whole actual original/current SOURCE and ten refusals "+r.family);
  currentWorkers[r.family]={pin:r.after,raw:after,functions:f1};originalWorkers[r.family]={pin:r.before,raw:before};
 }
 need(currentWorkers.arithmetic.functions.serialized_source_derivation===currentWorkers.scalar.functions.serialized_source_derivation&&currentWorkers.arithmetic.functions.source_identity_boundary_controls===currentWorkers.scalar.functions.source_identity_boundary_controls,"same complete bounded helper and controls in both modules");
 for(const r of D.json_routes){
  const beforeRaw=await whole(r.before),afterRaw=await whole(r.after),before=JSON.parse(beforeRaw),after=JSON.parse(afterRaw);
  need(same(r.before,W.families[r.family].native_input),"original input identity "+r.family);
  need(JSON.stringify(jsonRoute(before,r.operations,false,r.family),null,2)+"\n"===afterRaw,"entire JSON forward "+r.family);
  need(JSON.stringify(jsonRoute(after,r.operations,true,r.family),null,2)+"\n"===beforeRaw,"entire JSON inverse "+r.family);
  need(same(after.worker,currentWorkers[r.family].pin)&&same(after.original_native_worker,originalWorkers[r.family].pin),"current and exact original worker roles "+r.family);
  need(after.file_count===after.files.length&&after.python_count===after.files.filter(p=>p.path.endsWith(".py")).length&&after.whole_file_bytes===after.files.reduce((s,p)=>s+p.bytes,0),"complete fixed file census "+r.family);
  need(same(after.files.map(p=>p.path),[...after.files.map(p=>p.path)].sort())&&new Set(after.files.map(p=>p.path)).size===after.files.length,"exact unique Python sorted paths "+r.family);
  for(const p of before.files)need(after.files.some(q=>same(q,p)),"complete original dependency retained "+r.family+" "+p.path);
  need(same(after.native_population,before.native_population)&&same(after.execution_contract,before.execution_contract),"all native populations and execution contract unchanged "+r.family);
  currentInputs[r.family]={pin:r.after,value:after};
 }
 need(same(currentInputs.arithmetic.value.complete_client_admission_program,currentWorkers.scalar.pin),"arithmetic binds current complete scalar admission");
 const scalarConstant=currentWorkers.arithmetic.raw.match(/^SCALAR_ADMISSION_WORKER = (\{[\s\S]*?\n\})$/m);
 need(scalarConstant&&same(JSON.parse(scalarConstant[1]),currentWorkers.scalar.pin),"whole arithmetic scalar constant");
 const bodies=[];for(const p of D.causal_sources)bodies.push({pin:p,raw:await whole(p)});
 const producers=bodies.filter(x=>x.pin.path.endsWith("/source_controls.py")&&!x.pin.path.includes("canonical_import"));
 need(producers.length===2,"both exact original causal SOURCE producers");
 for(const p of producers)need(p.raw.includes('changed == [(TARGET, "Tensor", "_binary", ())]')&&p.raw.includes("changed_callable=list(changed[0])"),"complete original nested tuple producer "+p.pin.path);
 const utility=bodies.find(x=>x.pin.blob_sha==="0091a90b0ff5c4d8b38ed9b50b091fdf45e1d4c1");
 need(utility&&utility.raw.includes("def same(a, b):\n    if type(a) is not type(b):\n        return False"),"exact unchanged type-strict comparison");
 for(const name of ["arithmetic","scalar"]){const g=D.workflow_integration.families[name];need(same(g.worker,currentWorkers[name].pin)&&same(g.native_input,currentInputs[name].pin)&&g.source_expectation.source_identity_boundary_total===11,"complete workflow integration "+name);
 const prior=W.families[name].native.source_expectation;need(Object.keys(prior).every(k=>same(prior[k],g.source_expectation[k])),"all existing format-source expectations retained "+name);}
 need(D.scope.actual_CPython===false&&D.scope.actual_HIA===false&&D.scope.actual_Torch===false&&D.scope.no_native_numeric_qualification===true,"no execution or numerical qualification claim");
 return {schema:"heptatorch.i64-native-source-json-boundary.hosted-review.v1",status:"PASS_COMPLETE_CONSTRUCTION_REPLAY_ONLY",check_count:checks.length,checks,whole_files:[...cache.values()].map(x=>x.pin),whole_file_count:cache.size,whole_file_bytes:[...cache.values()].reduce((s,x)=>s+x.pin.bytes,0),code_routes:D.code_routes.map(r=>({family:r.family,literal_groups:r.literal_edits.length,whole_unchanged_functions:r.whole_unchanged_functions.length})),JSON_routes:D.json_routes.map(r=>({family:r.family,operations:r.operations.length})),actual_CPython:false,actual_HIA:false,actual_Torch:false,actual_Owner:false,native_numeric_qualification:false,full_PyTorch_qualification:false};
}
