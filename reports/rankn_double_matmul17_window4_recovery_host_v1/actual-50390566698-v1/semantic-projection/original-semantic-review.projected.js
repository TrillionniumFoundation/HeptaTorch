function createNative17OriginalReportAudit(identity,parseStrict,utf8){
"use strict";
const CONTRACT_ID={"bytes":68882,"sha256":"184b2cf0d165d37508c22ff5669a50b92d98c8b1c0c60406f8afc30edc74d8b7"};
const FIELDS=["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset_elements","version","requires_grad","is_leaf","is_view","logical_bytes","logical_bytes_hex","storage_bytes_hex"];
function need(x,m){if(!x)throw Error("Native17 original report audit: "+m);}
function canon(v){if(Array.isArray(v))return "["+v.map(canon).join(",")+"]";if(v&&typeof v==="object")return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";return JSON.stringify(v);}
function eq(a,b){return canon(a)===canon(b);}
function parse(raw){return parseStrict(typeof raw==="string"?raw:utf8.decode(raw)).value;}
function pin(raw,want,m){need(eq(identity(raw),want),"whole file identity "+m);}
function u64(raw,at){need(at>=0&&at+8<=raw.length,"whole u64");let n=0n;for(let i=7;i>=0;i--)n=n*256n+BigInt(raw[at+i]);return n;}
function text8(raw,at){return String.fromCharCode(...raw.subarray(at,at+8));}
function outer(raw,magic){need(raw instanceof Uint8Array,"whole raw wire bytes");const rows=[];let at=0;while(at<raw.length){need(at+16<=raw.length&&text8(raw,at)===magic,"complete original wire magic");const n=u64(raw,at+8);need(n>=32n&&n<=1048576n&&BigInt(at+16)+n<=BigInt(raw.length),"complete original bounded wire frame");rows.push(raw.subarray(at+16,at+16+Number(n)));at+=16+Number(n);}need(at===raw.length,"whole original outer EOF");return rows;}
return async function review(contractRaw,receipt,loadWhole){
 pin(contractRaw,CONTRACT_ID,"fixed published contract");const c=parse(contractRaw);
 need(c.run_id===50291728808&&c.job_id===155123282862&&c.artifact_id===17234665546&&c.run_head==="116cd58bf11ff56512368cf1eb927b4e76f5fb91","one immutable actual application failure");
 need(receipt.status==="PASS_ALL_COMPLETE_ORIGINAL_FAILURE_FILES_TRANSPORT_ONLY"&&receipt.all_original_selected_file_bytes_received_and_durably_stored===true&&receipt.all_original_whole_file_SHA256_recomputed_on_host===true&&receipt.original_failure_reclassified===false,"completed entire original report transport");
 need(receipt.fixed_original_run===c.run_id&&receipt.fixed_original_job===c.job_id&&receipt.fixed_original_head===c.run_head&&receipt.fixed_original_artifact===c.artifact_id&&eq(receipt.fixed_original_ZIP,c.zip),"same immutable original evidence");
 pin(receipt.complete_original_index,receipt.complete_preparation.complete_index,"entire actual prepared byte index");
 const index=parse(receipt.complete_original_index),rows=index.complete_original_files;
 need(eq(index.source_contract,CONTRACT_ID)&&rows.length===receipt.complete_original_files.length&&index.complete_original_bytes===receipt.complete_original_bytes,"complete original selected-file census");
 const files=new Map(rows.map(r=>[r.original_path,r]));need(files.size===rows.length,"no duplicate original file");
 for(let i=0;i<rows.length;i++)need(rows[i].index===i&&eq(rows[i].identity,receipt.complete_original_files[i].identity)&&rows[i].original_path===receipt.complete_original_files[i].original_path,"all complete received file identities");
 async function bytes(name){const f=files.get(name);need(f&&typeof loadWhole==="function","complete original file loader "+name);const raw=await loadWhole(name,{identity:f.identity,first_part:f.first_part,part_count:f.part_count,complete_parts:receipt.complete_original_parts.slice(f.first_part,f.first_part+f.part_count)});need(typeof raw==="string"||raw instanceof Uint8Array,"entire original byte return "+name);pin(raw,f.identity,name);return typeof raw==="string"?utf8.encode(raw):raw;}
 async function json(name){return parse(await bytes(name));}
 async function lines(name){const raw=await bytes(name),s=utf8.decode(raw);need(!s||s.endsWith("\n"),"whole JSONL EOF "+name);return s?s.slice(0,-1).split("\n").map(v=>parse(v)):[];}
 need(eq(files.get("manifest.json").identity,c.known_zip_member_pins["manifest.json"]),"fixed original whole manifest pin");let manifest=await json("manifest.json");
 need(manifest.schema===c.original_manifest_schema&&manifest.root===c.original_manifest_root&&manifest.file_count===59860&&Object.keys(manifest.files).length===59860&&manifest.file_bytes===3040924563,"whole actual original manifest census");
 let allBytes=0;for(const[name,r]of Object.entries(manifest.files)){need(typeof name==="string"&&name[0]!=="/"&&!name.includes("\\")&&!name.includes("\0")&&!name.split("/").some(x=>!x||x==="."||x===".."),"canonical original member");need(Number.isSafeInteger(r.identity.bytes)&&r.identity.bytes>=0&&/^[0-9a-f]{64}$/.test(r.identity.sha256)&&r.physical.st_size===r.identity.bytes&&(r.physical.st_mode&61440)===32768&&r.physical.st_nlink===1&&r.mode===(r.physical.st_mode&4095),"every original full manifest identity and regular physical role");allBytes+=r.identity.bytes;}
 need(allBytes===3040924563,"sum of every original member byte");
 const names=Object.keys(manifest.files),patterns=c.complete_report_selection_patterns.map(s=>new RegExp(s));
 const selected=names.filter(n=>patterns.some(p=>{const m=p.exec(n);return m&&m[0].length===n.length;})).sort();
 need(eq(selected,index.complete_report_members)&&c.groups.reports.members.every(n=>selected.includes(n)),"all original reports selected from the whole immutable manifest");
 for(const prefix of c.original_unreached_prefixes)need(!names.some(n=>n.startsWith(prefix)),"original unexecuted stage has no fabricated result");
 const wanted=[...selected,...c.groups.sources.members,...c.groups.manifest.members];
 need(eq(rows.map(r=>r.original_path),wanted),"every original selected report, source and metadata exactly once");
 for(const r of rows)if(r.original_archive==="tar"){const original=manifest.files[r.original_path];need(original&&eq(original.identity,r.identity)&&eq(original.physical,r.original_group_record.original_physical)&&original.mode===r.original_group_record.original_mode,"entire received file binds to original whole manifest");}
 for(const[name,p]of Object.entries(c.whole_original_stage_inputs))need(eq(manifest.files[name]?.identity,p),"whole original fixed staged source");
 manifest=null;
 const fixture=await json("staged-repository/tests/rankn_double_matmul17_native3394_v1/fixtures.json");
 const originalQualifier=utf8.decode(await bytes("staged-repository/tests/rankn_double_matmul17_native3394_v1/qualify.py"));
 need(originalQualifier.includes('TENSOR_FIELDS = ("dtype", "element_size", "shape", "strides", "numel", "storage_bytes",\n                 "storage_offset_elements", "version", "requires_grad", "is_leaf", "is_view",\n                 "logical_bytes", "logical_bytes_hex", "storage_bytes_hex")'),"original complete fourteen-field definition");
 need(fixture.cases.length===17&&fixture.cases[15].recipe.forward_refusal.name==="third"&&fixture.cases[15].recipe.forward_refusal.error===7,"all original17 fixtures and unchanged case15");
 const app=await json("application/report.json"),native=await json("application/native/report.json"),reference=await json("application/reference/report.json");
 need(app.status==="FAIL_BOUNDED_ACTUAL_APPLICATION"&&app.native_executed===true&&app.Torch_executed===true&&app.qualification==="HOLD"&&app.runtime_qualified===false&&app.full_pytorch_rewrite_complete===false&&!Object.hasOwn(app,"actual_qualification"),"whole original application failure remains failure");
 need(native.status==="FAIL_NATIVE_TRAJECTORIES"&&native.native_executed===true&&native.Torch_executed===false&&native.qualification==="HOLD"&&native.numerical_qualified===false&&native.runtime_qualified===false,"original actual native failure report");
 need(native.failure.type===c.original_known_failure.type&&native.failure.message===c.original_known_failure.message,"whole actually logged original assertion");
 need(reference.status==="PASS_ALL_SEVENTEEN_ACTUAL_PINNED_AVX2_REFERENCE_TRAJECTORIES"&&reference.Torch_executed===true&&reference.native_executed===false&&reference.allow_unverified_local===false&&reference.cpu_capability==="AVX2"&&reference.c10_cpu_capability==="AVX2"&&reference.actual_threads===1&&reference.actual_version==="2.15.0+cpu"&&reference.actual_git_version==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"&&reference.complete_official_wheel_after_numerical_program===true,"full actual original reference report and pinned AVX2 scope");
 need(Object.values(reference.oracle_provenance.checks).length===11&&Object.values(reference.oracle_provenance.checks).every(v=>v===true)&&reference.trajectories.length===17,"all original eleven reference predicates and seventeen cases");
 const referenceCases=reference.trajectories.map((r,i)=>{
  const item=fixture.cases[i];need(r.schema==="heptatorch.rankn-double-matmul17.actual-reference-trajectory.v1"&&eq(r.recipe,item.recipe)&&r.name===item.recipe.name&&eq(r.observations.map(o=>o.label),item.plan.complete_tensor_observation_labels)&&r.actual_Torch_tensor_operations_executed===true&&r.source_model_or_reference_bits_not_substituted_for_actual_Torch===true&&r.no_Torch_error_codes_fabricated===true,"complete actual reference recipe and every original observation");
  return{index:i,name:r.name,whole_original_trajectory_identity:identity(canon(r)),complete_tensor_observations:r.observations.length,complete_negative_events:r.negative_events,actual_Torch_tensor_operations_executed:true};
 });
 need(referenceCases.reduce((n,r)=>n+r.complete_tensor_observations,0)===331&&reference.complete_tensor_observations===331&&reference.complete_original_recipes===17&&reference.actual_semantic_reference_exceptions===17&&reference.native_wire_refusals_retained_without_Torch_translation===1,"complete actual reference populations");
 const cases=[],differences=[],history=[],wire=[],byKey=new Map();let compared=0;
 need(Array.isArray(native.cases)&&native.cases.length>=1&&native.cases.length<=34,"all attempted actual native cases");
 for(let n=0;n<native.cases.length;n++){
  const embedded=native.cases[n],variant=n<17?"a":"b",i=n%17,item=fixture.cases[i],prefix="application/native/"+variant+"/"+String(i).padStart(2,"0")+"/";
  need(embedded.variant===variant&&embedded.index===i&&embedded.name===item.recipe.name,"complete fixed original attempted execution order");
  const record=await json(prefix+"report.json");need(eq(record,embedded),"full per-case original native report equals its embedded form");
  byKey.set(variant+":"+i,record);
  const frames=await lines(prefix+"frames.jsonl"),requests=outer(await bytes(prefix+"transport/requests.frames.bin"),"HTOWNR01"),responses=outer(await bytes(prefix+"transport/responses.frames.bin"),"HTOWNS01");
  need(frames.length>0&&frames.length===requests.length&&frames.length===responses.length,"all original actual frames and complete two wire files");
  for(let j=0;j<frames.length;j++){
   const f=frames[j],request=requests[j],response=responses[j];need(f.frame===j+1&&f.request_sha256===identity(request).sha256&&f.response_sha256===identity(response).sha256,"all raw original public request/response bytes");
   need(text8(request,0)==="HTORCH03"&&u64(request,16)===BigInt(request.length)&&text8(response,0)==="HTORSP03"&&u64(response,8)===3n&&u64(response,24)===BigInt(f.actual_status),"exact original request extent and actual response status");
   const count=u64(response,16),status=u64(response,24);if(status!==0n)need(count===0n&&response.length===32&&f.owner_unchanged===true,"original failure frame and recorded full Owner atomicity");
   else{need(count<=16383n,"original response count bound");let at=32;for(let k=0;k<Number(count);k++){need(at+32<=response.length&&u64(response,at+8)===0n,"full original response record");const size=u64(response,at+24);at+=32;need(size<=BigInt(response.length-at),"full original response payload");at+=Number(size);}need(at===response.length,"entire original response EOF");}
  }
  const witnesses=await lines(prefix+"owner-witnesses.jsonl"),live=await lines(prefix+"owner-live.jsonl");
  need(witnesses.length===live.length&&witnesses.every((a,j)=>["label","frame","sha256","length","pointer","pid"].every(k=>eq(a[k],live[j][k]))&&live[j].live===1),"every recorded complete Owner identity and live witness");
  if(record.status==="PASS_NATIVE_TRAJECTORY"){
   need(n+1<native.cases.length&&record.original_finish_returned===true&&record.native_executed===true&&record.exit_code===0&&record.stdout_EOF===true&&record.stderr_EOF===true&&record.cleanup_changed_success===false&&record.stderr_bytes===0&&record.stdout_after_final_complete_response_bytes===0&&record.frames===frames.length&&record.owner_observations===witnesses.length&&frames.every(f=>f.actual_status===f.expected_status),"original completed native trajectory and full finish");
   const trajectory=await json(prefix+"trajectory.json");need(eq(files.get(prefix+"trajectory.json").identity,record.trajectory_identity)&&trajectory.schema==="heptatorch.rankn-double-matmul17.native-trajectory.v1"&&eq(trajectory.recipe,item.recipe)&&eq(trajectory.source,c.complete_original_application_contract.source)&&trajectory.public_frames===item.plan.public_frames&&trajectory.owner_observations===item.plan.owner_observations&&trajectory.expected_Owner_bytes_injected===false&&trajectory.source_growth_trials_sent_as_native_requests===false,"full original native trajectory and unchanged complete fixture");
   const right=reference.trajectories[i].observations;need(eq(trajectory.observations.map(o=>o.label),right.map(o=>o.label))&&eq(right.map(o=>o.label),item.plan.complete_tensor_observation_labels),"all actual native/reference observations without selected-row filtering");
   for(let j=0;j<trajectory.observations.length;j++){const a=trajectory.observations[j].comparison,b=right[j].tensor,where={variant,index:i,name:record.name,observation_index:j,label:right[j].label};need(a&&b,"whole actual tensors");compared++;
    for(const field of FIELDS){need(Object.hasOwn(a,field)&&Object.hasOwn(b,field),"original14 field "+field);if(!eq(a[field],b[field]))differences.push({...where,field,actual:a[field],actual_reference:b[field]});}
    if((a.grad_fn!==null)!==(b.grad_fn!==null)||b.device!=="cpu")history.push({...where,actual_grad_fn:a.grad_fn,actual_reference_grad_fn:b.grad_fn,actual_reference_device:b.device});
   }
   const transport=await json(prefix+"transport/transport.json");need(transport.exit_code===0&&transport.frames===frames.length&&transport.executable_sha256===record.runtime_identity.sha256&&transport.responses_before_stdin_eof===true,"entire original successful transport record");
  }else{
   need(record.status==="FAIL_NATIVE_TRAJECTORY"&&n+1===native.cases.length&&i===15&&record.failure.type===c.original_known_failure.type&&record.failure.message===c.original_known_failure.message&&record.native_executed===true&&!files.has(prefix+"trajectory.json"),"final actual failing case preserved without fabricated successful trajectory");
   const last=frames.at(-1);need(last.label==="forward:third"&&last.actual_status===9&&last.expected_status===7&&frames.slice(0,-1).every(f=>f.actual_status===f.expected_status),"entire original failed9-versus7 frame after exact prior statuses");
   const failure=await json(prefix+"failure-custody/report.json");need(eq(failure,record.failure_only_pipe_custody)&&failure.original_exception_message===c.original_known_failure.message&&failure.original_failure_reclassified===false&&failure.cleanup_is_separate_from_original_result===true&&failure.complete_original_stdout_reconstruction_claimed===false,"whole original failure custody, including its original completeness limitations");
  }
  cases.push({index:i,variant,name:record.name,status:record.status,launch_attempted:record.launch_attempted,native_executed:record.native_executed,whole_case_report:files.get(prefix+"report.json").identity,complete_public_frames:frames.length,complete_original_Owner_identity_witnesses:witnesses.length,failure:record.failure||null});
  wire.push({index:i,variant,complete_request_file:files.get(prefix+"transport/requests.frames.bin").identity,complete_response_file:files.get(prefix+"transport/responses.frames.bin").identity,all_recorded_frames_bound_to_original_wire:true,complete_public_frames:frames.length});
 }
 const population=[];
 for(const variant of["a","b"])for(let index=0;index<17;index++){const original=byKey.get(variant+":"+index);population.push({variant,index,name:fixture.cases[index].recipe.name,status:original?original.status:"NOT_EXECUTED_AFTER_EARLIER_FAILURE",launch_attempted:original?original.launch_attempted:false});}
 const remaining=population.filter(r=>r.status==="NOT_EXECUTED_AFTER_EARLIER_FAILURE");
 need(eq(population,native.complete_original_execution_population)&&eq(remaining,native.unattempted_original_cases)&&native.completed_successful_processes===cases.filter(r=>r.status==="PASS_NATIVE_TRAJECTORY").length,"all34 original cases and exact unexecuted remainder");
 const actualCasePaths=rows.filter(r=>/^application\/native\/[ab]\/(?:0[0-9]|1[0-6])\/report\.json$/.test(r.original_path)).map(r=>r.original_path).sort();
 need(eq(actualCasePaths,cases.map(r=>"application/native/"+r.variant+"/"+String(r.index).padStart(2,"0")+"/report.json").sort()),"whole original archive case census equals all actual attempts");
 const actualSemantic=reference.trajectories.reduce((n,r)=>n+r.negative_events.filter(e=>Object.hasOwn(e,"actual_exception")).length,0);
 const nativeOnly=reference.trajectories.reduce((n,r)=>n+r.negative_events.filter(e=>e.wire_protocol_refusal_not_translated_to_Torch===true).length,0);
 need(actualSemantic===17&&nativeOnly===1,"recount every actual reference exception and original native-only boundary from full events");
 const processes=[];
 for(const[role,exitCode,timeout]of[["native",1,1800],["reference",0,300]]){
  const prefix="application/processes/"+role+"/",run=await json(prefix+"runner.json"),terminal=await json(prefix+(role==="native"?"terminal.json":"process.json"));
  need(eq(run,terminal)&&run.started===true&&run.exit_code===exitCode&&run.stdout_EOF===true&&run.stderr_EOF===true&&run.timeout_seconds===timeout,"complete original supervisory status and EOF");
  for(const channel of["stdout","stderr"]){const raw=await bytes(prefix+"runner."+channel);pin(raw,{bytes:run[channel+"_bytes"],sha256:run[channel+"_sha256"]},"entire original "+role+" "+channel);}
  processes.push({role,complete_original_process_receipt:run,whole_original_runner_report:files.get(prefix+"runner.json").identity,complete_channels_received:true});
 }
 const comparison={source:"independent read-only comparison of original complete received Tensor report values",original_fourteen_fields:FIELDS,complete_compared_tensor_pairs:compared,complete_compared_field_values:compared*14,complete_field_differences:differences,complete_graph_history_or_device_differences:history,all_completed_native_case_tensor_reports_match_original_Torch:!differences.length&&!history.length,failed_case_without_trajectory_not_compared:true,original_qualifier_executed:false};
 return{schema:"heptatorch.native17.actual-failure-reports.complete-inner-audit.v1",status:"PASS_COMPLETE_ORIGINAL_REPORT_RECEIPT_AND_FAILURE_POPULATION_AUDIT_ONLY",
  fixed_original_run:c.run_id,fixed_original_job:c.job_id,fixed_original_head:c.run_head,fixed_original_artifact:c.artifact_id,fixed_original_ZIP:c.zip,whole_original_manifest:c.known_zip_member_pins["manifest.json"],complete_original_manifest_members:59860,complete_original_manifest_payload_bytes:3040924563,
  original_application_status:app.status,original_native_status:native.status,original_reference_status:reference.status,original_case15_expected_status:7,original_observed_error:native.failure,
  complete_actual_native_cases:cases,complete_original_native_execution_population:population,complete_unattempted_original_cases:remaining,
  complete_actual_reference_cases:referenceCases,actual_reference_tensor_observations:331,actual_semantic_reference_exceptions:actualSemantic,native_only_reference_boundaries:nativeOnly,
  complete_wire_bindings:wire,complete_original_controller_receipts:processes,complete_actual_report_field_comparison:comparison,
  complete_original_file_index_identity:receipt.complete_preparation.complete_index,complete_original_files:receipt.complete_original_files,
  all_interpreted_files_bound_to_full_fixed_manifest:true,full_Owner_CAS_bytes_independently_replayed:false,whole_native_ELF_independently_received_by_host:false,all_original_private_binary_bytes_independently_received_by_host:false,
  original_application_reexecuted:false,native_executed_by_reader:false,Torch_executed_by_reader:false,archived_code_executed:false,original_qualifier_executed:false,source_model_values_substituted:false,original_failure_reclassified:false,
  native_application_PASS:false,full_pytorch_rewrite_complete:false,public_qualification:"HOLD"};
 };
}