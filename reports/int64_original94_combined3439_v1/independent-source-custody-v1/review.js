function reviewOriginal94CustodyAndOriginalQualification(input, identity, parseLossless) {
"use strict";
let checks=0;
const sections=[], parse_stats=[], received=[], source_proofs=[], process_rows=[], qualifier_fields=[], source_rows=[];
function need(ok,label,detail){checks++;if(!ok)throw Error(label+(detail===undefined?"":" "+JSON.stringify(detail)));}
function sorted(v){if(!v||typeof v!=="object")return v;if(Array.isArray(v))return v.map(sorted);return Object.fromEntries(Object.keys(v).sort().map(k=>[k,sorted(v[k])]));}
function equal(a,b){return JSON.stringify(sorted(a))===JSON.stringify(sorted(b));}
function eq(a,b,label){need(equal(a,b),label,{actual:a,expected:b});}
function pin(v){return {bytes:v.bytes,sha256:v.sha256};}
function physicalText(v){return Object.fromEntries(Object.keys(v).sort().map(k=>[k,typeof v[k]==="object"&&v[k]!==null&&"exact_integer" in v[k]?v[k].exact_integer:String(v[k])]));}
function canonical(path){return typeof path==="string"&&path.length>0&&!path.includes("\\")&&!path.includes("\0")&&!path.startsWith("/")&&!path.split("/").some(x=>x===""||x==="."||x==="..");}
function parse(raw,label){need(typeof raw==="string","whole original UTF8 raw "+label);const r=parseLossless(raw);need(r.stats.complete_parse&&r.stats.duplicate_keys_rejected&&r.stats.all_unsafe_numeric_lexemes_preserved,"strict complete lossless JSON "+label);parse_stats.push({path:label,...r.stats});return r.value;}
const receipt=parse(input.receipt,"immutable whole117 receipt");
eq(identity(input.receipt),{bytes:446195,sha256:"a3a450e239a0df81a1dd6e6eff72fd8aee6cbaf66cebeec92c000a9e5d181a6d"},"fixed previously accepted complete receipt");
need(receipt.received_files===117&&receipt.complete_original_bytes===85106343&&receipt.complete_original_parts===205&&receipt.files.length===117,"full117 receipt population");
const fileMap=new Map(receipt.files.map(r=>[r.original_path,r]));need(fileMap.size===117,"unique original receipt paths");
const cache=new Map();
function raw(path){need(fileMap.has(path),"original complete receipt member "+path);const value=input.files[path];need(typeof value==="string","entire selected original file received "+path);eq(identity(value),fileMap.get(path).complete_original_identity,"whole original identity "+path);return value;}
function json(path){if(!cache.has(path)){const r=raw(path);cache.set(path,parse(r,path));received.push({path,identity:identity(r)});}return cache.get(path);}
function source(name,wanted){const r=input.sources[name];need(typeof r==="string","complete original source "+name);if(wanted)eq(identity(r),wanted,"whole fixed source "+name);source_proofs.push({path:name,identity:identity(r)});return r;}
const NS="tests/int64_original94_combined3439_v1", REPO="/home/runner/work/HeptaTorch/HeptaTorch/", BASE="/home/runner/work/_temp/hia-retained-int643439-affinity-native/";
const appRaw=source(NS+"/contract.json",{bytes:17467,sha256:"e579ec4d19963b633cd52364c2cf4f955bd377cd9ff5d6afc1d5c25ee55be24a"});
const C=parse(appRaw,"original application contract");
eq(C.source,{bytes:11299969,sha256:"9e6dc820385807e5a357a23bd912653a3a339d33c03f1c5529ae83beb2d3cf51"},"exact3439 integrated source, not3777");
need(C.namespace===NS&&C.baseline_commit==="34da88afacfc5680dc3274f8082edca87be4206a"&&C.candidate_native===null&&C.qualification==="HOLD"&&C.execution_location==="same-producer-workspace-only"&&C.copied_artifact_physical_records_accepted===false,"unchanged original application contract and finite scope");
const qualifier=source(NS+"/qualify.py",C.local_inputs["qualify.py"]);
const common=source(NS+"/common.py",C.local_inputs["common.py"]);
const appRunner=source(NS+"/run.py",C.local_inputs["run.py"]);
const stageSource=source(NS+"/stage.py",C.local_inputs["stage.py"]);
const referenceSource=source(NS+"/reference.py",C.local_inputs["reference.py"]);
const block=source(NS+"/historical-reference-block.py",C.local_inputs["historical-reference-block.py"]);
const configRaw=source(NS+"/reference-inputs.json",C.local_inputs["reference-inputs.json"]);
const RC=parse(configRaw,"fixed reference recovery config");
const PHASES=["prepare-source","observer-source","UInt64-factory-control","native94","pure94","strict-source","strict92"];
const BUDGETS=[600,600,600,5400,10800,1800,5400];
eq(C.budgets.original_side_phases,BUDGETS,"all original phase budgets unchanged");
need(qualifier.includes('BUDGETS=(600,600,600,5400,10800,1800,5400)')&&qualifier.includes('PHASES=("prepare-source","observer-source","UInt64-factory-control","native94","pure94","strict-source","strict92")'),"exact original qualifier phase sequence");
need(common.includes('COMMON_IDENTITY = dict(bytes=9237, sha256="ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188")')&&qualifier.includes('COMMON_SHA="'+C.local_inputs["common.py"].sha256+'"'),"actual application common, not unrelated6182 native common");
const boundary={new_Python_executed:false,new_native_executed:false,new_Torch_executed:false,raw_ELF_received_here:false,raw_ZIP_gzip_TAR_received_here:false,raw_Owner_files_replayed_here:false,native_case_numeric_values_recomputed_here:false,whole_native_JSON_rows_parsed_here:false,original_same_workspace_physicals_preserved:true,new_host_physicals_not_substituted:true,historical_Torch_reference_is_recorded_original_execution:true,Torch_executed_this_run:false,current3777_qualification_transferred:false,global_qualification:"HOLD"};


const officialRun=json("official/before/run.json"),officialJobs=json("official/before/jobs.json"),officialArtifacts=json("official/before/artifacts.json"),officialArtifact=json("official/before/artifact.json");
for(const name of ["run","jobs","artifacts","artifact"]){eq(raw("official/before/"+name+".json"),raw("official/after/"+name+".json"),"entire official before/after raw equal "+name);}
need(officialRun.id===50443760887&&officialRun.run_attempt===1&&officialRun.head_sha==="c9eec592419bc9cce4ac41c91e16c5513159de6f"&&officialRun.workflow_id===459984976&&officialRun.status==="completed"&&officialRun.conclusion==="success"&&officialRun.path===C.workflow_path,"exact terminal original94 official run");
need(officialJobs.total_count===1&&officialJobs.jobs.length===1,"one exact official application job");
const job=officialJobs.jobs[0];need(job.id===155645922011&&job.run_id===officialRun.id&&job.head_sha===officialRun.head_sha&&job.status==="completed"&&job.conclusion==="success","terminal exact application job");
const wf=source(C.workflow_path,{bytes:72870,sha256:"20efaaa3a9faadd7bac653de1b681ee97db95084c1d026d124f03041e46f7f6d"});
const workflowDocument=parse(wf,"whole original workflow JSON-YAML");const workflowSteps=workflowDocument.jobs.native.steps.map(s=>s.name);
need(workflowSteps.length===24,"complete original24 workflow steps");
eq(job.steps.filter(x=>x.number>=2&&x.number<=25).map(x=>x.name),workflowSteps,"all24 exact actual workflow step names and order");
need(job.steps.length===31&&new Set(job.steps.map(s=>s.number)).size===31,"actual job includes setup and retained poststeps");
for(const st of job.steps)need(st.status==="completed"&&st.conclusion==="success"&&typeof st.started_at==="string"&&typeof st.completed_at==="string"&&st.started_at<=st.completed_at,"completed original step "+st.number);
need(officialArtifact.id===17294009674&&officialArtifact.expired===false&&officialArtifact.size_in_bytes===177627655&&officialArtifact.digest==="sha256:82e856f4d0359d169b1280676e84667f6fcf32698bc33caa11afb93c187c326b"&&officialArtifact.workflow_run.id===officialRun.id&&officialArtifact.workflow_run.head_sha===officialRun.head_sha,"whole fixed original application artifact metadata");
need(officialArtifacts.total_count===2&&officialArtifacts.artifacts.length===2,"both archived build/application products recorded");
eq(officialArtifacts.artifacts.find(a=>a.id===officialArtifact.id),officialArtifact,"official artifact present exactly once in run inventory");
const officialCustody=json("complete-official-custody.json");
eq(officialCustody.before,officialCustody.after,"complete original metadata stable over read-only receive");
eq(officialCustody.before.complete_original_artifact,officialArtifact,"same complete original artifact in custody");
eq(officialCustody.before.complete_original_artifacts,officialArtifacts,"same complete original artifact inventory in custody");
eq(officialCustody.before.complete_original_steps,job.steps,"all original step records in custody");
need(officialCustody.complete_original_metadata_equal===true&&officialCustody.before.original_run===officialRun.id&&officialCustody.before.original_job===job.id&&officialCustody.before.original_attempt===1&&officialCustody.before.original_head===officialRun.head_sha,"immutable official custody tuple");
sections.push({name:"official",run:officialRun.id,job:job.id,head:officialRun.head_sha,attempt:1,steps:job.steps.map(x=>({number:x.number,name:x.name,conclusion:x.conclusion})),artifact:officialArtifact,official_success_is_not_used_as_numerical_proof:true});
const manifest=json("complete-original-archive.json"),bindings=json("complete-original-source-bindings.json");
need(manifest.status==="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"&&manifest.complete_files.length===7817&&manifest.all_original_payloads_unchanged===true&&manifest.independent_every_payload_readback===true&&manifest.application_executed_by_archiver===false&&manifest.Torch_executed_by_archiver===false&&manifest.runtime_qualified_by_archiver===false&&manifest.earlier_failure_conclusions_changed===false&&manifest.qualification==="HOLD","original manifest complete7817 finite archive-only scope");
eq(manifest.complete_application_contract,identity(appRaw),"archive exact application contract");
eq(manifest.complete_workflow,identity(wf),"archive exact workflow");
eq(manifest.archive,bindings.original_gzip,"whole gzip identity crossbinding");
eq(identity(raw("complete-original-archive.json")),bindings.complete_original_inventory_identity,"complete7817 manifest SHA bound");
eq(manifest.complete_fixed_inputs,bindings.complete_original_native_inputs,"all327 full original fixed-input records equal");
eq(bindings.complete_original_application_contract,identity(appRaw),"source binding application contract");
eq(bindings.complete_original_workflow,identity(wf),"source binding complete workflow");
need(bindings.status==="PASS_FIXED_ZIP_GZIP_ALL7817_MEMBERS_AND327_SOURCE_PINS_ONLY"&&bindings.native_executed===false&&bindings.Torch_executed===false&&bindings.archived_code_executed===false&&bindings.qualification==="HOLD","source-binding-only outcome retained");
const memberMap=new Map();let manifestBytes=0;
for(const row of manifest.complete_files){
 need(canonical(row.path)&&!memberMap.has(row.path),"canonical unique manifest member "+row.path);
 need(Number.isSafeInteger(row.identity.bytes)&&row.identity.bytes>=0&&/^[a-f0-9]{64}$/.test(row.identity.sha256),"complete member identity "+row.path);
 need(Number.isSafeInteger(row.mode)&&row.mode>=0&&row.mode<=511&&row.physical.st_size===row.identity.bytes&&(row.physical.st_mode&61440)===32768&&(row.physical.st_mode&511)===row.mode&&row.physical.st_nlink===1,"exact regular original mode/physical size "+row.path);
 need(Object.keys(row.physical).sort().join(",")==="st_ctime_ns,st_dev,st_ino,st_mode,st_mtime_ns,st_nlink,st_size","all seven original physical fields "+row.path);
 memberMap.set(row.path,row);manifestBytes+=row.identity.bytes;
}
const fixed=manifest.complete_fixed_inputs;need(Object.keys(fixed).length===327,"327 original source inputs");
for(const [path,row]of Object.entries(fixed)){
 need(path.startsWith(REPO)&&row.bytes===row.stat.st_size&&(row.stat.st_mode&61440)===32768&&(row.stat.st_mode&511)===row.mode&&row.stat.st_nlink===1,"regular exact original fixed-source physical "+path);
 source_rows.push({path,identity:pin(row),mode:row.mode,physical:row.stat});
}
const readback=json("complete-selected-file-readback.json");need(Object.keys(readback).length===100,"all100 selected original path records, not a scalar count");
for(const [path,row]of Object.entries(readback)){
 need(memberMap.has(path),"every selected path in complete7817 manifest "+path);
 eq(row.identity,memberMap.get(path).identity,"selected whole original member identity "+path);
 need(row.entire_original_TAR_member_bytes_equal===true,"recorded complete TAR payload equality "+path);
 const receivedRow=fileMap.get("selected/"+path);need(!!receivedRow,"selected member fully retained in117 receipt "+path);
 eq(receivedRow.complete_original_identity,row.identity,"selected whole immutable receipt identity "+path);
 eq(receivedRow.producer_original_physical,row.current_transport_physical,"transport physical record remains distinct from original archive physical "+path);
 if(typeof input.files["selected/"+path]==="string")eq(identity(raw("selected/"+path)),row.identity,"whole selected UTF8 actual received "+path);
}
const zip=json("complete-ZIP-readback.json");eq(zip.ZIP,{bytes:officialArtifact.size_in_bytes,sha256:officialArtifact.digest.slice(7)},"official wholeZIP equals recorded complete readback");
need(zip.complete_ZIP_received===true&&zip.all_member_names_modes_offsets_sizes_and_CRC_verified===true&&zip.every_compressed_member_through_deflate_EOF===true&&zip.every_retained_member_rehashed_in_full===true&&zip.member_count===2,"recorded full ZIP readback predicates");
eq(zip.complete_members["complete-archive.json"].identity,identity(raw("complete-original-archive.json")),"manifest exact ZIP member");
eq(zip.complete_members["complete-evidence.tar.gz"].identity,manifest.archive,"gzip exact ZIP member");
need(zip.geometry.all_physical_ZIP_bytes_accounted_for===true&&zip.geometry.bytes===officialArtifact.size_in_bytes&&zip.geometry.entries===2&&zip.geometry.central_end+22+zip.geometry.final_comment_bytes===officialArtifact.size_in_bytes,"recorded ZIP geometry accounted for");
sections.push({name:"manifest_and_source_custody",manifest:identity(raw("complete-original-archive.json")),complete_members:memberMap.size,complete_member_bytes:manifestBytes,complete_fixed_sources:source_rows.length,selected_original_paths:Object.keys(readback),all_complete_manifest_record_fields_checked:true,raw_ZIP_gzip_TAR_downloaded_here:false});


const NCraw=source(C.native_gate.namespace+"/contract.json",C.native_gate.contract),NC=parse(NCraw,"original native contract");
eq(NC.candidate,C.source,"original native source pin");eq(NC.Owner_source,C.native_gate.Owner_source,"original23247 retained Owner pin");
need(NC.functions===3439&&NC.units===62&&NC.cold_builds===2&&NC.expected_application_compiler_linker_children===126,"original62 double-cold contract unchanged");
eq(NC.compiler,C.native_gate.compiler,"original fixed compiler");eq(NC.linker,C.native_gate.linker,"original fixed global linker");eq(NC.limits,C.native_gate.limits,"all native limits unchanged");eq(NC.source_partition_limits,C.native_gate.source_partition_limits,"all original partition limits unchanged");
const expectedFixed={};
function addPin(target,path,expected,label){if(path in target)eq(target[path],pin(expected),"no conflicting exact pin "+label+" "+path);target[path]=pin(expected);}
for(const [p,v]of Object.entries(NC.base_inputs))addPin(expectedFixed,REPO+".toolchain/public32-fixed-base/"+p,v,"base");
for(const [p,v]of Object.entries(NC.local_inputs))addPin(expectedFixed,REPO+C.native_gate.namespace+"/"+p,v,"native local");
for(const [p,v]of Object.entries(NC.repository_inputs))addPin(expectedFixed,REPO+p,v,"repository");
addPin(expectedFixed,REPO+C.native_gate.namespace+"/contract.json",identity(NCraw),"native contract");
eq(Object.keys(expectedFixed).sort(),Object.keys(fixed).sort(),"215+12+99+native contract is exact327 input set");
for(const [p,v]of Object.entries(expectedFixed))eq(v,pin(fixed[p]),"each complete native input matches original contractual source "+p);
const extraPins={};
addPin(extraPins,REPO+C.native_gate.inherited_workflow_path,C.native_gate.inherited_workflow,"original native workflow");
for(const [p,v]of Object.entries(C.original_suite_inputs))addPin(extraPins,REPO+".toolchain/int64-original94-base/"+C.original_suite_root+"/"+p,v,"original94 suite");
for(const [p,v]of Object.entries(C.local_inputs))addPin(extraPins,REPO+NS+"/"+p,v,"application local");
addPin(extraPins,REPO+NS+"/contract.json",identity(appRaw),"application contract");
for(const [p,v]of Object.entries(C.original_stage_inputs))addPin(extraPins,REPO+p,v,"original stage");
const referenceCheckout=REPO+".toolchain/int64-fixed92-reference/";
for(const [p,v]of Object.entries(RC.files))addPin(extraPins,referenceCheckout+RC.input_prefix+"/"+p,v,"original reference file");
for(const row of RC.custody_parts)addPin(extraPins,referenceCheckout+RC.custody_prefix+"/"+row.path,row,"original custody part");
addPin(extraPins,referenceCheckout+RC.custody_manifest.path,RC.custody_manifest,"original custody manifest");
addPin(extraPins,referenceCheckout+RC.mapping.path,RC.mapping,"original26 mapping");
need(Object.keys(extraPins).length===131,"exact131 additional application and historical source pins");
const Q=json("selected/original94/qualification/report.json");
const qualificationInputRows=[];let fixedCount=0,memberCount=0,extraCount=0;
function expectedIdentity(path){
 if(path.startsWith(BASE)&&memberMap.has(path.slice(BASE.length)))return memberMap.get(path.slice(BASE.length)).identity;
 if(path in expectedFixed)return expectedFixed[path];if(path in extraPins)return extraPins[path];
 throw Error("unbound complete actual input path "+path);
}
for(const [path,row]of Object.entries(Q.inputs)){
 eq(row.identity,expectedIdentity(path),"each original qualifier input whole identity "+path);
 if(path.startsWith(BASE)){const m=memberMap.get(path.slice(BASE.length));eq(row.physical,m.physical,"original qualifier and archive physical exact equality "+path);memberCount++;}
 else if(path in fixed){eq(row.physical,fixed[path].stat,"original fixed-source physical exact equality "+path);fixedCount++;}
 else {extraCount++;need(row.physical.st_size===row.identity.bytes&&(row.physical.st_mode&61440)===32768&&row.physical.st_nlink===1,"exact additional source recorded regular physical "+path);}
 qualificationInputRows.push({path,identity:row.identity,archive_payload:memberMap.has(path.slice(BASE.length)),native_fixed:path in fixed,additional_exact_source:path in extraPins,physical:row.physical});
}
need(Object.keys(Q.inputs).length===2855&&fixedCount===327&&memberCount===2397&&extraCount===131,"complete2855 qualifier input census, no missing path");
for(const [p,v]of Object.entries(extraPins))eq(Q.inputs[p].identity,v,"all additional fixed application and reference inputs accounted "+p);
for(const [p,v]of Object.entries(bindings.complete_original_report_pins))eq(memberMap.get(p).identity,v,"complete original four primary report pins "+p);
sections.push({name:"all_original_qualifier_input_bindings",inputs:2855,complete_archive_payload_physicals_matched:memberCount,complete_native_source_physicals_matched:fixedCount,additional_pins_from_exact_original_contract:extraCount,additional_original_physicals_recorded_not_rescanned_here:true,all_input_paths_and_SHA256_bound:true,original_source_contract:identity(NCraw),additional_complete_source_pins:extraPins});


function processRecord(prefix,record,request,budget,controller,configExpected){
 const rr=json(prefix+"/receipt.json"),runner=json(prefix+"/runner.json"),rq=json(prefix+"/request.json");
 eq(rr,record,"complete stage receipt copy "+prefix);eq(runner,record,"entire original runner record "+prefix);eq(rq,request,"complete stage request "+prefix);
 eq(rq.argv,record.argv,"exact original child argv "+prefix);eq(rq.controller,controller,"whole original controller "+prefix);
 need(rq.timeout_seconds===budget&&record.timeout_seconds===budget,"exact original timeout "+prefix);
 need(record.started===true&&record.exit_code===0&&record.stdout_EOF===true&&record.stderr_EOF===true&&record.stderr_bytes===0&&record.forced_cleanup===false,"actual started/exited/EOF/cleanup "+prefix);
 for(const key of ["timed_out","execution_error","resource_violation","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"]){const v=record[key];need(v===undefined||v===null||v===false||(Array.isArray(v)&&v.length===0),"original process refusal/cleanup field "+prefix+"/"+key);}
 need(Number.isSafeInteger(record.pid)&&record.pid>0&&record.termination_method==="exact-PID-starttime-and-pidfd-signals","actual original PID tracking method "+prefix);
 for(const channel of ["stdout","stderr"]){
  const stream=raw(prefix+"/runner."+channel);
  eq(identity(stream),{bytes:record[channel+"_bytes"],sha256:record[channel+"_sha256"]},"complete child stream original EOF identity "+prefix+"/"+channel);
  need(stream===""||stream.endsWith("\n"),"complete original text stream terminates "+prefix+"/"+channel);
 }
 if(configExpected)eq(rq.config,configExpected,"whole side image config in request "+prefix);
 process_rows.push({path:prefix,pid:record.pid,argv:record.argv,cwd:rq.cwd,timeout_seconds:budget,elapsed_seconds:record.elapsed_seconds,exit_code:record.exit_code,stdout_EOF:true,stderr_EOF:true,stdout:{bytes:record.stdout_bytes,sha256:record.stdout_sha256},stderr:{bytes:record.stderr_bytes,sha256:record.stderr_sha256},all_original_cleanup_fields_preserved:true,complete_runner_equals_receipt:true});
}
const stage=json("selected/original94/admission/result.json");
need(stage.status==="PASS_COMBINED3439_ORIGINAL94_REFERENCE_AND_COLD_PREPARATION"&&stage.same_producer_workspace_only===true&&stage.compiler_linker_children_started_by_stage===0&&stage.original_actual_Torch_reference_received===true&&stage.original_actual_Torch_reference_admission_complete===true&&stage.Torch_executed_this_run===false&&stage.native_executed_by_stage===false&&stage.qualification==="HOLD","complete original source/cold/reference preparation before application");
eq(stage.source,C.source,"original preparation exact3439 source");eq(stage.cold_binding.identity,fileMap.get("selected/original94/admission/cold-binding/binding.json").complete_original_identity,"whole original cold binding pin retained, contents not reexecuted here");
eq(stage.cold_binding.path,BASE+"original94/admission/cold-binding/binding.json","same-workspace original cold binding path");
eq(stage.historical_reference.identity,identity(raw("selected/original94/admission/reference/report.json")),"whole historical recovery report binding");
eq(Object.keys(stage.processes).sort(),["bind-complete-current-cold","restore-complete-historical-reference"],"both actual application preparation processes");
for(const [name,budget]of [["bind-complete-current-cold",1800],["restore-complete-historical-reference",600]]){
 const rec=stage.processes[name];const prefix="selected/original94/admission/processes/"+name;
 processRecord(prefix,rec.receipt,rec.request,budget,C.local_inputs["stage.py"]);
 need(rec.request.cwd===BASE+"original94/admission","one original preparation working directory "+name);
 eq(rec.request.complete_contract,identity(appRaw),"actual whole application contract "+name);
 eq(rec.request.argv.slice(0,4),["/usr/bin/python3.12","-I","-S","-B"],"original isolated preparation flags "+name);
}
const prepCold=stage.processes["bind-complete-current-cold"].request.argv;
eq(prepCold.slice(4),[REPO+NS+"/cold_binding.py","--producer-root",REPO.slice(0,-1),"--native-baseline",REPO+".toolchain/public32-fixed-base","--upstream",REPO+".toolchain/hepta","--source",BASE+"admission","--cold",BASE+"cold","--output",BASE+"original94/admission/cold-binding"],"original same-workspace cold reader CLI, no relocation");
const prepReference=stage.processes["restore-complete-historical-reference"].request.argv;
eq(prepReference.slice(4),[REPO+NS+"/reference.py","--source-root",referenceCheckout.slice(0,-1),"--original94",REPO+".toolchain/int64-original94-base/"+C.original_suite_root+"/basis-native/cases94-original.json","--config",REPO+NS+"/reference-inputs.json","--config-sha256",C.local_inputs["reference-inputs.json"].sha256,"--output",BASE+"original94/admission/reference"],"exact original complete historical restore CLI");
for(const [path,row]of Object.entries(stage.source_and_reference_inputs)){eq(row.identity,expectedIdentity(path),"whole preparation input identity "+path);if(Q.inputs[path])eq(row,Q.inputs[path],"complete preparation/qualifier physical record equality "+path);}
const sides={},childPins={},sidePins={},allNativePids=new Set();let totalFrames=0,totalOwners=0;
for(const side of ["a","b"]){
 const p="selected/original94/"+side,dir=BASE+"original94/"+side;
 const r=json(p+"/report.json"),cfg=json("selected/original94/admission/image-"+side+".json"),s=stage.images[side];
 eq(cfg,s.complete_config,"entire actual config re-admitted "+side);eq(cfg,r.config,"entire unchanged side config "+side);eq(identity(raw("selected/original94/admission/image-"+side+".json")),s.identity,"exact actual config whole bytes "+side);
 eq(s.path,BASE+"original94/admission/image-"+side+".json","actual config path "+side);
 need(cfg.side===side&&cfg.functions===3439&&cfg.units_planned===62&&cfg.products_per_build===128&&cfg.same_producer_workspace_only===true&&cfg.artifact_relocation_accepted===false&&cfg.Torch_executed_this_run===false,"original3439 complete configuration semantics "+side);
 eq(cfg.source,C.source,"exact original whole source "+side);
 eq(cfg.image,{bytes:12693504,sha256:"7dfac146bd342581f0de233fb302a7919078a2a5c3a52c6f757acda983b71dca"},"actual original image "+side);
 eq(cfg.build_directory,BASE+"cold/"+side+"/native","same native build directory "+side);
 eq(cfg.build_report,memberMap.get("cold/"+side+"/native/build.json").identity,"original build whole pin "+side);
 eq(cfg.image,memberMap.get("cold/"+side+"/native/heptatorch").identity,"recorded archive image whole pin "+side);
 eq(cfg.source,memberMap.get("cold/"+side+"/native/runtime.hepta").identity,"recorded native runtime source whole pin "+side);
 eq(cfg.cold_binding,stage.cold_binding.identity,"same full original cold binder "+side);
 eq(cfg.paired_report,memberMap.get("cold/result.json").identity,"same complete paired cold report "+side);
 need(r.status==="PASS_COMBINED3439_ORIGINAL94_COMPLETE_PURE_AND_FIXED92_STRICT"&&r.error===null&&r.all_inputs_unchanged===true&&r.original_raw_replay_complete===true&&r.native_executed===true&&r.native_execution_attempted===true&&r.side===side&&r.same_producer_workspace_only===true&&r.artifact_relocation_accepted===false&&r.actual_reference_rerun===false&&r.Torch_executed_this_run===false&&r.actual_Torch_executed===false,"all original side outcome predicates "+side);
 eq([r.native_cases,r.normal_forwards,r.values,r.matmul_refusals,r.UInt64_factory_only_controls,r.resource_controls,r.reference_cases,r.native_Torch_fields],[94,80,351,11,1,2,92,3668],"all original94 disjoint categories "+side);
 need(r.observed_native_recipe_processes===94&&r.observed_prerequisite_native_processes===1&&r.observed_native_processes===95&&r.frames===1725&&r.Owner_endpoints===3450,"actual original side full counts "+side);
 eq(Object.keys(r.processes).sort(),PHASES.slice().sort(),"all seven original phases "+side);
 const factory=json(p+"/UInt64-factory-control/report.json");
 const indexSHA=factory.source_manifest.sha256;
 const expectedArgv=[
 [REPO+NS+"/adapt.py","--original-root",REPO+".toolchain/int64-original94-base/"+C.original_suite_root,"--config",s.path,"--config-sha256",s.identity.sha256,"--output",dir+"/prepared"],
 [dir+"/prepared/native-producer/prepare3439.py","--build",cfg.build_directory,"--output",dir+"/native-source"],
 [dir+"/prepared/native-producer/one-factory-control.py","--build",cfg.build_directory,"--observer",dir+"/native-source","--source-index-sha256",indexSHA,"--output",dir+"/UInt64-factory-control"],
 [dir+"/native-source/probe.py","--build",cfg.build_directory,"--source-index-sha256",indexSHA,"--output",dir+"/native94"],
 [dir+"/prepared/pure-producer/pure.py","--native-directory",dir+"/native94","--observer-directory",dir+"/native-source","--build-directory",cfg.build_directory,"--output",dir+"/pure94"],
 [dir+"/prepared/strict-producer/prepare3439.py","--native-report",dir+"/native94/report.json","--native-report-sha256",r.reports.native94.sha256,"--pure-report",dir+"/pure94/report.json","--pure-report-sha256",r.reports.pure94.sha256,"--reference",cfg.reference_directory,"--reference-relocations",cfg.reference_relocations_path,"--reference-relocations-sha256",cfg.reference_relocations.sha256,"--output",dir+"/strict-source"],
 [dir+"/strict-source/compare.py","--variant","int64_combined3439","--native-report",dir+"/native94/report.json","--pure-report",dir+"/pure94/report.json","--build-directory",cfg.build_directory,"--native-sources",dir+"/native-source","--reference",cfg.reference_directory,"--reference-relocations",dir+"/strict-source/reference-relocations.json","--output",dir+"/strict92"]
 ];
 for(let i=0;i<7;i++){
  const phase=PHASES[i],prefix=p+"/processes/"+phase,request=json(prefix+"/request.json");
  processRecord(prefix,r.processes[phase],request,BUDGETS[i],C.local_inputs["run.py"],s.identity);
  eq(request.cwd,dir,"original side process cwd "+side+"/"+phase);eq(request.argv,["/usr/bin/python3.12","-I","-S","-B",...expectedArgv[i]],"complete original phase CLI from fixed source "+side+"/"+phase);
 }
 const children={};
 for(const [name,relative]of [["source","prepared/source-admission.json"],["UInt64-factory-control","UInt64-factory-control/report.json"],["native94","native94/report.json"],["pure94","pure94/report.json"],["strict92","strict92/report.json"]]){
  const expected=r.reports[name],path=p+"/"+relative;eq(expected.path,dir+"/"+relative,"original child exact path "+side+"/"+name);
  eq(pin(expected),fileMap.get(path).complete_original_identity,"complete child report receipt identity "+side+"/"+name);
  eq(memberMap.get("original94/"+side+"/"+relative).identity,pin(expected),"whole child in7817 manifest "+side+"/"+name);
  if(name!=="native94"){children[name]=json(path);eq(children[name].status,expected.status,"whole actual child status "+side+"/"+name);}
 }
 const prepared=children.source,pure=children.pure94,strict=children.strict92;
 need(prepared.status==="PASS_COMBINED3439_ORIGINAL94_COMPLETE_SOURCE_ADAPTATION_ONLY"&&prepared.same_producer_workspace_only===true&&prepared.artifact_relocation_accepted===false&&prepared.Torch_executed_this_run===false&&prepared.numerical_executed===false&&prepared.old_numeric_qualification_transferred===false,"complete original source adapter scope "+side);
 need(factory.status==="PASS_EXACT_SINGLE_FACTORY_CONTROL_ONLY"&&factory.full94_qualification===false&&factory.frames===9&&factory.complete_Owner_endpoints===18,"original prerequisite factory-only scope "+side);
 eq(factory.case_report,r.prerequisite_native_process.report,"full original prerequisite process report pin "+side);
 eq(factory.case_report,memberMap.get("original94/"+side+"/UInt64-factory-control/91/report.json").identity,"prerequisite report original archive pin "+side);
 need(Number.isSafeInteger(r.prerequisite_native_process.pid)&&r.prerequisite_native_process.pid>0&&!allNativePids.has(r.prerequisite_native_process.pid),"distinct real prerequisite native PID "+side);allNativePids.add(r.prerequisite_native_process.pid);
 eq(pure.original_report,pin(r.reports.native94),"pure observes exact whole native report "+side);
 need(pure.status==="PASS_ALL94_COMPLETE_RAW_NUMERICAL_METADATA_OWNER_REPLAY"&&pure.complete_original_case_reports_equal===true&&pure.all_inputs_unchanged===true&&pure.cases===94&&pure.rows.length===94&&pure.frames===r.frames&&pure.Owner_endpoints===r.Owner_endpoints&&pure.error===null,"all original recorded pure predicates "+side);
 eq(pure.audit,{process_attempts:0,torch_import_attempts:0},"pure earliest complete audit "+side);eq(pure.source,C.source,"pure source "+side);eq(pure.native,cfg.image,"pure native "+side);
 eq(strict.original_native,pure.original_report,"strict exact original native bytes "+side);eq(strict.independent_pure_report,pin(r.reports.pure94),"strict exact whole independent pure bytes "+side);
 eq(strict.actual_reference,C.fixed_reference.actual_matmul_report,"strict fixed original92 reference "+side);eq(strict.original_provenance,C.fixed_reference.actual_eleven_report,"strict exact original11 provenance "+side);
 need(strict.status==="PASS_ALL80_INT64_FORWARD351_VALUES_AND_ALL94_EXPLICIT_SCOPES_WITH_FIXED_TORCH92"&&strict.native_Torch_tensor_field_comparisons===3668&&strict.rows.length===94&&strict.all11_original_predicates===true&&strict.entire_before_after_custody_equal===true&&strict.all_native_pure_input_files_reread===true&&strict.failures.length===0&&strict.error===null&&strict.processes_launched===false&&strict.Torch_imported===false&&strict.new_numerical_execution===false&&strict.current_private_environment_rechecked===false,"all original strict recorded predicate outcomes "+side);
 eq(strict.audit,{process_attempts:0,torch_import_attempts:0},"strict complete zero-process audit "+side);eq(strict.source,C.source,"strict source "+side);eq(strict.native,cfg.image,"strict native "+side);
 for(const report of [r,prepared,pure,strict])for(const [path,want]of Object.entries(report.inputs))eq(pin(want),expectedIdentity(path),"complete original side input source or archive pin "+side+"/"+path);
 for(const [path,want]of Object.entries(s.complete_external_inputs)){eq(want,expectedIdentity(path),"entire admitted external input identity "+side+"/"+path);eq(r.inputs[path],want,"same actual side external input "+side+"/"+path);}
 for(const row of strict.rows){need(Number.isSafeInteger(row.native_pid)&&row.native_pid>0&&!allNativePids.has(row.native_pid),"distinct actual native case PID "+side+"/"+row.name);allNativePids.add(row.native_pid);}
 totalFrames+=r.frames;totalOwners+=r.Owner_endpoints;
 childPins[side]={native:pin(r.reports.native94),pure:pin(r.reports.pure94),strict:pin(r.reports.strict92),image:cfg.image,frames:r.frames,Owner_endpoints:r.Owner_endpoints,observed_native_recipe_processes:94,observed_prerequisite_native_processes:1};
 sidePins[side]={path:dir+"/report.json",identity:identity(raw(p+"/report.json"))};
 sides[side]={image:cfg.image,whole_native_report:pin(r.reports.native94),whole_pure_report:pin(r.reports.pure94),whole_strict_report:pin(r.reports.strict92),frames:r.frames,Owner_endpoints:r.Owner_endpoints,phase_names:PHASES,case_PIDs:strict.rows.map(x=>({name:x.name,pid:x.native_pid})),prerequisite_native_process:r.prerequisite_native_process,numeric_values_not_recomputed_by_this_reader:true};
}
need(process_rows.length===16&&new Set(process_rows.map(x=>x.pid)).size===16&&allNativePids.size===190,"14 side supervisors, two preparation supervisors and190 distinct recorded native children");
sections.push({name:"complete_original_application_processes",processes:process_rows,actual_native_PIDs:[...allNativePids],sides,supervised_source_or_application_processes:16,native_case_and_prerequisite_processes:190});


const plan=parse(source(C.original_suite_root+"/basis-native/cases94-original.json",C.original94_fixture),"entire unchanged original94 fixture");
need(plan.cases.length===94&&plan.success_cases===80&&plan.refusal_cases===14&&plan.reference_cases===92&&plan.native_resource_cases===2,"original full94 population");
const HR="/data/heptatorch-int64-matmul92-fixed-reference-v1/",HENV="/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/";
const historyProof=[];
function hist(path){const name=RC.mapping_values[path];need(typeof name==="string","exact historical26 mapping "+path);let v=input.historical[path];if(path===HR+"actual92/actual-provenance/report.json")v=raw("selected/original94/admission/reference/actual92/actual-provenance/report.json");if(path===HR+"actual92/actual-provenance/matmul-report.json")v=raw("selected/original94/admission/reference/actual92/actual-provenance/matmul-report.json");need(typeof v==="string","whole historical original raw "+path);eq(identity(v),RC.files[name],"exact complete historical whole bytes "+path);return v;}
const restored=json("selected/original94/admission/reference/report.json");
need(restored.status==="PASS_COMPLETE_ORIGINAL_FIXED92_REFERENCE_AND_CUSTODY"&&restored.original_actual_Torch_reference_received===true&&restored.original_actual_Torch_reference_admission_complete===true&&restored.Torch_executed_this_run===false&&restored.native_executed_this_run===false&&restored.current_private_installation_scanned===false&&restored.new_numeric_qualification===false&&restored.original_private_files===17467&&restored.original_official_members===12567&&restored.original_reference_cases===92,"historical recovery scope distinct from current execution");
eq(restored.complete_custody,RC.custody,"exact original full historical custody identity");eq(restored.complete_gzip,pin(RC.gzip),"exact original gzip identity");eq(restored.complete_suite,RC.suite,"complete historical suite identity");eq(restored.entire_original_reference_block,identity(block),"original3987-byte reference block");
need(Object.keys(RC.mapping_values).length===26&&Object.keys(restored.complete_recovered_files).length===26,"all26 recovered original source/report files");
for(const [old,name]of Object.entries(RC.mapping_values)){
 const content=hist(old),r=restored.complete_recovered_files[old];
 eq(pin(r),identity(content),"each actually recovered historical whole file "+old);
 const current=old.startsWith(HR+"actual92/")?BASE+"original94/admission/reference/actual92/"+old.slice((HR+"actual92/").length):BASE+"original94/admission/reference/relocated/"+name;
 eq(r.path,current,"explicit current installation path without rewriting historical argv "+old);
 eq(memberMap.get(current.slice(BASE.length)).identity,identity(content),"same entire historical member in original archive "+old);
 historyProof.push({historical_path:old,current_path:current,identity:identity(content)});
}
const suite=parse(hist(HR+"actual92/report.json"),"whole original fixed92 suite");
const histReceipt=parse(hist(HR+"actual92/process/runner.json"),"whole original fixed92 process receipt");
const intent=parse(hist(HR+"actual92/process/request-intent.json"),"whole original fixed92 request intent");
const prov=json("selected/original94/admission/reference/actual92/actual-provenance/report.json");
const observed92=json("selected/original94/admission/reference/actual92/actual-provenance/matmul-report.json");
eq(suite.process,histReceipt,"entire original fixed92 process receipt");
need(histReceipt.started===true&&histReceipt.exit_code===0&&histReceipt.stdout_EOF===true&&histReceipt.stderr_EOF===true&&histReceipt.stderr_bytes===0&&histReceipt.forced_cleanup===false,"actual original historical child success/EOF");
for(const k of ["cleanup_errors","running_descendants_after_cleanup","terminated_process_groups"])eq(histReceipt[k],[],"historical original cleanup "+k);
for(const channel of ["stdout","stderr"])eq(identity(hist(HR+"actual92/process/runner."+channel)),{bytes:histReceipt[channel+"_bytes"],sha256:histReceipt[channel+"_sha256"]},"whole historical process stream "+channel);
need(suite.status==="PASS_COMPLETE_FIXED_TORCH92_AND_FULL_CUSTODY"&&suite.entire_before_after_custody_equal===true&&suite.lock_released_before_join===true&&suite.all_inputs_unchanged===true&&suite.private_files===17467&&suite.official_members===12567&&suite.Torch_executed===true&&suite.native_executed===false,"all original historical suite custody predicates");
eq(pin(suite.before),RC.custody,"complete original before-custody pin");eq(pin(suite.after),RC.custody,"complete original after-custody pin");
eq(suite.request_intent,intent,"whole original request intent");eq(intent.argv,histReceipt.argv,"original historical complete argv");need(intent.timeout_seconds===histReceipt.timeout_seconds&&histReceipt.timeout_seconds===1200,"original historical process timeout");
eq(prov.actual_process.pid,histReceipt.pid,"same original provenance PID");eq(prov.actual_process.argv,histReceipt.argv,"same original provenance argv");eq(prov.actual_process.flags,{isolated:0,no_site:0,dont_write_bytecode:1,optimize:0},"original actual reference flags");
eq(prov.actual_process.cwd,intent.cwd,"original actual provenance cwd");
eq(prov.audit,{process_attempts:0},"earliest original provenance audit");
need(prov.status==="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES"&&prov.Torch_executed===true&&prov.HeptaTorch_native_executed===false&&prov.previous_actual_reference_observations_transferred===false&&prov.actual_cpu_capability==="AVX2"&&prov.torch_threads===1,"actual original eleven-predicate reference result");
eq(prov.inputs[HENV+"reference-repository/tests/pytorch_oracle.py"].sha256,"ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae","actual original oracle source pin");
const oracle=source("tests/pytorch_oracle.py",pin(prov.inputs[HENV+"reference-repository/tests/pytorch_oracle.py"]));
const lockRaw=source("compatibility/pytorch-oracle-lock.json",pin(prov.inputs[HENV+"reference-repository/compatibility/pytorch-oracle-lock.json"]));
const upstream=parse(source("compatibility/upstream-lock.json",pin(prov.inputs[HENV+"reference-repository/compatibility/upstream-lock.json"])),"original upstream inventory lock");
const lock=parse(lockRaw,"original fixed-wheel lock"),E=lock.oracle,O=prov.oracle_provenance.observed;
eq(prov.oracle_provenance.expected,E,"whole original oracle expected object from lock");
need(lock.format==="heptatorch.pytorch-oracle-lock.v1"&&lock.inventory_commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"&&upstream.commit===lock.inventory_commit&&lock.inventory_tag==="v2.15.0"&&lock.release_source_equivalence.inventory_commit===lock.inventory_commit&&lock.release_source_equivalence.wheel_build_commit===E.git_commit,"original release/build inventory pair lock");
eq(prov.oracle_provenance.lock_sha256,identity(lockRaw).sha256,"original whole lock SHA");eq(prov.oracle_provenance.release_source_equivalence,lock.release_source_equivalence,"complete original qualified source-equivalence annotation");
const DIRECT=O.direct_url||{},DOWNLOAD=O.install_report?.download_info||{};
const eleven={
python_matches:O.python.implementation===E.python.implementation&&equal(O.python.version,E.python.version),
platform_matches:equal(O.platform,E.platform),
version_backend_matches:O.version===E.version&&equal(O.backend_versions,E.backend_versions),
git_matches_oracle_build_pin:O.git_commit===E.git_commit,
distribution_version_matches:O.distribution_version===E.version,
direct_url_matches:DIRECT.url===E.wheel.url,
direct_url_archive_sha256_matches:DIRECT.archive_info?.hashes?.sha256===E.wheel.sha256,
pip_report_url_matches:DOWNLOAD.url===E.wheel.url,
pip_report_archive_sha256_matches:DOWNLOAD.archive_info?.hashes?.sha256===E.wheel.sha256,
pip_report_version_matches:O.install_report?.metadata_version===E.version,
pip_report_requested:O.install_report?.requested===true
};
const start=oracle.indexOf("CHECKS = {"),end=oracle.indexOf("\nPROVENANCE =",start);need(start>=0&&end>start,"complete original11 predicate source interval");
const exactPredicateBlock=oracle.slice(start,end);const sourceNames=[...exactPredicateBlock.matchAll(/^    '([^']+)':/gm)].map(x=>x[1]);
eq(Object.keys(eleven),sourceNames,"all11 original predicates mapped in exact source order");
eq(eleven,prov.oracle_provenance.checks,"every original11 predicate independently recomputed from exact expected/observed data");
need(Object.values(eleven).every(v=>v===true)&&prov.oracle_provenance.metadata_error===null&&prov.oracle_provenance.status==="PASS","all original exact11 true, no metadata exception");
need(observed92.status==="OBSERVED_ALL92_ACTUAL_FIXED_TORCH_MATMUL"&&observed92.cases===92&&observed92.rows.length===92&&observed92.Torch_executed===true&&observed92.native_executed===false&&observed92.native_qualified===false,"original actual92 report scope");
eq(observed92.actual_process.pid,histReceipt.pid,"same actual92 historical PID");eq(observed92.actual_process.argv,histReceipt.argv,"same actual92 whole argv");eq(observed92.actual_process.cwd,intent.cwd,"same actual92 cwd");
eq(observed92.original_eleven_report,identity(raw("selected/original94/admission/reference/actual92/actual-provenance/report.json")),"actual92 binds entire eleven-predicate report");
eq(observed92.source_manifest,suite.source_manifest,"actual92 same source manifest");
need(observed92.rng_unchanged===true&&observed92.rng_before_hex===observed92.rng_after_hex&&observed92.all_inputs_unchanged===true,"original actual92 same inputs and complete RNG state");
eq(observed92.audit,{process_attempts:0},"original actual92 audit");eq(observed92.original_audit,observed92.audit,"original provenance audit retained");
const referencePlan=parse(hist(HR+"source/cases.json"),"whole92 historical case plan");
eq(referencePlan.cases,plan.cases.filter(x=>x.actual_reference===true),"all92 exact original literal case objects and order preserved");
eq(observed92.rows.map(x=>x.spec),referencePlan.cases,"all92 actual original specs, no source-generated expectations substituted");
need(new Set(observed92.rows.map(x=>x.name)).size===92&&observed92.rows.every(x=>x.actual_pid===histReceipt.pid),"92 unique original reference names and same process");
for(const group of ["inputs","fixed_sources"])for(const [path,wanted]of Object.entries(suite[group]))eq(identity(hist(path)),pin(wanted),"every whole historical suite source "+path);
need(Object.keys(suite.inputs).length===8&&Object.keys(suite.fixed_sources).length===11,"exact historical eight inputs/eleven fixed sources");
const relocationKeys=[...new Set([...Object.keys(suite.inputs),...Object.keys(suite.fixed_sources),suite.before.path,suite.after.path])].sort();
need(relocationKeys.length===21,"exact21 historical reference relocation domain");
need(restored.complete_custody_intervals.length===43&&RC.custody_parts.length===43,"all43 original custody intervals");
let compressedOffset=0;
for(let i=0;i<43;i++){const a=restored.complete_custody_intervals[i],b=RC.custody_parts[i];need(a.index===i&&a.offset===compressedOffset&&b.path==="parts/custody-part-"+String(i).padStart(4,"0")+".b64","contiguous original custody interval "+i);eq(a.encoded,pin(b),"whole custody encoded interval pin "+i);eq(a.raw,pin(b.raw),"whole custody decoded interval pin "+i);need(a.raw.bytes===Math.min(45000,RC.gzip.bytes-compressedOffset),"original bounded43 division "+i);compressedOffset+=a.raw.bytes;}
need(compressedOffset===RC.gzip.bytes,"all original compressed bytes accounted by43 intervals");
for(const side of ["a","b"]){
 const strict=json("selected/original94/"+side+"/strict92/report.json");
 eq(Object.keys(strict.relocation_uses).sort(),relocationKeys,"exact original relocation key set "+side);
 eq(strict.rows.map(x=>x.name),plan.cases.map(x=>x.name),"complete original94 comparison order "+side);
 let forwards=0,shape=0,dtype=0,factory=0,resource=0,fieldCount=0;const FIELDS=["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex"];
 for(let i=0;i<94;i++){const spec=plan.cases[i],r=strict.rows[i];
  if(spec.actual_reference===false){resource++;need(r.scope==="native-only resource bound; no Torch parity claimed"&&r.native_status===spec.error&&!r.comparisons,"unchanged native-only resource scope "+side+"/"+spec.name);continue;}
  need(r.Torch_pid===histReceipt.pid,"unchanged original reference process per case "+side+"/"+spec.name);
  if(spec.name==="refuse_UInt64"){factory++;need(r.native_factory_refusals===2&&r.native_Torch_tensor_comparisons===0&&r.native_scope==="factory-only refusal; matmul not executed"&&!r.comparisons,"explicit factory97-only scope, no UInt64 native matmul "+side);continue;}
  need(r.native_status===spec.error,"original per-case refusal code retained "+side+"/"+spec.name);
  const roles=spec.error===0?["input_a","input_b","result"]:["input_a","input_b"];
  eq(r.comparisons.map(x=>x.role),roles,"complete original14field observation roles "+side+"/"+spec.name);
  if(spec.error===0)forwards++;else if(spec.error===2)shape++;else if(spec.error===7)dtype++;else need(false,"unknown original refusal code");
  for(const comparison of r.comparisons){eq(comparison.fields,FIELDS,"entire original14field names/order "+side+"/"+spec.name+"/"+comparison.role);need(comparison.all_equal===true,"recorded full original14field comparison passed "+side+"/"+spec.name+"/"+comparison.role);fieldCount+=comparison.fields.length;}
 }
 eq([forwards,shape,dtype,factory,resource,fieldCount],[80,6,5,1,2,3668],"original disjoint predicates and recorded14field population "+side);
}
sections.push({name:"historical_original11_and_qualification_scope",historical_pid:histReceipt.pid,original_process:histReceipt,eleven,complete_exact_original_CHECKS_source:exactPredicateBlock,original_predicate_source_identity:identity(oracle),fixed_lock:identity(lockRaw),all26_historical_complete_file_bindings:historyProof,reference_specs_and_order_equal:true,historical_custody_before_after_identity:RC.custody,original43_interval_identities_reconciled:true,full_custody_raw_not_decompressed_here:true,recorded_per_side_fields:3668,original_per_side_cases:{forward:80,shape_refusal_2:6,dtype_refusal_7:5,UInt64_factory97_only:1,native_resource_only:2},current_Torch_execution:false});


const expectedQualification={
 Torch_executed_this_run:false,UInt64_factory97_only_cases_per_image:1,
 application_qualification:"FINITE_ORIGINAL94_ON_BOTH_IMAGES_ONLY",
 audit:{process_attempts:0,torch_import_attempts:0},
 cases_per_image:94,complete_Owner_endpoints:totalOwners,
 complete_child_report_pins:childPins,
 complete_preparation:identity(raw("selected/original94/admission/result.json")),
 complete_side_reports:sidePins,frames:totalFrames,
 full_pytorch_rewrite_complete:false,historical_reference_cases:92,
 matmul_refusal_cases_per_image:11,native:sides.a.image,
 native_Torch_tensor_field_comparisons:7336,native_recipe_processes:188,
 native_resource_cases_per_image:2,new_native_executed_by_join:false,
 normal_forward_cases_per_image:80,observed_native_processes:190,
 original_actual_Torch_reference_received:true,prerequisite_factory_processes:2,
 qualification:"HOLD",
 schema:"heptatorch.int64-original94-combined3439.complete-two-image-qualification.v1",
 source:C.source,status:"PASS_BOTH_COMBINED3439_ORIGINAL94_NATIVE_PURE_AND_HISTORICAL_FIXED92"
};
eq(Object.keys(Q).sort(),[...Object.keys(expectedQualification),"inputs"].sort(),"complete original qualifier exact top-level field population");
for(const [name,value]of Object.entries(expectedQualification)){eq(Q[name],value,"each exact original qualifier field "+name);qualifier_fields.push({name,value,recomputed_from_whole_original_reports:true});}
eq(sides.a.image,sides.b.image,"same entire original image identity on two cold sides");
need(totalFrames===3450&&totalOwners===6900,"full original94 two-side frame/Owner endpoint census");
const originalCompare=source(C.original_suite_root+"/basis-strict/basis-typed2821-compare.py",C.original_suite_inputs["basis-strict/basis-typed2821-compare.py"]);
const strictPrepare=source(C.original_suite_root+"/basis-strict/prepare.py",C.original_suite_inputs["basis-strict/prepare.py"]);
const adapter=source(NS+"/adapt.py",C.local_inputs["adapt.py"]);
const start11=originalCompare.indexOf('        need(prov["status"]'),end11=originalCompare.indexOf('        need(t["status"]',start11);
need(start11>=0&&end11>start11,"original complete eleven-PID-argv-flags block located");
const exact11=originalCompare.slice(start11,end11);
need(block.includes(exact11),"original11 PID/argv/flags/audit predicate block retained byte for byte in3987 reference block");
need(strictPrepare.includes("need(old[start:end] in current")&&strictPrepare.includes("all_original_eleven_PID_argv_flags_predicates_retained=True"),"original strict producer retains entire original provenance block");
need(referenceSource.includes('exec(compile(textwrap.dedent(block.decode("ascii"))')&&referenceSource.includes('original_actual_Torch_reference_received=True')&&referenceSource.includes('Torch_executed_this_run=False'),'original complete historical block executed only as data admission in reference source');
need(adapter.includes("reference-relocations"),"complete original explicit historical-path adapter");
const originalQualifierGuardLabels=[
 "complete actual preparation before both suites",
 "complete actual original94 side with same admitted image",
 "all exact original94 categories and original prerequisite",
 "all original seven phases",
 "all original actual child process identities, budgets and cleanup",
 "whole successful child stdout/stderr EOF",
 "exact completed original child report path",
 "whole original child outcome",
 "every original native recipe completed on current exact3439",
 "same entire raw native/Owner replay under the unchanged pure program",
 "entire unchanged fixed92 mathematical and14field qualification",
 "two independently built identical images and no numerical execution by this join"
];
for(const label of originalQualifierGuardLabels)need(qualifier.includes('"'+label+'"'),"complete fixed original qualifier clause retained "+label);
sections.push({name:"every_original_qualifier_field",whole_original_qualifier:identity(qualifier),whole_original_application_common:identity(common),guard_labels:originalQualifierGuardLabels,exact_source_inherited_eleven_block:exact11,fields:qualifier_fields,inputs_complete_reconciled:2855,native_row_numeric_semantics_are_separately_reviewed_by_root:true,full_original_native_report_SHA_bound_without_rewriting:true});
const rawProofPending=fileMap.get("complete-TAR-readback.json").complete_original_identity;
return {schema:"heptatorch.original94.independent-custody-qualification-review.v1",status:"PASS_COMPLETE_ORIGINAL_SOURCE_PROCESS_CUSTODY_AND_RECORDED_QUALIFICATION",checks,boundary,
 complete_original_receipt:identity(input.receipt),
 official_original_application:{run:officialRun.id,job:job.id,head:officialRun.head_sha,attempt:officialRun.run_attempt,artifact:officialArtifact.id},
 original_source:C.source,original_Owner:C.native_gate.Owner_source,original_native:sides.a.image,
 full_file_receive_scope:{original_files_in_root_receipt:117,original_bytes_in_root_receipt:85106343,whole_original_reports_parsed_here:received.length,complete_files_parsed:received},
 complete_original_source_proofs:source_proofs,complete_parser_statistics:parse_stats,
 full_qualifier_input_records:qualificationInputRows,full_original_native_fixed_source_records:source_rows,
 sections,
 pending_separate_large_TAR_proof:{identity:rawProofPending,parsed_here:false,actual_TAR_or_ZIP_bytes_downloaded_here:false},
 qualification:"HOLD",finite_recorded_application_qualification:Q.application_qualification
};
}