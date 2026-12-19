function reviewMain3884NativeSourceInterfaces(input,U){
 const checks=[];const ok=(value,label,detail=null)=>{checks.push({label,ok:value===true,detail});if(value!==true)throw Error(label);};
 const canon=v=>JSON.stringify(sort(v));function sort(v){if(Array.isArray(v))return v.map(sort);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,sort(v[k])]));return v;}
 const equal=(a,b)=>canon(a)===canon(b),id=U.identity;
 const core=input.core,now=input.controller,C=now.contract,old=input.parent_contract,F=now.files;
 ok(input.schema==="heptatorch.main3884.native-source-interface-review-input.v1","fixed source-interface review input");
 for(const[name,ledger]of Object.entries(core.ledgers)){
   ok(id(ledger.complete_before).sha256===ledger.original.sha256&&id(ledger.complete_after).sha256===ledger.current.sha256,"whole core pair "+name);
   let forward=ledger.complete_before;
   for(const row of ledger.edits){
     const positions=[];for(let p=forward.indexOf(row.before);p>=0;p=forward.indexOf(row.before,p+row.before.length))positions.push(p);
     ok(equal(positions,row.before_offsets)&&positions.length===row.count&&equal(id(forward),row.before_source),"complete forward original context "+name+"/"+row.ordinal);
     const next=forward.split(row.before).join(row.after);
     ok(equal(id(next),row.after_source)&&next.split(row.after).join(row.before)===forward,"complete changed body and global inverse "+name+"/"+row.ordinal);
     let restored="",at=0;for(const p of row.after_offsets){ok(next.slice(p,p+row.after.length)===row.after,"exact inverse range "+name+"/"+row.ordinal+"/"+p);restored+=next.slice(at,p)+row.before;at=p+row.after.length;}restored+=next.slice(at);
     ok(restored===forward,"complete coordinate inverse "+name+"/"+row.ordinal);forward=next;
   }
   ok(forward===core.files[name],"entire core source regenerated "+name);
 }
 const reconstructed={...core.files,"source_receipt.py":F["source_receipt.py"],"source-qualification.json":F["source-qualification.json"],"README.md":F["README.md"]};
 for(const row of now.complete_followup_edits){
   ok(reconstructed[row.path]===row.complete_before&&equal(id(row.complete_before),row.original),"full exact followup parent "+row.path+"/"+row.reason);
   ok(row.complete_before.indexOf(row.before)===row.at&&row.complete_before.split(row.before).length===2,"unique complete followup context "+row.path+"/"+row.reason);
   const after=row.complete_before.replace(row.before,row.after);
   ok(after===row.complete_after&&equal(id(after),row.current)&&after.replace(row.after,row.before)===row.complete_before,"whole followup edit and global inverse "+row.path+"/"+row.reason);
   ok(after.slice(0,row.at)+row.before+after.slice(row.at+row.after.length)===row.complete_before,"whole followup coordinate inverse "+row.path+"/"+row.reason);
   reconstructed[row.path]=after;
 }
 for(const[name,raw]of Object.entries(reconstructed))ok(F[name]===raw,"final complete native source "+name);
 ok(equal(JSON.parse(F["contract.json"]),C),"whole current contract JSON");
 for(const[name,pin]of Object.entries(C.local_inputs))ok(equal(id(F[name]),pin),"all complete local source pins "+name);
 ok(Object.keys(C.local_inputs).length===17&&Object.keys(C.repository_inputs).length===183&&Object.keys(C.base_inputs).length===215,"all17 local183 repository215 baseline inputs");
 for(const key of ["limits","source_partition_limits","source_packing_limits","base_inputs","compiler","linker","qualified_streamed_linker","recorded_builder","original_Owner_source","Owner_source","RNG_source","exact_external_interfaces","source_checker_tools","original_scoped_parser"])
   ok(equal(C[key],old[key]),"complete unchanged original "+key);
 for(const key of ["units","cold_builds","expected_application_compiler_linker_children","current_fresh_linker_native_children","native_tool_timeout_seconds","outer_phase_timeout_seconds","original_toolchain_phase_timeout_seconds","job_timeout_minutes"])
   ok(C[key]===old[key],"original count/budget "+key);
 ok(C.candidate.bytes===12706504&&C.candidate.sha256==="d6dd286c47414d25e48b042fd69e1fe8ffcb1806d72fe0a1640e119c21b842d6"&&C.functions===3884&&C.total_native_defined_functions===3912&&C.global_exports===3895&&C.import_declarations===6040,"independent complete3884 source and ABI populations");
 ok(C.source_publication_commit==="6c9506951a174155f13de471ee8fb4a9abf98000"&&C.source_preparation_publication_commit===C.source_publication_commit,"fixed published source identity");
 ok(C.Owner_imports===21&&C.Owner_source.bytes===26483&&C.current_runtime_image===null&&C.current_runtime_ELF===null&&C.current_runtime_stack===null&&C.actual_native_identity===null,"same complete21-import Owner, unexecuted new runtime");
 ok(C.compiler_executed===false&&C.linker_executed===false&&C.application_executed===false&&C.Torch_executed===false&&C.runtime_qualified===false,"new execution flags remain false");
 ok(C.original_global_source_prediction.external_calls===40265&&C.original_global_source_prediction.threshold===32768&&C.original_global_source_prediction.predicate==="external_calls < 32768"&&C.original_global_source_prediction.accepted===false,"old40265 global call prediction remains refused");
 ok(F["native-build-edits.json"]===input.parent_files["native-build-edits.json"]&&F["qualified-linker.json"]===input.parent_files["qualified-linker.json"],"full historical linker qualification and8 native-builder edits unchanged");
 const preflightLedger=JSON.parse(F["source-preflight-context-edits.json"]);
 ok(preflightLedger.complete_before===input.original_verifier&&preflightLedger.edits.length===2&&F["source_preflight.py"]===preflightLedger.complete_after,"exact two context-only original verifier edits");
 ok(preflightLedger.edits[0].before==='return {key: os.environ[key] for key in names}'&&preflightLedger.edits[0].after==='return {key: os.environ[key] for key in names if key in os.environ}',"original isolated context bridge preserves absent keys");
 ok(preflightLedger.edits[1].before==='source_publication=os.environ["GITHUB_SHA"]'&&preflightLedger.edits[1].after==='source_publication=os.environ.get("GITHUB_SHA")',"missing supervised publication remains null");
 const wantedFields='SOURCE_FIELDS = ("functions", "blocks", "instructions", "units_planned",\n                 "complete_core_bodies_matched", "global_exports", "module_dependencies", "source_sha256")';
 ok(F["source.py"].includes(wantedFields)&&input.parent_files["source.py"].includes(wantedFields),"all original complete source fields retained");
 ok(F["source.py"].includes('facts_raw = inputs.read(')&&F["source.py"].includes('identity(facts_raw) == contract["current_facts_raw"]')&&F["source.py"].includes('identity(facts_canonical) == contract["current_facts_canonical"]'),"raw and canonical facts independent full pins");
 ok(!F["source.py"].includes("actual_six_stage_composition_executed")&&!F["compose.py"].includes("actual_six_stage_composition_executed"),"old six-stage field never used for3884");
 ok(F["source.py"].includes('report["changed_parent_functions"] == ["entry", "frame_valid"]')&&F["source.py"].includes('len(composition["complete_body_derivations"]) == 16'),"exact two-plus-fourteen complete source ledger");
 ok(F["compose.py"].indexOf('receipt_reader.verify(inputs, contract)')<F["compose.py"].indexOf('verifier.before(common.ROOT, output, manifest)'),"historical complete source qualification before new source process");
 ok(F["compose.py"].includes("finally:\n        sys.argv = original_argv")&&F["source.py"].includes('sys_argv_restored=True'),"same original prepare.main CLI and finally argv restoration");
 ok(F["archive.py"].includes('"admission/wide-source/historical-source-qualification.json"'),"original source receipt in complete bounded export");
 for(const text of ["RAW_PART = 900000","MAX_STREAM = 1 << 20","MAX_ENCODED = 4 << 20","CHUNK = 16384","MAX_FILE = 16 << 20","MAX_SELECTED = 64 << 20"])
   ok(F["archive.py"].includes(text)&&input.parent_files["archive.py"].includes(text),"original complete report transport cap "+text);
 ok(F["run.py"].includes('NORMAL = ("source", "linker-source", "toolchain", "streamed-a", "streamed-b", "linker-bind", "cold")'),"seven original native phases in exact order");
 const actual={};for(const[name,raw]of Object.entries(input.actual_reports)){actual[name]=JSON.parse(raw);const row=C.source_preflight_actual_receipt.complete_original_reports.find(x=>x.path===name);ok(!!row&&equal(id(raw),row.identity),"entire actual original source report "+name);}
 ok(Object.keys(actual).length===13&&Object.values(input.actual_reports).reduce((n,r)=>n+id(r).bytes,0)===3503615,"13 complete actual source reports received for interface check");
 const report=actual["prepared/source/source-admission.json"],composition=actual["prepared/source/composition.json"],prepared=actual["prepared/report.json"],verified=actual["result.json"],component=input.component;
 ok(report.parent_functions===3870&&report.functions===3884&&report.unchanged_parent_functions===3868&&equal(report.changed_parent_functions,["entry","frame_valid"])&&equal(report.added_functions,component.append_order),"all original composition population predicates match actual JSON");
 ok(report.schema==="heptatorch.main3884-step64.actual-Python-source-admission.v1"&&report.status==="PASS_COMPLETE_3884_STEP64_CPYTHON_SOURCE_ONLY","actual whole source admission schema/status");
 ok(equal(report.current_facts_raw,C.current_facts_raw)&&equal(report.current_facts_canonical,C.current_facts_canonical)&&!equal(C.current_facts_raw,C.current_facts_canonical),"actual distinct raw/canonical facts preserved");
 ok(equal(composition.stages,report.complete_stage_inverses)&&composition.stages.length===1&&equal(composition.complete_body_derivations,report.complete_original_donor_derivations),"entire actual stage and donor reports retained");
 const stage=composition.stages[0],suffix=component.append_order.map(n=>component.complete_additions[n]).join("");
 ok(stage.name==="scalar67-step-word"&&equal(stage.before,C.composition_parent)&&equal(stage.after,C.candidate)&&equal(stage.suffix,id(suffix))&&equal(stage.suffix,component.append_identity)&&stage.global_inverse===true&&stage.coordinate_inverse===true,"entire actual source stage and suffix identity");
 ok(equal(stage.coordinates.map(r=>r.name),["entry","frame_valid"]),"two complete dispatcher coordinate order");
 let beforeEnd=0,delta=0;
 for(const row of stage.coordinates){const before=component.complete_old_dispatchers[row.name],after=component.complete_replacements[row.name];ok(Number.isInteger(row.before_offset)&&row.before_offset>=beforeEnd&&row.before_bytes===id(before).bytes&&row.after_bytes===id(after).bytes&&row.after_offset===row.before_offset+delta,"actual full dispatcher extent "+row.name);beforeEnd=row.before_offset+id(before).bytes;delta+=id(after).bytes-id(before).bytes;}
 ok(C.candidate.bytes===C.composition_parent.bytes+delta+id(suffix).bytes,"whole actual source byte conservation");
 const expected=[];
 for(const row of [...component.complete_derivations,...component.complete_dispatch_edits]){
   const body=component.complete_additions[row.name]||component.complete_replacements[row.name];ok(body===row.complete_after,"complete donor target "+row.name);
   let result;
   if("edits"in row){
     const edits=row.edits.map((edit,ordinal)=>{ok(edit.ordinal===ordinal&&edit.global_inverse===true&&edit.coordinate_inverse===true,"original full donor inverse "+row.name+"/"+ordinal);return{ordinal,before:edit.before_source,after:edit.after_source,occurrences:edit.count,global_inverse:true,coordinate_inverse:true};});
     result={name:row.name,whole_body:id(body),edits};if("basis"in row)result.basis=row.basis;
   }else{ok(row.literal_bytes===id(body).bytes&&row.whole_literal_equal===true,"whole literal donor "+row.name);result={name:row.name,literal_source:row.literal_source,literal_offset:row.literal_offset,literal_bytes:row.literal_bytes,whole_body:id(body)};}
   expected.push(result);
 }
 ok(equal(expected,composition.complete_body_derivations),"all16 complete actual derivation rows equal new binder expectation");
 ok(prepared.schema==="heptatorch.main3884-step64.complete-CPython-source-preparation.v1"&&prepared.status==="PASS_STEP_WORD3884_CPYTHON_SOURCE_AND63_CHECK_ONLY"&&prepared.functions===3884&&prepared.units_planned===63,"actual prepare API schema/status/counts");
 ok(verified.status==="PASS_COMPLETE_MAIN3884_PYTHON_SOURCE_PREFLIGHT_ONLY"&&verified.functions===3884&&verified.complete_fixed_inputs===118&&verified.actual_step_word_composition_executed===true&&verified.original_check_only_builder_executed===true,"actual verifier API schema/counts/step-word execution");
 ok(equal(prepared.complete_original_partition_report,actual["prepared/partition/partition.json"])&&equal(prepared.complete_original_build_report,actual["prepared/independent-check-only/build.json"]),"two complete original reports are carried without projection");
 const packagePins=Object.fromEntries(Object.entries(C.repository_inputs).filter(([p])=>p.startsWith(C.source_namespace+"/")).map(([p,w])=>[p.slice(C.source_namespace.length+1),w]));
 ok(equal(report.source_inputs,prepared.complete_package_inputs)&&equal(report.source_inputs,packagePins)&&Object.keys(packagePins).length===113,"all113 exact source package files match actual prepare and composition");
 ok(equal(report.complete_support,{owners:C.Owner_source,rng03:C.RNG_source,Owner_imports:21})&&report.complete_original_source_and_SSA_checks.length===3912&&report.complete_scoped_calls.length===3912&&report.complete_scoped_calls.reduce((n,r)=>n+r.calls,0)===43559,"all3912 scoped source records and43559 actual source calls retained");
 ok(report.original_protocols_64_65_66_unchanged===true&&report.new_protocol==="HTOPT067"&&equal(report.step_domain,C.step_domain)&&report.previous_numerical_qualification_transferred===false,"full float step-word domain and old protocol boundary");
 const q=C.source_preflight_actual_receipt;
 ok(equal(JSON.parse(F["source-qualification.json"]),q)&&q.run_id===50495080374&&q.job_id===155805965089&&q.workflow_id===460410161&&q.head_sha===C.source_publication_commit&&q.attempt===1,"entire correct actual source qualification tuple");
 ok(q.original_transport_source_semantic_replay_pending===true&&q.actual_CPython_source_report_qualification===true,"original pending transport field retained separately from later semantic result");
 const evidence=input.actual_evidence;
 for(const row of q.complete_evidence)ok(equal(id(evidence[row.role]),{bytes:row.bytes,sha256:row.sha256})&&equal(C.repository_inputs[row.path],{bytes:row.bytes,sha256:row.sha256}),"complete original evidence pin "+row.role);
 const semantic=JSON.parse(evidence["review/semantic"]),transport=JSON.parse(evidence["review/transport"]);
 ok(semantic.status===q.status&&semantic.predicate_count===37136&&semantic.native_qualified===false&&semantic.actual_original_CPython_source_execution===true&&semantic.source_reports_received_entirely===true,"full actual source semantic receipt admitted only within source scope");
 ok(transport.status==="PASS_COMPLETE_13_ORIGINAL_SOURCE_REPORT_BYTES"&&transport.check_count===373&&transport.complete_report_bytes===3503615&&transport.complete_streams===16&&transport.complete_chunks===55&&equal(transport.complete_original_export.missing,["prepared/failure.json"]),"complete original transport and missing success-path failure report preserved");
 const W=input.workflow;ok(W.complete_steps.length===15&&Object.keys(W.complete_source_pins).length===201,"complete native15-step201-pin workflow");
 for(const[path,pin]of Object.entries(W.complete_source_pins)){const raw=path.startsWith(C.namespace+"/")?F[path.slice(C.namespace.length+1)]:null;ok(raw!==null?equal(id(raw),pin):equal(C.repository_inputs[path],pin),"every workflow source pin "+path);}
 ok(W.unchanged_parent_steps.length===2&&W.preserved_parent_application_steps.length===3,"complete old baseline/upstream and explicit preserved old application workflow");
 for(const row of W.unchanged_parent_steps)ok(input.parent_steps[row.old_index]===W.complete_steps[row.new_index],"original full unchanged workflow step "+row.old_index);
 ok(W.complete_current_workflow.includes("--contract-sha256 "+id(F["contract.json"]).sha256)&&!/^    env:\r?$/m.test(W.complete_current_workflow),"exact archive contract argument and valid step env scope");
 ok(!W.complete_current_workflow.includes("if: false")&&W.complete_current_workflow.includes('if: "always() && steps.upload.outcome == \'failure\'"'),"source-qualified producer enabled; original limited upload retry unchanged");
 const scalarChecks={source:C.candidate,functions:C.functions,units:C.units,scoped_functions:C.total_native_defined_functions,exports:C.global_exports,imports:C.import_declarations,source_calls:43559,external_source_calls:40265,old_global_prediction_accepted:false,local_files:17,repository_inputs:183,base_inputs:215,workflow_steps:15,workflow_pins:201,original_report_files:13,original_report_bytes:3503615,runtime_children:128,fresh_linker_children:8};
 return{schema:"heptatorch.main3884.native-source.finite-interface-review.v1",status:"PASS_COMPLETE_SOURCE_INTERFACES_AND_ORIGINAL_RECEIPT_SHAPES_ONLY",checks:checks.length,complete_checks:checks,complete_counts:scalarChecks,production_files:Object.fromEntries(Object.entries(F).map(([n,r])=>[n,id(r)])),workflow:id(W.complete_current_workflow),source_qualification:q.qualification,original_failure_and_scope_retained:true,Python_executed:false,new_native_executed:false,new_Torch_executed:false,current_native_image:null,qualification:"SOURCE_REVIEW_ONLY_NEW_NATIVE_PENDING"};
}