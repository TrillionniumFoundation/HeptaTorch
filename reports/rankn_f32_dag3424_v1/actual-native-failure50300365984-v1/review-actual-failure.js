function reviewComplete3424ActualNativeFailure(p,identity) {
"use strict";
const checks=[],canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
const eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b)),need=(v,m)=>{if(!v)throw Error("actual3424 native failure review: "+m);checks.push(m);};
const D=p.complete_decoded,R=p.complete_decode_review,C=JSON.parse(p.complete_native_contract),P=JSON.parse(p.complete_source_plan),SC=JSON.parse(p.complete_source_config);
const json=name=>{need(typeof D[name]==="string","entire received member "+name);return JSON.parse(D[name]);};
need(eq(identity(p.complete_native_contract),{bytes:45396,sha256:"752c4575c867bb2d9d0896ce10bd67170380f5a0ef908aade618fbbac7b9fa7d"}),"fixed complete native contract");
need(eq(identity(p.complete_source_plan),{bytes:1834719,sha256:"b03ac58aba055852b19513dc82f974d891e48793f206ea6d00d4cf111efdcdb3"}),"fixed complete original3424 plan");
need(eq(identity(p.complete_source_config),{bytes:19719,sha256:"eae866382eb267604883cd655e1f2d43f5f696adde6fee23e8fb51cc01686da4"}),"fixed complete source configuration");
need(R.status==="PASS_ALL49_COMPLETE_ORIGINAL_NATIVE_FAILURE_PROOFS_DECODED"&&R.chunks===124&&R.all_complete_decoded_bytes===3575791,"complete decoded population");
need(eq(R.official_job_log,{bytes:2108479,sha256:"8ddb6ed3f1b54860fc712c98bf1d9bf2fc3d2bd58bd35cbb4409352a41faf6e2"}),"fixed official final job log");
need(Object.keys(D).length===49&&R.complete_original_members.length===49&&new Set(R.complete_original_members.map(x=>x.path)).size===49,"no extra or missing complete members");
for(const row of R.complete_original_members)need(eq(identity(D[row.path]),row.identity)&&row.complete_zlib_EOF_verified&&row.complete_byte_identity_verified,"whole decoded member "+row.path);
const O=p.official_run,J=p.official_jobs.jobs,A=p.official_artifacts.artifacts;
need(O.id===50300365984&&O.run_attempt===1&&O.head_sha==="79689895411099c88947593dcdcaf8679e159d17"&&O.status==="completed"&&O.conclusion==="failure","official original failed run");
const job=J.find(x=>x.id===155152606402);
need(J.length===1&&job&&job.status==="completed"&&job.conclusion==="failure"&&job.steps.length===18,"official complete original job");
need(job.steps.every(x=>x.status==="completed")&&job.steps.filter(x=>x.conclusion==="failure").length===1&&job.steps.find(x=>x.conclusion==="failure").name==="Compile and link all62 units twice with every original native predicate","exact failed workflow step");
need(A.length===1&&A[0].id===17235748115&&A[0].size_in_bytes===80119685&&A[0].digest==="sha256:412872ea9c920f72e7c6c15eeef8f47c060393713c2cc661f648b1ed7d4bcb8f"&&A[0].workflow_run.id===O.id&&A[0].workflow_run.head_sha===O.head_sha,"official archive metadata");
const run=json("run.json"),source=json("admission/result.json"),cold=json("cold/result.json"),custody=json("custody/result.json"),build=json("cold/a/native/build.json");
need(run.status==="INCOMPLETE_OR_FAILED"&&eq(run.failed_phases,["cold"])&&run.context.GITHUB_RUN_ID===String(O.id)&&run.context.GITHUB_SHA===O.head_sha,"original failure conclusion and context");
need(eq(run.source,C.candidate)&&eq(run.source,P.source)&&eq(run.source,SC.candidate),"all exact original fe13 source identities");
const phases=["source","toolchain","linker32","linker16","cold","custody"],reports=["admission/result.json","toolchain/build.json","linker32/build.json","linker16/build.json","cold/result.json","custody/result.json"],outer=[];
need(eq(run.phases.map(x=>x.phase),phases),"exact ordered six outer phases");
for(let i=0;i<phases.length;i++){
 const name=phases[i],row=run.phases[i],pr=json("processes/"+name+"/runner.json"),report=json(reports[i]);
 need(eq(row.process_receipt,pr)&&eq(row.argv,pr.argv)&&row.timeout_seconds===1800&&pr.timeout_seconds===1800,"whole outer receipt and budget "+name);
 need(pr.started===true&&pr.stdout_EOF===true&&pr.stderr_EOF===true&&pr.forced_cleanup===false&&pr.running_descendants_after_cleanup.length===0&&pr.cleanup_errors.length===0,"whole outer EOF and clean tree "+name);
 for(const stream of ["stdout","stderr"])need(eq(identity(D["processes/"+name+"/runner."+stream]),{bytes:pr[stream+"_bytes"],sha256:pr[stream+"_sha256"]}),"complete outer "+stream+" "+name);
 need(pr.exit_code===(name==="cold"?1:0)&&row.status===(name==="cold"?"FAIL":"PASS"),"actual outer exit "+name);
 if(name!=="cold")need(eq(row.complete_producer_report,identity(D[reports[i]]))&&row.producer_status===report.status&&row.all_fixed_inputs_unchanged===true,"entire producer report "+name);
 outer.push({phase:name,status:row.status,exit_code:pr.exit_code,complete_process:identity(D["processes/"+name+"/runner.json"]),complete_stdout:identity(D["processes/"+name+"/runner.stdout"]),complete_stderr:identity(D["processes/"+name+"/runner.stderr"])});
}
need(source.status==="PASS_CURRENT3424_SOURCE_ADMISSION_ONLY"&&source.functions===3424&&source.units===62&&source.original_Python_executed===true,"actual source admission");
const sr=json("admission/complete-source/result.json");
need(eq(source.complete_source_binding.source_result,identity(D["admission/complete-source/result.json"]))&&eq(sr.source,C.candidate)&&sr.status==="PASS_ACTUAL_PYTHON3424_COMPOSITION_AND62_UNIT_SOURCE_PARTITION","entire nested source result");
need(sr.complete_fixed_inputs===21&&sr.source_functions===3424&&sr.total_native_defined_functions===3452&&sr.global_exports===3435&&sr.all3424_original_block_SSA_and_call_gates_executed===true&&sr.all_complete_inputs_unchanged===true,"complete source census and original gates");
const compose=json("admission/complete-source/literal-composition.json"),gates=json("admission/complete-source/original-source-gates.json");
need(eq(compose,sr.complete_actual_composition)&&eq(gates,sr.complete_original_source_gates),"entire composition and source-gate objects");
need(compose.functions===3424&&compose.original_functions===3394&&compose.unchanged_original_functions===3389&&compose.complete_unchanged_original_function_roster.length===3389&&compose.all_original_function_ABIs_preserved===true&&compose.all_original_function_order_preserved===true&&compose.whole_global_and_coordinate_inverses===true,"original3394 complete body ABI order and inverses");
need(eq(gates.strict_affected,SC.strict_affected)&&eq(gates.complete_protected_functions,SC.protected_functions)&&eq(gates.exact_whole_body_transactions,SC.expected_whole_body_transactions),"all35 typed records13 protected bodies6 source transactions");
const sourceInputs=json("admission/complete-source/complete-input-identities.json"),wantInputs=[...SC.parent_parts,...SC.candidate_parts,...SC.new_component_files,...SC.existing_inputs];
need(Object.keys(sourceInputs).length===21&&wantInputs.length===21,"all source input records");
for(const r of wantInputs){const m=Object.entries(sourceInputs).filter(([k])=>k===r.path||k.endsWith("/"+r.path));need(m.length===1&&eq(m[0][1].identity,{bytes:r.bytes,sha256:r.sha256}),"complete source input "+r.path);}
for(const name of ["compose","original65","packed62","independent-source-check"]){
 const stem="admission/complete-source/process-"+name+"/",pr=json(stem+"process.json");
 need(pr.exit_code===(name==="original65"?1:0)&&pr.timed_out===false&&pr.timeout_seconds===600&&pr.started===true&&pr.stdout_EOF===true&&pr.stderr_EOF===true,"source child exit and600 budget "+name);
 for(const stream of ["stdout","stderr"])need(eq(identity(D[stem+stream+".bin"]),pr["complete_"+stream]),"entire source child "+stream+" "+name);
}
const packed=json("admission/complete-source/packed62/partition.json"),independent=json("admission/complete-source/independent-source-check/build.json"),coldPartition=json("cold/a/source/partition.json");
need(eq(packed,sr.actual62_partition.complete_original_report)&&eq(independent,sr.independent_source_check.complete_original_report)&&eq(coldPartition,packed),"complete source partition reports");
need(eq(json("admission/complete-source/packed62/manifest.json"),P.manifest)&&eq(identity(D["admission/complete-source/packed62/manifest.json"]),P.manifest_identity),"entire original62 manifest");
need(json("admission/complete-source/original65/manifest.json").units.length===65&&sr.original65_refusal.complete_emitted_units.length===65&&sr.original_object_limit===64,"original65 negative count");
need(sr.actual62_partition.complete_units.length===62&&P.unit_roster.length===62,"entire62 source receipts");
for(let i=0;i<62;i++){const a=sr.actual62_partition.complete_units[i],b=P.unit_roster[i];need(a.name===b.name&&eq(a.source,b.source)&&a.functions===b.functions&&a.signatures===b.signatures,"complete source unit "+b.name);}
const tc=json("toolchain/build.json"),l32=json("linker32/build.json"),l16=json("linker16/build.json");
need(tc.status==="PASS_NATIVE_TOOLCHAIN_BUILD_ONLY"&&tc.all_inputs_unchanged===true&&eq({bytes:tc.tools.compiler.bytes,sha256:tc.tools.compiler.sha256},C.compiler),"actual fixed compiler build");
need(l32.status==="PASS_NATIVE_INPUT32_LINKER_BUILD_ONLY"&&l16.status==="PASS_NATIVE_IMAGE16_LINKER_BUILD_ONLY"&&l16.all_inputs_unchanged===true&&eq({bytes:l16.native_bytes,sha256:l16.native_sha256},C.linker),"actual linker builds and exact image16");
need(l16.input_bytes===C.limits.link_bytes&&l16.application_image_limit===C.limits.image_bytes&&l16.stack_bytes===C.limits.stack_bytes,"fixed linker capacities");
need(build.status==="FAIL"&&build.error_type==="ValueError"&&build.error==="native tool refused: f32dag_3424_v1_43"&&build.source_sha256===C.candidate.sha256&&build.compiler_sha256===C.compiler.sha256&&build.linker_sha256===C.linker.sha256&&eq(build.limits,C.limits),"original actual native failure and unchanged budgets");
need(build.functions===3424&&build.complete_core_bodies_matched===3424&&build.units_planned===62&&build.global_exports===3435&&build.blocks===P.manifest.runtime.blocks&&build.instructions===P.manifest.runtime.instructions,"whole-source native build census");
need(build.processes.length===45&&build.units.length===44&&build.objects_reused===false,"44 recorded objects and45 compiler processes");
const successful=[];
for(let i=0;i<45;i++){
 const pr=build.processes[i],u=P.unit_roster[i];
 need(pr.name===u.name&&eq({bytes:pr.input_bytes,sha256:pr.input_sha256},u.source),"whole compiler stdin "+i);
 need(eq(pr.tool_identity,C.compiler)&&eq(pr.environment,{PATH:""})&&pr.timeout_seconds===120&&pr.started===true&&pr.stdout_EOF===true&&pr.stderr_EOF===true&&pr.elapsed_seconds>=0&&pr.elapsed_seconds<120,"actual compiler and supervision "+i);
 need(pr.argv.length===1&&pr.argv[0]===pr.cwd+"/toolchain/stack-module-compiler","exact compiler executable "+i);
 need(pr.stderr_bytes===0&&pr.stderr_sha256===identity("").sha256,"empty compiler stderr "+i);
 if(i<44){const ob=build.units[i];
  need(pr.exit_code===0&&ob.compiler_exit===0&&ob.compiler_stderr_bytes===0&&ob.name===u.name&&ob.source_sha256===u.source.sha256&&ob.functions===u.functions&&ob.blocks===u.blocks&&ob.instructions===u.instructions,"successful complete compiler record "+i);
  need(ob.object_bytes===pr.stdout_bytes&&ob.object_sha256===pr.stdout_sha256&&ob.object_bytes>0&&ob.object_bytes<=C.limits.object_bytes,"recorded object identity "+i);
  successful.push({name:u.name,source:u.source,object:{bytes:ob.object_bytes,sha256:ob.object_sha256},actual_process_exit:0,whole_object_bytes_independently_received:false});
 }else need(pr.name==="f32dag_3424_v1_43"&&pr.exit_code===2&&pr.stdout_bytes===0&&pr.stdout_sha256===identity("").sha256&&eq(identity(p.complete_failed_unit),u.source),"exact unit43 refusal complete stdin and no output");
}
need(eq(json("cold/a/native/complete-native-argument-derivation.json"),build.actual_process_recording_derivation)&&build.actual_process_recording_derivation.child_timeout_seconds===120&&eq(build.actual_process_recording_derivation.child_environment,{PATH:""})&&build.actual_process_recording_derivation.all_original_native_acceptance_predicates_preserved===true,"whole argument-recording and original native gates");
need(cold.status==="FAIL_CURRENT3424_COLD_STAGE"&&cold.supervised_processes.length===2&&cold.supervised_processes[0].phase==="partition"&&cold.supervised_processes[0].side==="a"&&cold.supervised_processes[0].receipt.exit_code===0&&cold.supervised_processes[1].phase==="native"&&cold.supervised_processes[1].side==="a"&&cold.supervised_processes[1].receipt.exit_code===1,"cold a source success and native refusal before b");
need(custody.status==="PASS_ATTEMPTED_TOOLCHAIN_INPUT_CUSTODY"&&custody.all_fixed_inputs_unchanged===true&&custody.missing_original_reports.length===0,"complete attempted toolchain custody");
for(const report of [run,source,cold,custody])for(const key of ["Torch_executed","application_executed","runtime_qualified","full_pytorch_rewrite_complete"])need(report[key]===false,"original no-application boundary "+report.schema+"/"+key);
for(const key of ["runtime_qualified","result_executable_executed","torch_executed","full_pytorch_rewrite_complete"])need(build[key]===false,"failed native boundary "+key);
return {schema:"heptatorch.current3424.actual-native-failure-root-semantic-review.v1",status:"PASS_COMPLETE_EVIDENCE_REVIEW_OF_ACTUAL_NATIVE_FAILURE",actual_native_outcome:"FAIL_PRESERVED",run_id:O.id,job_id:job.id,source:C.candidate,complete_decoded_members:R.complete_original_members.map(x=>({path:x.path,identity:x.identity})),complete_outer_phases:outer,actual_source_status:sr.status,actual_compiler_identity:C.compiler,actual_linker_identity:C.linker,complete_original_native_limits:C.limits,actual_compiler_processes:45,recorded_successful_objects:successful,complete_failed_compiler_process:build.processes[44],complete_failed_unit:identity(p.complete_failed_unit),compiler_internal_error_code_observed:false,application_linker_invoked:false,second_cold_side_reached:false,application_executed:false,Torch_executed:false,complete_archive_metadata:{id:A[0].id,bytes:A[0].size_in_bytes,digest:A[0].digest},whole_archive_received:false,whole_object_bytes_independently_received:false,complete_checks:checks,checks:checks.length,full_pytorch_rewrite_complete:false,qualification:"HOLD"};
}