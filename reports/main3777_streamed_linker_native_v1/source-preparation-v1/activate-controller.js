function activateMain3777StreamedController(preparation,actual,recovery,identity,editWhole,deriveBuilder,makeWorkflow) {
"use strict";
const need=(ok,why)=>{if(!ok)throw Error(why);};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const original=new Map();
for(const row of preparation.complete_files){
 need(typeof row.path==="string"&&typeof row.content==="string"&&!original.has(row.path),"unique whole prepared file");
 need(same(identity(row.content),{bytes:row.bytes,sha256:row.sha256}),"complete prepared source identity");
 original.set(row.path,row);
}
const ns="tools/current_runtime/main3777_streamed_linker_native_v1";
need(original.has(ns+"/contract.json"),"whole prepared contract");
const initial=JSON.parse(original.get(ns+"/contract.json").content);
need(initial.native_execution_enabled===false&&initial.linker===null&&initial.qualified_streamed_linker===null&&initial.recorded_builder===null,
 "only an explicitly unactivated source preparation may be activated");
need(initial.functions===3777&&initial.units===63&&initial.expected_application_compiler_linker_children===128
 &&initial.current_fresh_linker_native_children===8
 &&initial.source_preparation_publication_commit==="f90bdb36d3288d4f289f7f92488443c49e04c5ff",
 "one fixed source and complete actual source-emission publication");
const keys=["run","jobs","artifacts","source","comparison","behavior","whole_log","complete_transport_receipt"];
need(same(Object.keys(actual.evidence).sort(),[...keys].sort()),"all complete historical official/process/transport raw inputs");
const evidence={},parsed={},outputs=[];
function actualFile(item,path,label) {
 need(item&&typeof item.raw==="string"&&item.origin&&/^[0-9a-f]{40}$/.test(item.origin.blob_sha),"complete immutable original bytes and locator: "+label);
 const pin=identity(item.raw);
 need(same(pin,{bytes:item.origin.bytes,sha256:item.origin.sha256}),"full received original hash: "+label);
 const row={path,content:item.raw,...pin,original_blob_sha:item.origin.blob_sha,original_bytes_preserved:true};
 outputs.push(row);return{path,...pin};
}
for(const name of keys){
 const suffix=name==="whole_log"?".log":".json";
 evidence[name]=actualFile(actual.evidence[name],ns+"/historical-qualification/"+name+suffix,name);
 if(name!=="whole_log"&&name!=="complete_transport_receipt")parsed[name]=JSON.parse(actual.evidence[name].raw);
}
const run=parsed.run,jobs=parsed.jobs,source=parsed.source,comparison=parsed.comparison,behavior=parsed.behavior;
need(run.id===50455917374&&run.workflow_id===460078825&&run.head_sha==="6fe9c58becbc23c47ffcf5c085bc89b1b7512f70"
 &&run.run_attempt===1&&run.status==="completed"&&run.conclusion==="success"
 &&run.repository.full_name==="TrillionniumFoundation/HeptaTorch",
 "exact actually completed official finite streamed-linker run");
need(jobs.total_count===1&&jobs.jobs.length===1,"complete one-job metadata");
const job=jobs.jobs[0];
need(Number.isSafeInteger(job.id)&&job.id>0&&job.run_id===run.id&&job.head_sha===run.head_sha
 &&job.status==="completed"&&job.conclusion==="success","exact actual producer job");
const u="Upload complete streamed-linker native evidence",r="Retry only this failed evidence upload once";
const upload=job.steps.filter(x=>x.name===u),retry=job.steps.filter(x=>x.name===r);
need(upload.length===1&&retry.length===1
 &&((upload[0].conclusion==="success"&&retry[0].conclusion==="skipped")||(upload[0].conclusion==="failure"&&retry[0].conclusion==="success")),
 "exact original optional upload retry outcomes");
need(job.steps.every(x=>x.status==="completed"&&([u,r].includes(x.name)||x.conclusion==="success")),
 "every required actual source, build, behavior, archive and finalization step succeeded");
const env=source.producer_environment;
need(source.status==="PASS_COMPLETE_FIXED_SOURCE_ADMISSION"
 &&same(source.whole_candidate,initial.streamed_linker_source)
 &&env.GITHUB_REPOSITORY==="TrillionniumFoundation/HeptaTorch"&&env.GITHUB_SHA===run.head_sha
 &&String(env.GITHUB_RUN_ID)===String(run.id)&&String(env.GITHUB_RUN_ATTEMPT)==="1"
 &&typeof env.GITHUB_JOB==="string"&&env.GITHUB_JOB.length>0,
 "complete actual compiled source binds the same official run");
need(comparison.status==="PASS_EXACT_INDEPENDENT_STREAMED_LINKER_COLD_BUILDS"
 &&comparison.candidate_native_children===8&&comparison.original_control_native_children===4
 &&comparison.independently_cold_compiled_candidate_builds===2
 &&comparison.original_source_and_native_budgets_unchanged===true
 &&same(Object.keys(comparison.complete_builds).sort(),["cold-a","cold-b","old"]),
 "both actual new cold tools and original historical control");
const native=comparison.candidate_native;
need(native&&Number.isSafeInteger(native.bytes)&&native.bytes>0&&native.bytes<=16777216
 &&/^[0-9a-f]{64}$/.test(native.sha256)
 &&native.sha256!=="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
 &&same(comparison.complete_builds["cold-a"].native,native)
 &&same(comparison.complete_builds["cold-b"].native,native),
 "real independently built candidate identity, not an anticipated pin");
need(behavior.status==="PASS_FINITE_COMPILER_AUTHORED_OBJECT_STREAMED_NATIVE_GATE"
 &&behavior.native_executed===true&&behavior.Torch_executed===false
 &&behavior.old_inclusive_global32768_observed===true&&behavior.new_cross_object32769_observed===true
 &&behavior.actual_compiler_children===18&&behavior.actual_linker_children===24
 &&behavior.actual_generated_application_children===11&&behavior.actual_response_frames===22
 &&behavior.actual_recorded_child_processes===53&&behavior.processes.length===53&&behavior.cases.length===8
 &&behavior.per_object32768_native_extreme_executed===false&&behavior.hand_authored_ELF_objects===false,
 "actual entire finite native gate completed within its exact scope");
need(Object.keys(behavior.objects).length===18
 &&same(Object.keys(actual.object_reports).sort(),Object.keys(behavior.objects).sort()),
 "all eighteen original object proofs");
const objects={};
for(const name of Object.keys(behavior.objects).sort()){
 need(/^[A-Za-z0-9_.-]+$/.test(name)&&name!=="."&&name!=="..","canonical original object name");
 objects[name]=actualFile(actual.object_reports[name],ns+"/historical-qualification/objects/"+name+".json",name);
 need(same({bytes:objects[name].bytes,sha256:objects[name].sha256},behavior.objects[name].complete_report),
 "actual complete object proof identity from the unchanged behavior report");
 const object=JSON.parse(actual.object_reports[name].raw);
 need(same(object.object,behavior.objects[name].object)&&same(object.source,behavior.objects[name].source)
 &&object.relocation_count===behavior.objects[name].relocation_count
 &&object.complete_external_relocations.length===object.relocation_count
 &&object.object_bytes_authored_or_modified_by_host===false,
 "entire original actual object source/relocation evidence");
}
const q={schema:"heptatorch.main3777.fixed-actual-streamed-linker-qualification.v1",
 run_id:run.id,workflow_id:run.workflow_id,job_id:job.id,job_key:env.GITHUB_JOB,attempt:run.run_attempt,
 head_sha:run.head_sha,native,evidence,object_reports:objects,
 original_qualification_profile:"Finite fixed-compiler linker capacity and whole-ELF equivalence",
 original_main3777_application_executed:false,
 original_artifact_payload_downloaded_by_activation:false,
 original_report_bytes_preserved:true,
 original_physical_records_rewritten:false};
const derived=deriveBuilder(recovery,q,identity,editWhole);
need(derived.recorded_builder&&derived.complete_derivation.edits.length===8
 &&derived.ledger.Owner_support_unchanged===false
 &&same(derived.ledger.original_Owner_source,initial.original_Owner_source)
 &&same(derived.ledger.candidate_Owner_source,initial.Owner_source)
 &&derived.ledger.exact_Owner_support_identity_rebound===true,"exact qualified native, original recording/evidence additions and one controlled Owner identity");
const qualifiedRaw=JSON.stringify(q,null,2)+"\n",ledgerRaw=JSON.stringify(derived.ledger,null,2)+"\n";
outputs.push({path:ns+"/qualified-linker.json",content:qualifiedRaw,...identity(qualifiedRaw)});
outputs.push({path:ns+"/native-build-edits.json",content:ledgerRaw,...identity(ledgerRaw)});
const contract=JSON.parse(JSON.stringify(initial));
contract.native_execution_enabled=true;contract.linker=native;contract.actual_native_identity=native;
contract.qualified_streamed_linker=q;contract.recorded_builder=derived.recorded_builder;
contract.qualification="ORIGINAL_STREAMED_LINKER_FINITE_NATIVE_QUALIFIED_CURRENT_MAIN3777_BUILD_PENDING";
contract.local_inputs["qualified-linker.json"]=identity(qualifiedRaw);
contract.local_inputs["native-build-edits.json"]=identity(ledgerRaw);
for(const file of outputs.filter(x=>x.original_bytes_preserved)){
 need(!contract.repository_inputs[file.path],"new exact historical evidence namespace");
 contract.repository_inputs[file.path]={bytes:file.bytes,sha256:file.sha256};
}
const contractRaw=JSON.stringify(contract,null,2)+"\n";
for(const [path,row]of original){
 if(path===ns+"/contract.json")continue;
 need(same(contract.local_inputs[path.slice(ns.length+1)],{bytes:row.bytes,sha256:row.sha256}),"all original prepared controller files remain exact");
 outputs.push({path,content:row.content,bytes:row.bytes,sha256:row.sha256});
}
outputs.push({path:ns+"/contract.json",content:contractRaw,...identity(contractRaw)});
const workflow=makeWorkflow(preparation.complete_original_gate_workflow,contract,contractRaw,identity,editWhole);
outputs.push({path:workflow.workflow_path,content:workflow.workflow,...workflow.identity});
need(new Set(outputs.map(x=>x.path)).size===outputs.length,"complete unique activated publication roster");
const productionChanges=[{path:ns+"/contract.json",original:{bytes:original.get(ns+"/contract.json").bytes,sha256:original.get(ns+"/contract.json").sha256},current:identity(contractRaw)}];
return{schema:"heptatorch.main3777.actual-qualified-streamed-controller-activation.v1",
 status:"READY_FOR_CURRENT_NATIVE_BUILD_AFTER_EXACT_HISTORICAL_QUALIFICATION",
 complete_files:outputs,complete_qualified_linker:q,complete_contract:contract,
 complete_actual_builder_derivation:derived,complete_workflow_derivation:workflow,
 complete_original_contract:original.get(ns+"/contract.json").content,
 complete_current_contract:contractRaw,complete_existing_file_changes:productionChanges,
 all_prepared_Python_and_README_bytes_unchanged:true,
 fixed_main3777_source_unchanged:true,
 actual_linker_identity_received:native,
 actual_current_native_build_executed:false,actual_current_application_executed:false,Torch_executed:false,
 no_workflow_dispatched:true,qualification:"CURRENT_RUNTIME_NATIVE_BUILD_PENDING"};
}