
return async function reviewClosedRoundSource(IO,H,PACK) {
 "use strict";
 let checks=0;const need=(v,m)=>{checks++;if(!v)throw Error("closed-round full SOURCE: "+m);};
 const canon=v=>v&&typeof v==="object"?(Array.isArray(v)?v.map(canon):Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])]))):v;
 const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b)),id3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),id2=p=>({bytes:p.bytes,sha256:p.sha256});
 const memo=new Map,hash=b=>{if(!memo.has(b))memo.set(b,H.identity(b));return memo.get(b);},bodies=new Map,facts=new Map;
 function record(p,b){need(typeof b==="string"&&same(hash(b),id3(p)),"complete three-identity bytes "+p.path);const k=p.path+"@"+p.blob_sha;need(!bodies.has(k)||bodies.get(k)===b,"full repeated input unchanged");bodies.set(k,b);facts.set(k,{path:p.path,...id3(p)});return b;}
 async function read(p){const k=p.path+"@"+p.blob_sha;if(bodies.has(k))return record(p,bodies.get(k));return record(p,await IO.read(p));}
 const I=JSON.parse(await read(PACK.input)),D=JSON.parse(await read(I.derivation)),code=await read(I.program),PI=JSON.parse(await read(I.parent_input)),PD=JSON.parse(await read(D.parent_derivation));
 const CI=JSON.parse(await read(D.function_component.input)),byPath=new Map(I.files.map(p=>[p.path,p]));
 const pm=JSON.parse(await read(CI.original_all11.manifest));need(same(pm,{schema:CI.original_all11.schema,original_path:CI.original_all11.original_path,whole:CI.original_all11.whole,parts:CI.original_all11.parts,method:CI.original_all11.method}),"complete original all11 carrier");
 let all11="",proofOffset=0;for(const p of pm.parts){const q=byPath.get(p.path);need(q&&same(id3(q),id3(p))&&p.offset===proofOffset,"all11 exact original physical parts");all11+=await read(q);proofOffset+=q.bytes;}
 need(proofOffset===1175802&&same(hash(all11),pm.whole),"all11 original complete whole bytes");
 const all11Pin=byPath.get(pm.original_path);need(all11Pin&&same(id3(all11Pin),pm.whole),"original physical ALL11 path stays a required runtime input");record(all11Pin,all11);
 for(let at=0;at<I.files.length;at+=8){const ps=I.files.slice(at,at+8),rs=await Promise.allSettled(ps.map(p=>bodies.has(p.path+"@"+p.blob_sha)?Promise.resolve(bodies.get(p.path+"@"+p.blob_sha)):IO.read(p)));for(let j=0;j<ps.length;j++){need(rs[j].status==="fulfilled","whole runtime body "+ps[j].path);if(rs[j].status!=="fulfilled")throw rs[j].reason;record(ps[j],rs[j].value);}}
 function fixed(p){const q=byPath.get(p.path);need(q&&same(id3(q),id3(p)),"declared complete runtime pin "+p.path);const b=bodies.get(p.path+"@"+p.blob_sha);need(typeof b==="string"&&same(hash(b),id3(p)),"whole fixed runtime bytes "+p.path);return b;}
 need(I.schema==="heptatorch.main-f32-current86.closed-round.input.v1"&&I.profile===D.profile&&I.execution_ready===true,"bound separate seven-function SOURCE profile");
 need(I.file_count===I.files.length&&I.file_count===byPath.size&&I.file_count===PACK.expected_runtime.files&&I.python_files===I.files.filter(p=>p.path.endsWith(".py")).length&&I.python_files===PACK.expected_runtime.python_files&&I.full_file_bytes===I.files.reduce((s,p)=>s+p.bytes,0)&&I.full_file_bytes===PACK.expected_runtime.full_file_bytes,"entire runtime input census");
 need(PI.file_count===758&&PI.python_files===96&&PI.full_file_bytes===89192302,"complete independently published BN758 parent");
 for(const p of PI.files)need(same(byPath.get(p.path),p),"all758 parent inputs exactly retained");
 for(const k of ["program","parent_program","parent_input","parent_ready","function_component"])need(same(I[k],D[k]),"fixed complete producer dependency "+k);
 need(same(PI.program,D.parent_program)&&same(PI.derivation,D.parent_derivation)&&same(PD.source82_after,D.source82_before)&&same(PD.after_runtime,D.before_runtime)&&same(PD.after_counts,D.before_counts)&&same(PD.client14,D.client14),"actual BN complete endpoint maps");
 for(const[a,b]of [["source_runtime","after_runtime"],["source_counts","after_counts"],["source82","source82_after"],["client14","client14"],["original14_limits","original14_limits"]])need(same(I[a],D[b]),"entire after descriptor mapping "+a);
 const limits={blocks:2560,blocks_per_function:256,functions:256,image_bytes:16777216,instructions:8192,link_bytes:33554432,object_bytes:1048576,objects:64,parameters:16,results:3,source_bytes:1048576,stack_bytes:8388608,stack_path_bytes:8384512,stack_reserve_bytes:4096};
 need(same(I.original14_limits,limits)&&same(PI.original14_limits,limits)&&same(CI.limits,limits),"all original fourteen limits");
 need(CI.parent_unbound===true&&CI.original_files.length===29&&CI.files===29&&CI.python===5&&CI.bytes===1953878&&same(CI.program,D.function_component.program),"original function component kept unbound and frozen");
 for(const p of CI.original_files)fixed(p);
 fixed(CI.original_local_component);fixed(D.function_component.ready);
 const capsules={};
 for(const key of ["closed","round"]){const cap=D.original_capsules[key],local={};for(const[path,p]of Object.entries(cap.files)){need(path===p.path&&path.startsWith(cap.prefix+"/"),"original exact capsule path");local[path.slice(cap.prefix.length+1)]=fixed(p);}
  const lock=JSON.parse(local["LOCK.json"]);need(same(Object.keys(local).sort(),[...Object.keys(lock.files),"LOCK.json"].sort())&&Object.keys(lock.files).length===cap.locked_file_count&&Object.keys(local).length===(key==="closed"?24:15),"entire39 original inventory");
  for(const[n,p]of Object.entries(lock.files))need(p.mode===420&&same(id2(hash(local[n])),id2(p)),"complete original LOCK file bytes and mode "+n);
  need(local["LOCK.json"]===fixed(cap.lock),"whole original fixed LOCK");capsules[key]={local,cap};
 }
 need(capsules.closed.local["variants/closed-f32-cfg/ALL11_EFFECT_EQUIVALENCE.json"]===all11,"original ALL11 required physical file equals both carriers");
 const ch=JSON.parse(capsules.closed.local["HISTORY.json"]),ri=JSON.parse(capsules.round.local["SOURCE_INDEX.json"]);
 need(ch.records.length===3&&same(ch,D.original_history.closed),"all original closed history records");
 need(same(D.original_history.round,{source_index:hash(capsules.round.local["SOURCE_INDEX.json"]),original_source_pin:ri.original_source_pin,original_cold_pin:ri.original_cold_pin}),"whole original round source/cold provenance");
 const foundation=await read(PACK.foundation),F=Function(foundation+";return {parseCompleteHIA,completePythonDefinitions};")();
 const helperRaw={};for(const[k,p]of Object.entries(PACK.helpers))helperRaw[p.path]=await read(p);
 const extraRaw={};for(const p of [D.function_component.handoff,D.function_component.source_review])extraRaw[p.path]=await read(p);
 const modelRaw=await read(PACK.model),derive=Function(modelRaw+";return deriveClosedRoundSource;")();
 async function carrier(pin,expected,label){
  const v=JSON.parse(await read(pin));need(v.schema==="heptatorch.complete-utf8-parts.v1"&&v.encoding==="utf8-exact-concatenation"&&same(v.original,expected)&&v.parts.length===v.part_count&&v.whole_bytes===expected.bytes,"full runtime carrier schema "+label);
  let result="",offset=0;for(let j=0;j<v.parts.length;j++){const p=v.parts[j];need(p.ordinal===j&&p.byte_offset===offset&&p.pin.bytes<=700000,"complete source carrier boundaries");result+=await read(p.pin);offset+=p.pin.bytes;}
  need(offset===expected.bytes&&same(hash(result),expected),"full source carrier whole bytes "+label);return result;
 }
 need(same(D.parent_runtime_carrier,PD.published_after_runtime_carrier),"actual final BN source carrier");
 const parentRaw=await carrier(D.parent_runtime_carrier,D.before_runtime,"BN");
 const rp=PI.files.find(p=>p.path==="continuation/main_f32_actual_source_recovery_v1/input.json");need(!!rp,"complete original source recovery input");
 const RI=JSON.parse(fixed(rp)),EX=JSON.parse(fixed(RI.history.export_manifest));
 function bodyByIdentity(p,n,domain){
  const pins=PI.files.filter(q=>q.blob_sha===p.blob_sha);if(pins.length){need(pins.every(q=>same(id3(q),p)),"all exact current physical source aliases");return fixed(pins[0]);}
  const row=EX.domains[domain][n];need(row&&same(id3(row.original),p),"whole immutable original recovery map");let raw="",offset=0;for(const part of row.parts){const q=RI.parts[part.blob_sha];need(q&&part.offset===offset&&same(id3(q),id3(part)),"complete original whole-body parts");raw+=fixed(q);offset+=part.bytes;}need(offset===p.bytes&&same(hash(raw),p),"full original bytes assembled");return raw;
 }
 const SOURCE="tools/current_runtime/source/",RUNTIME=SOURCE+"runtime.hepta",MANIFEST=SOURCE+"manifest.json",before={},clients={};
 for(const[n,p]of Object.entries(D.source82_before)){before[n]=n===RUNTIME?parentRaw:bodyByIdentity(p,n,"parent82");need(same(hash(before[n]),p),"all82 actual complete source preimages "+n);}
 for(const[n,p]of Object.entries(D.client14)){clients[n]=bodyByIdentity(p,n,"client14");need(same(hash(clients[n]),p),"all14 separate complete client bytes "+n);}
 for(const row of PD.after_files)need(fixed(row.pin)===before[row.source_path],"actual complete BN after file");
 const modelRead=p=>Object.hasOwn(helperRaw,p.path)?helperRaw[p.path]:fixed(p);
 const actual=derive(H,F,modelRead,PI,PD,CI,PACK.helpers,before,clients);checks+=actual.checks;
 const after=actual.after;
 need(same(actual.beforeCounts,D.before_counts)&&same(actual.afterCounts,D.after_counts)&&same(actual.deltas,D.source_deltas),"all actual aggregate/unit/source call counts and deltas");
 need(same(actual.afterCounts,{functions:4396,blocks:44739,instructions:208818,units:64,external_calls:24218})&&same(actual.deltas,{runtime_bytes:-4011,blocks:-14,instructions:-69,external_calls:-2,call_instructions:-8}),"fixed measured final source population");
 need(same(actual.rows,D.changed_functions)&&same(actual.importProof,D.local_import_projection),"all seven full endpoints and exact unit11 single-LF insertion");
 need(same(actual.records,D.module_plan.complete_units)&&same(actual.dependencies,D.module_plan.dependencies)&&same(actual.layers,D.module_plan.topological_layers)&&same(actual.changedUnits,D.module_plan.changed_units),"full64 records/DAG/layers");
 for(const[n,b]of Object.entries(after))need(same(hash(b),D.source82_after[n]),"all82 complete after identities "+n);
 const changes=Object.keys(before).filter(n=>before[n]!==after[n]).sort();need(same(changes,D.changed_source_paths)&&changes.length===6&&82-changes.length===76,"exact six changed physical source files");
 for(const row of D.after_files)need(fixed(row.pin)===after[row.source_path],"all five complete published unit/manifest files");
 need(same(actual.scopeRecords,D.complete_scope_functions)&&same(actual.guardRecords,D.complete_guard_functions)&&same(actual.beforeCallers,D.actual_complete_before_callers)&&same(actual.afterCallers,D.actual_complete_after_callers)&&same(actual.edgeChanges,D.complete_caller_edge_changes),"all11 scope/three guards/all64 full caller records");
 for(const[k,v]of Object.entries(D.retained_parent_bindings))need(same(v,PD[k]),"whole retained original parent binding "+k);
 const old=F.parseCompleteHIA(before[RUNTIME]),next=F.parseCompleteHIA(after[RUNTIME]),targets=Object.keys(CI.targets);
 for(const row of PD.changed_functions)need(!targets.includes(row.name)&&old.definitions[row.name]===next.definitions[row.name]&&same(hash(next.definitions[row.name]),row.after),"complete admitted BN function unchanged");
 need(before["tools/current_runtime/build.py"]===after["tools/current_runtime/build.py"]&&hash(after["tools/current_runtime/build.py"]).blob_sha==="75f3101e540c4ea23386a9810b0a5f86e5a6b61a","unchanged strict original builder");
 const candidateRaw=await carrier(D.published_after_runtime_carrier,D.after_runtime,"closed-round");need(candidateRaw===after[RUNTIME],"full published candidate equals independently derived aggregate");
 const byName=new Map(F.completePythonDefinitions(code).map(r=>[r.name,r])),py=[...byName.values()];
 need(same(py.filter(r=>r.indent===0).map(r=>r.name),["require","identity","initial_read","module","require_bound","bind","services","read_component","compose_current","import_projection","construct","verify_typed","all_unit_callers","verify_hia","calculate","read_source","run_source","main"]),"complete eighteen production functions");
 const draft=await read(D.complete_program_derivation.before),draftDefs=new Map(F.completePythonDefinitions(draft).map(r=>[r.name,r]));let full=draft;
 for(const o of D.complete_program_derivation.operations){need(full.split(o.before).length===2,"each complete unique producer literal");full=full.replace(o.before,o.after);}need(full===code,"entire six-literal final producer");
 for(const o of D.complete_program_derivation.operations.slice().reverse()){need(full.split(o.after).length===2,"each full inverse literal");full=full.replace(o.after,o.before);}need(full===draft&&D.complete_program_derivation.operations.length===6,"entire producer inverse");
 const untouched=[];for(const[name,row]of byName){if(["require_bound","import_projection"].includes(name))continue;need(row.body===draftDefs.get(name).body,"every other complete original draft function byte-equal");untouched.push(name);}
 need(byName.get("import_projection").body.includes("inserted = declaration\n")&&!byName.get("import_projection").body.includes('inserted = declaration + b"\\n"'),"fixed declaration already contains its one LF");
 const originalBuilder=before["tools/current_runtime/build.py"];need(originalBuilder.includes("match = HEADER.match(raw, cursor)")&&originalBuilder.includes('"unparsed HIA top-level bytes at "'),"original strict physical parser remains unchanged");
 const args=name=>/^def \w+\(([\s\S]*?)\):/.exec(byName.get(name).body)[1].split(",").map(x=>x.trim());
 const completeArgs=["root","P","R","bn_binding","I","input_fact","recovery_output","source_output","client_output","adamw_output","fourteen_output","conv_output","remaining_output","parameters_output","pool_output","dropout_output","gather_output","pure_shrink_output","batchnorm_output","output"];
 need(same(args("bind"),["repository","input_path","input_sha256"]),"three-argument bound entry");
 for(const name of ["calculate","run_source","read_source"])need(same(args(name),completeArgs),"complete twenty positional arguments "+name);
 need(same(args("construct"),completeArgs.filter(n=>n!=="input_fact"&&n!=="output")),"complete construct actual parent directories");
 const compact=s=>s.replace(/\s+/g," ");
 const calls={
 bind:['P.bind(root, root / PARENT_INPUT["path"], PARENT_INPUT["sha256"])','return root, P, R, bn_binding, I, input_fact','for pin in bn_binding[4]["files"]','sys.flags.no_site','not sys.flags.optimize'],
 services:['A, C = P.services(bn_binding[3])','return A, C'],
 construct:['P.read_source(*bn_binding, recovery_output, source_output, client_output, adamw_output, fourteen_output, conv_output, remaining_output, parameters_output, pool_output, dropout_output, gather_output, pure_shrink_output, batchnorm_output)','PASS_COMPLETE_STOPPED_BATCHNORM_CFG_PUBLIC_SOURCE_READBACK','A.check_sources(B, R, batchnorm_output / "source82", before)','require(inverse == before'],
 read_component:['len(originals) == CI["files"] == 29','offset == 1175802','raws[pm["original_path"]] == all11','reader.inventory(ns, "LOCK.json", cap["lock"])','len(cap["files"]) == (24 if key == "closed" else 15)'],
 compose_current:['K.compose_functions( B, parsed, owners, component["closed_namespace"], component["closed_index"], component["closed_reader"], component["closed_transform"], component["all11"], component["round_namespace"], component["round_index"], component["round_reader"], component["round_transform"])','component["closed_reader"].enc(effect)','effect["BatchNorm_scope_invoked_on_combined_map"] is False'],
 verify_hia:['K.verify_physical_after( B, old, new, old_units, new_units, old_owners, new_owners, old_summary, new_summary, projected, original_limits=ORIGINAL_LIMITS)','all_unit_callers(B, old_units, tracked)','all_unit_callers(B, new_units, tracked)','len(scope_records) == 11','len(guard_records) == 3','verify_typed(R, component["typed"], old, list(TARGETS))','verify_typed(R, component["typed"], new, list(TARGETS))'],
 calculate:['A.check_sources(B, R, batchnorm_output / "source82", before)','A.check_sources(B, R, output / "source82", after)','C.import_complete_client(R, output, D["client14"])','imports, parent["report"]["value"]["actual_python_source_import"]','"source82_changed": 6, "source82_unchanged": 76'],
 read_source:['raw == R.encode(value) and R.same(R.decode(raw), value)','PASS_COMPLETE_STOPPED_CLOSED_ROUND_PUBLIC_SOURCE_READBACK'],
 run_source:['not output.exists() and not output.is_symlink()','R.write_new(output / "REPORT.json", R.encode(value))'],
 main:['"batchnorm-output"','"batchnorm_output"','(*bound, *previous, output)']};
 for(const[n,parts]of Object.entries(calls))for(const t of parts)need(compact(byName.get(n).body).includes(compact(t)),"whole original positive SOURCE call "+n+"/"+t);
 for(const[name,p]of [["PARENT",I.parent_program],["PARENT_INPUT",I.parent_input],["PARENT_READY",I.parent_ready],["COMPONENT_PROGRAM",D.function_component.program],["COMPONENT_INPUT",D.function_component.input],["COMPONENT_READY",D.function_component.ready],["TYPED_HELPERS",D.typed_helpers]]){const m=new RegExp("^"+name+" = (.+)$","m").exec(code);need(m&&same(JSON.parse(m[1]),p),"exact complete production constant "+name);}
 need(!/\.(?:prepare_variant|cold)\(/.test(code)&&!code.includes("subprocess")&&!code.includes("source_state"),"no old hardcoded producer/cold or source-state mutation");
 const componentCode=fixed(D.function_component.program),componentFunctions=F.completePythonDefinitions(componentCode),compose=componentFunctions.find(r=>r.name==="compose_functions").body;
 for(const t of ["C.verify_scope(closed_namespace, V, old, owners, M, G)","G.full_local_cfg_projection(before.decode())","C.enc(all11) == original_all11_bytes","T.alias_transform(round_definitions)","R.enc(round_proof) == R.read(round_namespace / \"PROOF.json\")","before_callers, after_callers = callers(M, old[\"definitions\"]), callers(M, left)"])need(compact(compose).includes(compact(t)),"frozen composer actually invokes original full scope/effect/alias gate");
 const rolePins=[...PI.files,D.parent_input,D.parent_ready,...CI.original_files,CI.original_local_component,D.function_component.input,D.function_component.ready,I.program,I.derivation,...D.after_files.map(r=>r.pin),D.typed_helpers,...Object.values(D.original_capsules).flatMap(c=>Object.values(c.files))],runtime=new Map;
 for(const p of rolePins){need(!runtime.has(p.path)||same(runtime.get(p.path),p),"full immutable role union");runtime.set(p.path,p);}need(same([...runtime.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0),I.files),"exact complete inherited and added runtime roster");
 for(const k of ["actual_CPython_executed","actual_compile_executed","actual_native_executed","qualification_transferred"])need(I[k]===false,"no execution qualification transferred");
 const whole=[...facts.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:a.blob_sha<b.blob_sha?-1:a.blob_sha>b.blob_sha?1:0);
 return {schema:"heptatorch.main-f32-current86.closed-round.hosted-source-review.v1",status:"PASS_COMPLETE_CLOSED_ROUND_SOURCE_REVIEW_ONLY",checks,
 input:PACK.input,program:I.program,derivation:I.derivation,whole_files:whole.length,whole_bytes:whole.reduce((s,p)=>s+p.bytes,0),whole_inputs:whole,
 runtime_census:{files:I.file_count,python_files:I.python_files,bytes:I.full_file_bytes,all758_BN_runtime_files_preserved:true},
 actual_parent:{program:I.parent_program,input:I.parent_input,ready:I.parent_ready,runtime:D.before_runtime,counts:actual.beforeCounts},
 after_runtime:D.after_runtime,after_counts:actual.afterCounts,source_deltas:actual.deltas,source82_after:D.source82_after,whole_current_client14:D.client14,
 original_component:D.function_component,original_capsule_files:{closed:24,round:15},all11_complete_proof:{original_path:pm.original_path,identity:hash(actual.all11Raw),exact_reconstruction_and_original_algorithm:true},
 complete_selected_effect_identity:hash(actual.selectedRaw),complete_alias_effect_identity:hash(actual.aliasRaw),
 original_scope_functions:actual.scopeRecords,original_guard_functions:actual.guardRecords,complete_all64_caller_maps_fixed_in_derivation:true,complete_caller_edge_changes:actual.edgeChanges,
 complete_typed_states:{before:actual.typedBefore,after:actual.typedAfter},module_records:actual.records,module_dependencies:actual.dependencies,module_layers:actual.layers,
 local_import_projection:actual.importProof,all82_inverse:true,whole_other_functions_unchanged:4389,whole_other_units_unchanged:60,whole_other_source_files_unchanged:76,unchanged_current_clients:14,
 production_complete_functions:py.map(r=>({name:r.name,identity:hash(r.body),complete_source_read:true})),original_draft_unchanged_functions:untouched,complete_program_literal_count:6,original14_limits:limits,
 boundaries:{hosted_JavaScript_source_review:true,original_all11_and_four_effects_and_three_alias_proof_recomputed:true,production_calls_actual_original_Python_modules:true,
 original_all11_hosted_input_reconstructed_from_two_whole_parts:true,original_all11_runtime_path_required:true,actual_CPython_executed:false,actual_compile_executed:false,actual_link_executed:false,actual_native_executed:false,actual_Torch_executed:false,qualification_transferred:false,
 native_image_savings_measured:false,historical_image_savings_added:false,new_test_population:false,old_BN_Pure_or_other_parent_author_entries_reexecuted:false,refs_written:false}
 };
}
