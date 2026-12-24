return async function reviewBackwardInputsSource(IO,H,Q) {
 const checks=[], readRows={}, need=(ok,name,details=null)=>{if(!ok)throw Error(name);checks.push({name,details});};
 const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
 const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const read=async p=>{if(readRows[p.blob_sha]){need(same(id(readRows[p.blob_sha].pin),id(p)),"same repeated complete identity");return readRows[p.blob_sha].raw;}
   const raw=await IO.read(p);need(same(H.identity(raw),id(p)),"whole input "+p.path);readRows[p.blob_sha]={pin:p,raw};return raw;};
 const D=JSON.parse(await read(Q.derivation)),I=JSON.parse(await read(D.input));
 need(I.schema==="heptatorch.public-backward-inputs.source-input.v1","exact new input schema");
 need(same(I.fixed_dependencies,D.input_files)&&I.file_count===145&&I.python_count===78&&I.complete_file_bytes===7461110,"entire input closure census");
 const body={};for(const p of I.fixed_dependencies)body[p.path]=await read(p);
 need(I.fixed_dependencies.map(p=>p.path).join("\n")===[...new Set(I.fixed_dependencies.map(p=>p.path))].sort().join("\n"),"unique exact ASCII dependency order");
 need(I.fixed_dependencies.reduce((s,p)=>s+p.bytes,0)===I.complete_file_bytes,"complete input byte total");
 const JI=JSON.parse(body[I.joint.input.path]),NI=JSON.parse(body[I.none_client.input.path]);
 const all=[...Object.values(I.programs),I.joint.program,I.joint.input,I.none_client.program,I.none_client.input,I.function_packet,I.final_manifest_source,I.client_delta,I.final_tensor,I.new_case_program,I.original_None_case_program,...Object.values(I.new_unit_sources),...JI.fixed_dependencies,...NI.files];
 const closure={};for(const p of all){need(!closure[p.path]||same(closure[p.path],p),"one complete source identity "+p.path);closure[p.path]=p;}
 need(same(Object.keys(closure).sort().map(p=>closure[p]),I.fixed_dependencies),"all transitive ancestor and new runtime dependencies");
 const beforeUtility=body[I.joint.program.path],afterUtility=body[I.programs.apply.path];
 const region=r=>r.slice(r.indexOf("def need("),r.indexOf("def bind_input(")>=0&&r===beforeUtility?r.indexOf("def bind_input("):r.indexOf("def put_report("));
 need(region(beforeUtility)===region(afterUtility)&&same(H.identity(region(beforeUtility)),D.whole_utility_region.identity),"all original utility functions and Custody byte identical");
 const packet=JSON.parse(body[I.function_packet.path]),manifest=JSON.parse(body[I.final_manifest_source.path]);
 const oldM=JSON.parse(await read(D.original_manifest));
 need(manifest.units.length===53&&manifest.units[0].name==="rng03"&&manifest.units.at(-1).name==="owners","complete53 support/module order");
 need(manifest.runtime.functions===4230&&manifest.runtime.blocks===43415&&manifest.runtime.instructions===199407&&manifest.runtime.sha256===I.expected_runtime.sha256,"complete actual aggregate count and full hash binding");
 let backM=JSON.parse(JSON.stringify(manifest));backM.name=oldM.name;backM.runtime=oldM.runtime;backM.units=backM.units.filter(e=>e.name!==I.new_unit);
 for(const name of I.changed_existing_units)backM.units[backM.units.findIndex(e=>e.name===name)]=oldM.units.find(e=>e.name===name);
 need(JSON.stringify(canon(backM),null,2)+"\n"===await read(D.original_manifest),"whole canonical manifest inverse");
 const functionRows=packet.new_functions.concat(packet.changed_functions),headers={},unitFacts=[];
 const defs=raw=>Object.fromEntries([...raw.matchAll(/^fn ([^\s(]+)[^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n/gm)].map(m=>[m[1],m[0]]));
 const external=raw=>Object.fromEntries([...raw.matchAll(/^fn ([^\s(]+)[^\n]* external\(\)\n/gm)].map(m=>[m[1],m[0]]));
 for(const p of Object.values(I.new_unit_sources)){const raw=body[p.path];for(const m of raw.matchAll(/^fn ([^\s(]+)[^\n]*\n/gm))headers[m[1]]=m[0].trimEnd();}
 for(const row of functionRows)need(same(H.identity(row.body),row.identity),"complete changed/new function "+row.name);
 for(const row of packet.changed_functions.concat(packet.new_functions.filter(r=>r.before_name))){
  let out=row.before_body;for(const e of row.edits){need(Number.isInteger(e.count)&&e.count>0&&e.old&&e.new&&e.old!==e.new&&out.split(e.old).length-1===e.count,"literal forward count "+row.name);out=out.split(e.old).join(e.new);}
  need(out===row.body,"whole function forward "+row.name);
  for(const e of [...row.edits].reverse()){need(out.split(e.new).length-1===e.count,"literal inverse count "+row.name);out=out.split(e.new).join(e.old);}
  need(out===row.before_body&&same(H.identity(out),row.before_identity),"whole function inverse "+row.name);
 }
 const typed=Function(await read(D.typed_checker))()(functionRows,headers);
 need(same(typed,packet.complete_typed_SSA)&&typed.length===21,"all21 independent typed SSA checks");
 for(const unit of packet.units){const raw=body[unit.pin.path],local=defs(raw),imports=external(raw),calls=[...raw.matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1]);
  for(const target of calls)need(Object.hasOwn(local,target)||Object.hasOwn(imports,target),"complete actual declared callee "+unit.name+":"+target);
  const got={name:unit.name,functions:Object.keys(local).length,signatures:Object.keys(local).length+Object.keys(imports).length,blocks:[...raw.matchAll(/^block /gm)].length,instructions:raw.split(" = ").length-1,bytes:H.identity(raw).bytes,imports:Object.keys(imports).length};
  need(same(got,packet.unit_stats.find(x=>x.name===unit.name)),"whole module statistics "+unit.name);
  need(got.signatures<=256&&got.blocks<=2560&&got.instructions<=8192&&got.bytes<=1048576,"all unchanged module capacity bounds "+unit.name);
  if(unit.before){const before=await read(unit.before),oldDefs=defs(before),oldImports=external(before),change=packet.changed_functions.find(x=>Object.hasOwn(oldDefs,x.name));need(change&&oldDefs[change.name]===change.before_body,"unique original changed owner "+unit.name);
   let reconstructed=before.replace(change.before_body,change.body);
   const additions=packet.new_functions.filter(r=>packet.complete_function_ownership[r.name]===unit.name);
   const localSet=new Set([...Object.keys(oldDefs),...additions.map(r=>r.name)]);
   const missing=[...new Set([...((reconstructed+additions.map(r=>r.body).join("")).matchAll(/\{"function":"([^"]+)"\}/g))].map(m=>m[1]).filter(n=>!localSet.has(n)&&!Object.hasOwn(oldImports,n)))].sort();
   need(same(missing,unit.added_imports),"exact additional imports "+unit.name);
   const first=Object.keys(oldDefs)[0],at=reconstructed.indexOf(first===change.name?change.body:oldDefs[first]);need(at>=0,"complete import insertion boundary");
   reconstructed=reconstructed.slice(0,at)+missing.map(n=>headers[n].replace(/entry\([^)]*\)$/,"external()")+"\n").join("")+reconstructed.slice(at)+additions.map(r=>r.body).join("");
   const e=reconstructed.match(/^exports\(([^)]*)\)\n/m);need(e,"complete original exports");
   reconstructed=reconstructed.replace(e[0],"exports("+[...new Set(e[1].split(",").concat(additions.map(r=>r.name)))].sort().join(",")+")\n");
   need(reconstructed===raw,"whole independently generated unit "+unit.name);
  }else{const additions=packet.new_functions.filter(r=>packet.complete_function_ownership[r.name]===unit.name),localSet=new Set(additions.map(r=>r.name));
   const importsList=[...new Set(additions.flatMap(r=>[...r.body.matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1])).filter(n=>!localSet.has(n)))].sort();
   const made="hia-asm.v1 hepta.hia.program.v8 "+unit.name+"\nexports("+[...localSet].sort().join(",")+")\n"+importsList.map(n=>headers[n].replace(/entry\([^)]*\)$/,"external()")+"\n").join("")+additions.map(r=>r.body).join("");
   need(made===raw,"whole independently generated new high module");
  }unitFacts.push(got);
 }
 const delta=JSON.parse(body[I.client_delta.path]);let tensor=await read(delta.before);
 for(const e of delta.edits){need(Number.isInteger(e.count)&&e.count>0&&tensor.split(e.old).length-1===e.count,"complete client literal forward");tensor=tensor.split(e.old).join(e.new);}
 need(tensor===body[I.final_tensor.path],"whole current public Tensor forward");
 for(const e of [...delta.edits].reverse()){need(tensor.split(e.new).length-1===e.count,"complete client literal inverse");tensor=tensor.split(e.new).join(e.old);}
 need(tensor===await read(delta.before),"whole original public Tensor inverse");
 const expected14=Object.fromEntries(Object.entries(NI.client_before14).map(([name,p])=>[name,id(p)]));expected14["heptatorch/_tensor.py"]=id(I.final_tensor);
 need(same(expected14,I.expected_client14)&&Object.keys(expected14).length===14,"complete final14 and all thirteen unchanged files");
 need(Object.keys(I.future_original46_objects).length===46&&same(I.future_original46_objects,Object.fromEntries(Object.entries(JI.future_unchanged_object_expectations).filter(([name])=>!["scan3920v1_14.o","scan3920v1_22.o"].includes(name)))),"all46 future original object gates without new-image qualification");
 need(I.original_recovered_source_paths.length===70&&I.added_source_paths.length===1&&I.changed_joint_source_paths.length===4&&D.complete_success_output_files===170,"whole original/final physical output populations");
 const ap=body[I.programs.apply.path],src=body[I.programs.controls.path];
 for(const exact of ["J.calculate(\n","J.verify_candidate(repository, JI, parent_source, parent_client,","builder.check_sources(","original_summary[\"global_exports\"] + 19","same(summary[\"module_dependencies\"], packet[\"complete_module_dependencies\"])","read_source_report(repository, I, input_pin, parent_source, parent_client, output, custody)","limit=64 << 20","source_cases.case_plan(), old_cases.case_plan()"])need(ap.includes(exact),"actual complete apply interface "+exact);
 for(const exact of ["old_controls.exercise(package)","old_controls.require_after(package, preserved)","A.same(previous, preserved)","observations[\"total\"] == 64","len(observations[\"routes\"]) == 42","len(mutants) == 8","type(edit[\"count\"]) is int"])need(src.includes(exact),"actual complete source-control interface "+exact);
 need(!ap.includes("sys.modules[__name__]"),"loaded unregistered library uses explicit utility context");
 await read(D.root_complete_aggregate_derivation);await read(D.independent_module_peer);await read(Q.readme);
 return {schema:"heptatorch.public-backward-inputs.hosted-source-entry-review.v1",status:"PASS_COMPLETE_HOSTED_SOURCE_ENTRY_DERIVATION_ONLY",check_count:checks.length,checks,whole_files:Object.values(readRows).map(x=>x.pin).sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0),whole_file_count:Object.keys(readRows).length,whole_bytes:Object.values(readRows).reduce((s,x)=>s+x.pin.bytes,0),complete21_typed_checks:typed,complete_three_unit_facts:unitFacts,actual_CPython:false,actual_HIA:false,actual_Torch:false,native_numeric_qualification:false,actual_runtime_prerequisites_pending:true};
};
