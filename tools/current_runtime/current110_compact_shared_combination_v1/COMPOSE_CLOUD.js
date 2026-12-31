function composeCompleteParent(parent,inputs,B) {
 const need=(x,m)=>{if(!x)throw Error(m);},ascii=s=>{need(/^[\x00-\x7f]*$/.test(s),"complete ASCII source");const b=new Uint8Array(s.length);for(let i=0;i<s.length;i++)b[i]=s.charCodeAt(i);return b;},pin=s=>B.pin(ascii(s)),git=s=>B.gitsha(ascii(s));
 const profile=JSON.parse(parent["package/PROFILE.json"]),caps=profile.original14_limits;
 const schema="heptatorch.final-compact-shared-source-composition.v1",RPATH="package/source82/tools/current_runtime/source/runtime.hepta",MPATH="package/"+profile.source_manifest;
 const U=n=>"package/source82/tools/current_runtime/source/units/"+n+".hepta";
 function parse(raw,unit=false) {
  const h=/^hia-asm.v1 hepta.hia.program.v8 [A-Za-z_][A-Za-z_0-9]*\n/.exec(raw);need(h,"original source header");
  let pos=h[0].length;let exports=[];
  if(raw.startsWith("exports(",pos)){const e=raw.indexOf(")\n",pos);need(e>=0,"whole exports");exports=raw.slice(pos+8,e).split(",");need(new Set(exports).size===exports.length&&exports.every(n=>/^[A-Za-z_][A-Za-z_0-9]*$/.test(n)),"exports unique");pos=e+2;}
  need(Boolean(exports.length)===unit,"core export envelope");
  const definitions={},imports={},signatures={},calls={},ordered_calls={};
  const head=/fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\([A-Za-z_][A-Za-z_0-9]*\))\n/y;
  while(pos<raw.length){head.lastIndex=pos;const m=head.exec(raw);need(m,"complete original top-level parse "+pos);const name=m[1];need(!Object.hasOwn(signatures,name),"unique function");
   const pp=m[2]?m[2].split(","):[],rr=m[3]?m[3].split(","):[],ee=m[4]?m[4].split(","):[];
   need(pp.every(x=>/^[A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]*$/.test(x))&&pp.length<=caps.parameters&&rr.length<=caps.results&&new Set(ee).size===ee.length,"complete ordered function ABI");
   signatures[name]=JSON.stringify([pp.map(x=>x.split(":")[1]),rr,ee.sort()]);
   if(m[5]==="external()"){imports[name]=signatures[name];pos=head.lastIndex;continue;}
   const end=raw.indexOf("\nend\n",head.lastIndex);need(end>=0,"whole function end");const body=raw.slice(pos,end+5),blocks=[...body.matchAll(/^block [A-Za-z_][A-Za-z_0-9]*\(([^\n]*)\)$/gm)];
   need(blocks.length>0&&blocks.length<=caps.blocks_per_function&&blocks.every(x=>!x[1]||x[1].split(",").length<=caps.parameters),"all original block/parameter bounds");
   const targets=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(x=>x[1]);
   need(targets.length===body.split(" = call(").length-1,"whole original call syntax");ordered_calls[name]=targets;calls[name]=[...new Set(targets)];definitions[name]=body;pos=end+5;
  }
  need(Object.keys(definitions).length>0&&exports.every(n=>Object.hasOwn(definitions,n)),"all exports defined");
  need(unit||Object.keys(imports).length===0,"no aggregate imports");
  const result={definitions,imports,signatures,calls,ordered_calls,exports,functions:Object.keys(definitions).length,blocks:(raw.match(/^block /gm)||[]).length,instructions:raw.split(" = ").length-1};
  if(unit){for(const [k,v]of [["source_bytes",raw.length],["functions",Object.keys(signatures).length],["blocks",result.blocks],["instructions",result.instructions]])need(v<=caps[k],"unchanged unit cap "+k);for(const cs of Object.values(calls))need(cs.every(n=>Object.hasOwn(signatures,n)),"every callee declared");}return result;
 }
 const old=parse(parent[RPATH]);need(old.functions===4482,"original4482");
 const edits=[];
 const add=(before,after,unit)=>{const name=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(/.exec(before)?.[1];need(name&&after.startsWith("fn "+name+"(")&&old.definitions[name]===before,"complete original body "+name);need(!edits.some(x=>x.name===name),"disjoint full-body changes");edits.push({name,unit,before,after,before_pin:pin(before),after_pin:pin(after)});};
 for(const k of ["so_uget","view"])add(inputs.cursor[k].before.whole_utf8,inputs.cursor[k].after.whole_utf8,k==="so_uget"?"scan3920v1_00":"scan3920v1_25");
 add(inputs.getw_before,inputs.getw_after,"scan3920v1_00");
 for(const r of inputs.scalar.edits)add(r.before,r.after,"scan3920v1_24");
 for(const name of Object.keys(inputs.adam.whole_original_bodies))add(inputs.adam.whole_original_bodies[name],inputs.adam.whole_new_bodies[name],"scan3920v1_28");
 need(edits.length===9,"all9 disjoint original-body changes");
 function once(raw,before,after){const at=raw.indexOf(before);need(at>=0&&raw.indexOf(before,at+1)<0,"one whole exact source occurrence");return raw.slice(0,at)+after+raw.slice(at+before.length);}
 const shared=inputs.adam.shared_utf8,sharedName=inputs.adam.shared_name;
 need(!Object.hasOwn(old.definitions,sharedName),"one new function");
 const changed={...parent};let forward=parent[RPATH],reverseOrder=parent[RPATH];
 for(const e of edits){forward=once(forward,e.before,e.after);changed[U(e.unit)]=once(changed[U(e.unit)],e.before,e.after);}
 for(const e of [...edits].reverse())reverseOrder=once(reverseOrder,e.before,e.after);
 need(forward===reverseOrder,"full independent composition orders equal");forward+=shared;reverseOrder+=shared;
 let backwards=forward.slice(0,-shared.length);for(const e of [...edits].reverse())backwards=once(backwards,e.after,e.before);
 need(backwards===parent[RPATH],"whole aggregate source inverse");
 changed[RPATH]=forward;let unit28=changed[U("scan3920v1_28")];unit28=once(unit28,inputs.adam.removed_import_utf8,"");
 const ex=unit28.indexOf(")\n",unit28.indexOf("exports("));need(ex>=0,"whole28 exports");unit28=unit28.slice(0,ex)+","+sharedName+unit28.slice(ex)+shared;
 changed[U("scan3920v1_28")]=unit28;const current=parse(forward);
 need(current.functions===4483&&Object.keys(current.definitions).filter(n=>!Object.hasOwn(old.definitions,n)).join(",")===sharedName,"exact new4483 population");
 const changedNames=edits.map(e=>e.name).sort();need(JSON.stringify(Object.keys(old.definitions).filter(n=>old.definitions[n]!==current.definitions[n]).sort())===JSON.stringify(changedNames),"exact9 changes and4473 unchanged bodies");
 for(const n of Object.keys(old.signatures))need(old.signatures[n]===current.signatures[n],"every original ABI retained");
 const helperCallers=Object.keys(current.calls).filter(n=>current.calls[n].includes(sharedName)).sort();need(JSON.stringify(helperCallers)===JSON.stringify(["adam_scalar65_ua_entry","adam_scalar66_ua_entry","adam_scalar67_ua_entry"]),"only original three fixed-mode helper callers");
 for(const n of ["scan3920v1_00","scan3920v1_24","scan3920v1_25","scan3920v1_28"])need(changed[U(n)]===inputs.frozen_units[n],"whole final unit matches independently frozen candidate "+n);
 const manifest=JSON.parse(parent[MPATH]);manifest.name="current110-compact-shared-combination-v1";manifest.runtime={...manifest.runtime,sha256:pin(forward).sha256,functions:current.functions,blocks:current.blocks,instructions:current.instructions};
 const providers={},core={},units=[],dependencies={};let importedCalls=0,aggregateInstructions=0,aggregateBlocks=0,aggregateFunctions=0,totalCalls=0;
 for(const e of manifest.units){const path="package/source82/tools/current_runtime/source/"+e.path,raw=changed[path],p=parse(raw,true);e.sha256=pin(raw).sha256;
  if(["rng03","owners"].includes(e.name))need(raw===parent[path],"entire original support body unchanged");
  else{need(JSON.stringify([...p.exports].sort())===JSON.stringify(Object.keys(p.definitions).sort()),"all core definitions exported");for(const [n,b]of Object.entries(p.definitions)){need(!Object.hasOwn(core,n)&&current.definitions[n]===b,"complete unique core source partition");core[n]=e.name;}}
  for(const n of p.exports){need(!Object.hasOwn(providers,n),"unique global export");providers[n]=[e.name,p.signatures[n]];}
  for(const cs of Object.values(p.ordered_calls)){totalCalls+=cs.length;importedCalls+=cs.filter(n=>Object.hasOwn(p.imports,n)).length;}
  aggregateFunctions+=p.functions;aggregateBlocks+=p.blocks;aggregateInstructions+=p.instructions;units.push({name:e.name,path:e.path,raw,parsed:p});
 }
 need(units.length===64&&JSON.stringify(Object.keys(core).sort())===JSON.stringify(Object.keys(current.definitions).sort()),"all64 complete runtime partition");
 for(const u of units){const ds=new Set();for(const [n,sig]of Object.entries(u.parsed.imports)){need(providers[n]&&providers[n][0]!==u.name&&providers[n][1]===sig,"whole external ABI/effects");ds.add(providers[n][0]);}dependencies[u.name]=[...ds].sort();}
 const resolved=new Set();while(resolved.size<64){const ready=Object.keys(dependencies).filter(n=>!resolved.has(n)&&dependencies[n].every(v=>resolved.has(v)));need(ready.length,"acyclic64 module dependency graph");for(const n of ready)resolved.add(n);}
 const unit28Parsed=units.find(u=>u.name==="scan3920v1_28").parsed;need(Object.keys(unit28Parsed.signatures).length===256&&unit28Parsed.functions===96&&Object.keys(unit28Parsed.imports).length===160,"original unit28 signature cap");
 const sort=v=>Array.isArray(v)?v.map(sort):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,sort(v[k])])):v;
 const enc=v=>JSON.stringify(sort(v),null,2)+"\n";changed[MPATH]=enc(manifest);
 const relation={schema,parent_runtime:pin(parent[RPATH]),current_runtime:pin(forward),changed_original_functions:changedNames,new_function:sharedName,all9_complete_function_edits:edits,whole_new_function:shared,original_unit28_removed_import:inputs.adam.removed_import_utf8,original_unit28_import_offset:parent[U("scan3920v1_28")].indexOf(inputs.adam.removed_import_utf8),whole_original_function_ABIs_retained:4482,all4473_other_original_bodies_unchanged:true,both_complete_composition_orders_equal:true,complete_runtime_inverse_equal:true,only_three_original_wrappers_call_shared:helperCallers,original14_limits:caps};
 const relationRaw=enc(relation);
 profile.name=manifest.name;profile.source_counts={functions:current.functions,blocks:current.blocks,instructions:current.instructions,units_planned:64};
 const sourceChanged=Object.keys(profile.files).filter(n=>changed["package/"+n]!==parent["package/"+n]);need(sourceChanged.length===6,"exact six source-file changes");
 for(const n of sourceChanged)Object.assign(profile.files[n],pin(changed["package/"+n]));
 profile.source_derivation={schema,parent_profile:pin(parent["package/PROFILE.json"]),complete_relation:pin(relationRaw),changed_original_functions:changedNames,new_functions:[sharedName],whole_runtime_inverse_exact:true,original14_limits_unchanged:true,native_qualification:null};
 changed["package/PROFILE.json"]=enc(profile);
 const changedFileRows=Object.keys(changed).filter(n=>changed[n]!==parent[n]).sort().map(n=>({path:n,before:pin(parent[n]),after:pin(changed[n]),after_git_blob_sha:git(changed[n])}));
 need(changedFileRows.length===7,"complete seven changed private files");
 const counts={runtime:profile.source_counts,physical64:{functions:aggregateFunctions,blocks:aggregateBlocks,assignment_instructions:aggregateInstructions,total_call_sites:totalCalls,imported_call_sites:importedCalls}};
 return {files:changed,relation,relationRaw,manifest,profile,counts,changedFileRows,report:{schema,status:"PASS_COMPLETE_CLOUD_SOURCE_COMPOSITION",parent_runtime:relation.parent_runtime,current_runtime:relation.current_runtime,changed_original_functions:changedNames,new_function:sharedName,all4473_other_original_bodies_unchanged:true,all4482_original_ABIs_retained:true,whole_all64_partitions_and_effect_imports_checked:true,unchanged_physical_files:105,complete_private_files:112,complete_client14_matching_and14_canonical_unchanged:true,both_complete_composition_orders_equal:true,whole_runtime_inverse_equal:true,whole4_units_equal_frozen_candidates:true,original14_limits:caps,counts,changed_files:changedFileRows,original_Python_source_checker_executed_here:false,native_executed:false,qualification:false}};
}
