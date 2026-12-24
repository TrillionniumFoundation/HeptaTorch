async function reviewGeometryWorkflow(H,IO,entry){
 const bodies=new Map(),requested=new Map(),checks=[];
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function need(ok,id,detail=null){if(!ok)throw Error("geometry workflow review: "+id);checks.push({id,passed:true,detail});}
 async function read(pin){
  need(pin&&typeof pin.path==="string"&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[0-9a-f]{64}$/.test(pin.sha256),"typed pin "+pin?.path);
  requested.set(pin.path+"@"+pin.blob_sha,pin);
  if(!bodies.has(pin.blob_sha)){const raw=await IO.read(pin),id=H.identity(raw);need(id.blob_sha===pin.blob_sha&&id.bytes===pin.bytes&&id.sha256===pin.sha256,"whole three identities "+pin.path);bodies.set(pin.blob_sha,raw);}
  return bodies.get(pin.blob_sha);
 }
 function block(raw,name){const m=new RegExp("^def "+name+"\\(","m").exec(raw);need(!!m,"complete function "+name);const e=raw.indexOf("\ndef ",m.index+1);return raw.slice(m.index,e<0?raw.length:e);}
 const W=JSON.parse(await read(entry.workflow_input)),files=new Map();
 need(W.schema==="heptatorch.source33-r45-geometry.actual-workflow-input.v1","workflow schema");
 for(const pin of W.files){need(!files.has(pin.path),"unique path "+pin.path);files.set(pin.path,{pin,raw:await read(pin)});}
 need(files.size===W.file_count&&W.file_count===22,"all22 complete runtime inputs");
 need(W.files.filter(p=>p.path.endsWith(".py")).length===W.python_count&&W.python_count===15,"all15 complete Python bodies");
 need(W.files.reduce((n,p)=>n+p.bytes,0)===W.full_file_bytes,"complete runtime byte count");
 const I=JSON.parse(files.get(W.repair_input.path).raw),R=JSON.parse(files.get(W.recovery_input.path).raw);
 need(same(files.get(W.repair_input.path).pin,W.repair_input),"fixed exact geometry input");
 need(same(I.programs,W.repair_programs)&&same(I.fixed_dependencies,W.repair_fixed_dependencies),"complete geometry program and dependency tables");
 need(same(I.fixed_dependencies,W.files.slice(0,I.fixed_dependencies.length)),"full ordered geometry dependency prefix");
 need(same(R.programs,W.recovery_programs)&&same(R.files,W.recovery_program_files),"complete original recovery program and dependency tables");
 need(same(R.retained_files,W.retained_files)&&R.retained_commit===W.retained_commit&&R.retained_tree===W.retained_tree,"complete retained carrier metadata");
 need(W.retained_commit==="fbacd3681ba12533e41ee1aba2cfc664490a526b"&&W.retained_files.length===68,"fixed source70 Git carrier");
 for(const group of [W.programs,W.repair_programs,W.recovery_programs])for(const [role,pin]of Object.entries(group))need(files.has(pin.path)&&same(files.get(pin.path).pin,pin),"complete executable role "+role);
 const Q=files.get(I.programs.regression.path).raw,A=files.get(I.programs.apply.path).raw,P=files.get(I.programs.geometry_proof.path).raw;
 const runner=files.get(W.programs.runner.path).raw,emitter=files.get(W.programs.emit.path).raw;
 const C=JSON.parse(files.get(I.original_contract.path).raw);
 need(same(C.limits,W.qualification.original14_limits)&&Object.keys(C.limits).length===14,"all14 original native limits");
 need(C.counts.functions===4211&&C.counts.units===52&&C.counts.external_calls===22154&&C.counts.cold_processes===53,"original complete native counts");
 need(I.whole_function_routes.length===1&&I.whole_function_routes[0].name==="r45_f64leafview_geometry","exact geometry target");
 const route=I.whole_function_routes[0];
 for(const [label,pin]of [["BEFORE",route.before],["AFTER",route.after]]){
  const m=new RegExp("^R45_"+label+" = (\".*\")\\.encode\\(\\)$","m").exec(P);need(!!m,"complete embedded "+label);
  need(JSON.parse(m[1])===files.get(pin.path).raw,"proof and application whole HIA "+label);
 }
 need(P.includes('R45_GUARD_SHA256 = "'+I.original_guard.sha256+'"'),"whole original GuardVM binding");
 need(A.includes("complete_geometry_source = proof_module.r45_source_controls(complete_actual_functions, G, guard_raw)")&&A.includes("complete_original_G_geometry_source=complete_geometry_source"),"actual full original-G producer and return");
 need(block(Q,"bootstrap").includes('"regression", custody, __file__'),"original cold self-binding role");
 need(block(Q,"source_state").includes("expected = A.verify_candidate(")&&block(Q,"source_state").includes('"complete_input_custody"'),"full source and physical-custody consumer");
 const D=JSON.parse(await read(entry.code_derivation));need(D.routes.length===3,"three code derivations");
 let groups=0;
 for(const r of D.routes){
  const old=await read(r.before),neo=await read(r.after);let f=old;
  for(const e of r.complete_literal_groups){
   need(typeof e.old==="string"&&e.old.length>0&&typeof e.new==="string"&&e.new.length>0&&Number.isSafeInteger(e.count)&&e.count>0,"typed full literal "+r.role+" "+groups);
   need(f.split(e.old).length-1===e.count,"exact forward occurrences "+r.role+" "+groups);f=f.split(e.old).join(e.new);groups++;
  }
  need(f===neo,"whole forward result "+r.role);let inverse=neo;
  for(const e of [...r.complete_literal_groups].reverse()){need(inverse.split(e.new).length-1===e.count,"exact inverse occurrences "+r.role);inverse=inverse.split(e.new).join(e.old);}
  need(inverse===old,"whole inverse result "+r.role);
  need(same(H.identity(f),r.forward_whole_identity)&&same(H.identity(inverse),r.inverse_whole_identity),"whole route endpoint identities "+r.role);
  for(const helper of r.complete_original_helpers){const x=block(old,helper.function),y=block(neo,helper.function);need(x===y&&same(H.identity(y),helper.identity),"complete preserved helper "+r.role+" "+helper.function);}
 }
 need(groups===22,"all22 full literal groups");
 need(same(D.routes[0].after,I.programs.regression)&&same(D.routes[1].after,W.programs.runner)&&same(D.routes[2].after,W.programs.emit),"final executable bindings");
 need(D.original_inner_supervisor.blob_sha==="d4341ebeaea9423433f92b1ea19807445a843724"&&same(D.original_inner_supervisor,I.programs.supervisor),"unchanged original BASE3 inner supervisor");
 need(same(D.original_outer_supervisor,W.programs.outer)&&W.programs.outer.blob_sha==="da3b245821c69fa73801fcfda751a55c6dadba61","unchanged complete ProcessTree outer supervisor");
 const cold=block(Q,"verify_cold"),qm=block(Q,"main");
 need(cold.includes('name != "scan3920v1_01"')&&cold.includes('original = C["products"][name + ".o"]')&&cold.includes('"all51 unchanged original object bytes"'),"all51 exact original object identities");
 need(cold.includes('len(B["processes"]) == 53')&&cold.includes('len(products) == 56')&&cold.includes('relocations == C["counts"]["external_calls"] == 22154'),"all53 processes56 products22154 relocations");
 need(cold.includes('len(B["limits"]) == 14')&&cold.includes('B["stack"]["maximum_path_bytes"] <= C["limits"]["stack_path_bytes"]'),"all14 limits and complete stack bound");
 need(!cold.includes('C["products"]["heptatorch"]'),"no old native-image equality gate");
 need(qm.includes('for label in ("cold-a", "cold-b"):')&&qm.includes('"two complete independent cold products differ"')&&qm.includes('"two complete stack analyses"'),"two actual independent whole-product cold builds");
 need(qm.includes('directory / "supervisor", 330,')&&qm.includes('output, {0}, True)'),"original builder330 and empty stderr");
 need(qm.includes("source33_original_four_regressions_complete=False")&&qm.includes("native_numeric_qualification_granted=False")&&qm.includes("actual_native_application_executed=False"),"cold-only authority");
 const boot=block(runner,"bootstrap"),rm=block(runner,"main"),rb=block(runner,"readback");
 need(boot.includes('a.mode in ("source", "native")')&&boot.includes('("aarch64" if source_mode else "x86_64")')&&boot.includes('("geometry-source" if source_mode else "geometry-native")'),"mode architecture and actual-job binding");
 need(boot.includes('current_name = ".geometry-source-current" if source_mode else ".geometry-current"')&&boot.includes('retained_name = ".geometry-source-retained" if source_mode else ".geometry-retained"'),"separate exact checkout paths");
 need(boot.includes('scope_prefix = "heptatorch-source33-geometry-source-" if source_mode else "heptatorch-source33-geometry-"'),"separate fresh job scopes");
 need(boot.includes('custody.read(root / ".git/HEAD")')&&boot.includes('custody.read(retained / ".git/HEAD")'),"actual detached current and retained heads");
 need(rm.includes('scope / "recovery-process", 2040, root, {0}')&&rm.includes('scope / "apply-process", 600, root, {0}')&&rm.includes('scope / "native-process", 2040, root, {0, 1}'),"outer2040/600/2040 deadlines");
 const s=rm.indexOf('        if a.mode == "source":'),e=rm.indexOf("        else:\n",s);need(s>=0&&e>s,"explicit source/native branch");
 const source=rm.slice(s,e),native=rm.slice(e);
 need(source.includes("Q.source_state(")&&source.includes('A.same(source_pin, applied["fact"])')&&source.includes("complete_recomputed_source=expected"),"ARM complete original-G recomputation");
 need(!source.includes("run_phase(")&&source.includes("actual_HIA_compilation=False"),"ARM branch invokes no compiler or application");
 need(native.includes('"regression"]["path"]), "run",')&&native.includes("complete = readback("),"native executes own SOURCE then cold and readback");
 need(rb.includes("Q.source_state(")&&rb.includes("Q.verify_cold(")&&rb.includes('old["outer_original_supervisor"]')&&rb.includes("all56 complete product bytes equal"),"complete stopped source build and process consumer");
 need(rb.includes('set(A.inventory(native)) == set(tree["files"]) | {"REPORT.json"}')&&rb.includes("custody.files[name], fact"),"exact whole output roster and physical custody");
 need(emitter.includes("E.LIMIT == 2 * 1024 * 1024")&&emitter.includes("len(roles) == 33")&&emitter.includes("len(roles) == 21")&&emitter.includes("len(excluded) == 12"),"21 and33 roles under one2MiB budget per job");
 need(emitter.includes('receipt["partial_JSON_payload_emitted"] is False')&&emitter.includes("all_unemitted_original_files_retained_in_artifact"),"complete JSON frames and full artifact retention");
 const builder=await read(entry.workflow_builder),workflow=await read(entry.workflow);
 const expected=Function(builder+";return buildWorkflow")()(W,entry.workflow_input);
 need(workflow===expected,"complete workflow byte reconstruction");
 need(!workflow.includes("    env:")&&!workflow.includes("runner.temp"),"no invalid job-level runner context");
 need((workflow.match(/      - name:/g)||[]).length===12,"two independent six-step jobs");
 need((workflow.match(/actions\/checkout@d23441a48e516b6c34aea4fa41551a30e30af803/g)||[]).length===4,"four exact pinned checkouts");
 need((workflow.match(/actions\/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02/g)||[]).length===2,"two complete pinned artifact uploads");
 const runBlocks=workflow.split("        run: |\n").slice(1).map(s=>s.split(/\n      -/)[0]);
 need(runBlocks.length===6&&runBlocks.every(s=>s.length<=21000),"six bounded run blocks");
 for(const [mode,M]of Object.entries(W.execution_modes)){
  need(workflow.includes("  "+M.job+":")&&workflow.includes("    runs-on: "+M.runner),"actual "+mode+" job platform");
  need(workflow.includes("            --mode "+mode+" \\"),"actual "+mode+" CLI");
  need(M.complete_console_roles===(mode==="source"?21:33),"actual "+mode+" role count");
 }
 need(W.qualification.source33_original_four_regressions_complete===false&&W.qualification.native_numeric_qualification_granted===false&&W.qualification.cross_job_qualification_transferred===false,"pending original4 and no numerical transfer");
 const closure=JSON.parse(await read(entry.closure));
 const expectedCurrent=[...W.files,entry.workflow_input,entry.workflow];
 need(closure.current_records.length===24&&closure.retained_records.length===68,"complete24/68 checkout closure");
 need(same(closure.current_records.map(r=>r.pin),expectedCurrent)&&same(closure.retained_records.map(r=>r.pin),W.retained_files),"exact ordered checkout identity tables");
 for(const row of closure.current_records){
  need(row.path===row.pin.path,"current closure normalized path "+row.path);
  if(row.status==="existing")need(row.tree_entry&&row.tree_entry.type==="blob"&&row.tree_entry.sha===row.pin.blob_sha,"existing exact current path "+row.path);
  else need(row.status==="new"&&row.tree_entry===null,"absent new current path "+row.path);
 }
 for(const row of closure.retained_records)need(row.path===row.pin.path&&row.tree_entry&&row.tree_entry.type==="blob"&&row.tree_entry.sha===row.pin.blob_sha,"fixed retained current tree identity "+row.path);
 return {
  schema:"heptatorch.source33-r45-geometry.workflow-hosted-review.v1",
  status:"PASS_COMPLETE_SOURCE_INTERFACES_AND_DERIVATIONS_ONLY",
  checks:checks.length,predicates:checks,
  whole_unique_bodies:bodies.size,
  whole_unique_bytes:[...bodies.values()].reduce((n,s)=>n+H.identity(s).bytes,0),
  requested_file_identities:[...requested.values()],
  current_runtime_files:W.file_count,complete_python_bodies:W.python_count,
  current_sparse_files:24,fixed_retained_sparse_files:68,jobs:2,
  source_console_roles:21,native_console_roles:33,
  maximum_run_block_characters:Math.max(...runBlocks.map(s=>s.length)),
  complete_forward_inverse_groups:groups,
  actual_CPython_executed:false,actual_HIA_compilation:false,actual_HIA_execution:false,
  source33_original_four_regressions_complete:false,
  native_numeric_qualification_granted:false,full_PyTorch_qualification:false
 };
}
