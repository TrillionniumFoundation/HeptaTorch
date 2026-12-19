function createDtypeChildEvidenceReview(U,parseJSON,UTF8,byteHost){
 "use strict";
 const id=raw=>typeof raw==="string"?U.identity(raw):{bytes:raw.length,sha256:U.digest(raw)};
 function need(v,m){if(!v)throw Error("dtype child evidence: "+m);}
 function same(a,b,m){need(a.bytes===b.bytes&&a.sha256===b.sha256,m);}
 function eq(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&eq(a[k],b[k]));}
 function parse(raw,m){const p=parseJSON(raw);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected&&p.stats.all_unsafe_numeric_lexemes_preserved,m);return p.value;}
 function pyZero(v){return v===0||v===false;}
 async function review(args){
 const c=byteHost.loadContract(args.contractRaw),transport=args.transport,readStored=args.readStoredPart;need(transport.schema==="heptatorch.public.dtype-child-host.complete-byte-transport.v1"&&transport.status==="COMPLETE_EXPORTED_ORIGINAL_BYTES_RECEIVED","complete strict byte receipt before semantics");
 const files=new Map(transport.complete_files.map(f=>[f.path,f])),whole={};
 async function raw(path,max=64*1048576){const b=await byteHost.readWholeFile(transport,path,readStored,max);return b;}
 async function object(path,max=64*1048576){const b=await raw(path,max),s=UTF8.decode(b);same(id(s),id(b),"complete UTF8 roundtrip "+path);whole[path]={identity:id(s),raw:s,value:parse(s,"complete lossless JSON "+path)};return whole[path].value;}
 const ctx=await object("workflow-context.json"),p=args.profile;
 need(p&&p.schema==="heptatorch.public.dtype-child-host.actual-profile.v1"&&p.enabled===true&&Number.isSafeInteger(p.run_id)&&p.run_id>0&&Number.isSafeInteger(p.job_id)&&p.job_id>0&&Number.isSafeInteger(p.workflow_id)&&p.workflow_id>0&&/^[0-9a-f]{40}$/.test(p.head)&&p.attempt===1,"source-owned activated actual receiving profile");
 need(p.workflow_path===".github/workflows/hia-public-dtype-child-failure-receive.yml","fixed receiver workflow path");
 const current={run:parse(args.officialRunRaw,"whole actual run"),jobs:parse(args.officialJobsRaw,"whole actual jobs"),artifacts:parse(args.officialArtifactsRaw,"whole actual artifacts")},r=current.run;
 need(r.id===p.run_id&&r.head_sha===p.head&&r.run_attempt===1&&r.workflow_id===p.workflow_id&&r.path===p.workflow_path&&r.event==="push"&&r.status==="completed"&&r.conclusion==="success"&&r.repository.full_name==="TrillionniumFoundation/HeptaTorch"&&r.head_branch==="hia/continuation-20261215","actual receiving run complete success and exact repository/branch are necessary");
 need(current.jobs.total_count===1&&current.jobs.jobs.length===1,"one complete current receiving job");const job=current.jobs.jobs[0];
 need(job.id===p.job_id&&job.run_id===p.run_id&&job.head_sha===p.head&&job.run_attempt===1&&job.status==="completed"&&job.conclusion==="success","exact current receiving job");
 need(Array.isArray(job.steps)&&job.steps.every(s=>s.status==="completed"&&["success","skipped"].includes(s.conclusion)),"complete original job step population received");
 for(const name of p.workflow_step_names){const rows=job.steps.filter(s=>s.name===name);need(rows.length===1&&rows[0].conclusion==="success","actual required workflow step "+name);}
 need(current.artifacts.total_count===current.artifacts.artifacts.length&&current.artifacts.artifacts.length===1,"whole current artifact list");const artifact=current.artifacts.artifacts[0];
 need(artifact.name==="hia-public-dtype-child-failure-"+p.run_id+"-1"&&artifact.workflow_run.id===p.run_id&&artifact.workflow_run.head_sha===p.head&&artifact.expired===false&&Number.isSafeInteger(artifact.size_in_bytes)&&artifact.size_in_bytes>0&&/^sha256:[0-9a-f]{64}$/.test(artifact.digest),"complete current artifact identity");
 const env=ctx.current_receiver_environment;
 need(env.GITHUB_REPOSITORY==="TrillionniumFoundation/HeptaTorch"&&env.GITHUB_RUN_ID===String(p.run_id)&&env.GITHUB_RUN_ATTEMPT==="1"&&env.GITHUB_SHA===p.head&&env.GITHUB_JOB==="receive-original-failure"&&env.GITHUB_WORKFLOW_REF==="TrillionniumFoundation/HeptaTorch/"+p.workflow_path+"@refs/heads/hia/continuation-20261215","actual source context matches official receiving attempt");
 need(eq(ctx.original_run,c.original)&&ctx.source_only_context_is_not_original_process_custody===true,"receiver context cannot masquerade as original child custody");
 const lock=parse(args.sourceLockRaw,"whole frozen source lock");
 same(id(args.sourceLockRaw),{bytes:3292,sha256:"e091fa4c4fdc1cd16bfb5ae075b926f5a5ddfdcd592424d66c84146c177349e0"},"fixed complete receiver lock");
 const source=await object("source.json"),after=await object("source-after.json");
 need(source.status==="PASS_COMPLETE_FIXED_RECOVERY_SOURCE_ONLY"&&source.schema==="heptatorch.public.dtype-child-failure-source-readback.v1"&&after.schema==="heptatorch.public.dtype-child-failure-source-final.v1","source report schemas");
 same(source.source_lock.identity,id(args.sourceLockRaw),"actual source lock");same(source.contract.identity,id(args.contractRaw),"actual fixed contract");
 need(eq(Object.keys(source.complete_inputs).sort(),Object.keys(lock.files).sort()),"all source files exact population");
 for(const[name,pin]of Object.entries(lock.files)){same(source.complete_inputs[name].identity,pin,"whole source pin "+name);need(source.complete_inputs[name].physical.st_size===pin.bytes,"whole source physical extent");}
 need(eq(source.complete_inputs,after.complete_inputs)&&after.entire_original_source_readback_equal===true&&after.original_native_sources_changed===false,"all physical/source rows before after unchanged");same(after.source_lock,id(args.sourceLockRaw),"final lock");
 for(const key of ["archived_code_executed","compiler_executed","native_executed","Torch_executed"])need(source[key]===false,"receiver source scope "+key);
 const before={},later={};for(const label of ["before","after"]){const target=label==="before"?before:later;for(const kind of ["run","jobs","artifacts","binding"])target[kind]=await object(label+"-"+kind+".json");}
 need(eq(before.binding,later.binding),"complete original official bindings unchanged");
 const fixedRun=parse(args.originalRunRaw,"complete frozen original run"),fixedJobs=parse(args.originalJobsRaw,"complete frozen original jobs"),fixedArtifacts=parse(args.originalArtifactsRaw,"complete frozen original artifact");
 const runFields=["id","head_sha","run_attempt","workflow_id","path","event","status","conclusion"];
 for(const target of [before,later]){
  for(const k of runFields)need(eq(target.run[k],fixedRun[k]),"original official run field "+k);
  need(target.jobs.total_count===1&&target.jobs.jobs.length===1&&eq(target.jobs.jobs[0],fixedJobs.jobs[0]),"entire original failed job");
  need(target.artifacts.total_count===1&&target.artifacts.artifacts.length===1&&eq(target.artifacts.artifacts[0],fixedArtifacts.artifacts[0]),"entire original failed artifact");
 }
 need(fixedRun.id===50498801739&&fixedRun.conclusion==="failure"&&fixedRun.head_sha===c.original.head&&fixedJobs.jobs[0].steps.filter(s=>s.conclusion==="failure").length===1&&fixedJobs.jobs[0].steps.find(s=>s.conclusion==="failure").number===28,"the original sole step28 failure remains");
 const archive=await object("archive-readback.json"),result=await object("result.json"),diag=await object("diagnostic.json");
 need(archive.status==="PASS_COMPLETE_ORIGINAL_ARCHIVE_AND_SELECTED_BYTES_ONLY"&&archive.complete_manifest_members===43838&&archive.complete_regular_payload_bytes===3844681746&&eq(archive.original_run,c.original),"whole archive report claims fixed original census");
 same(archive.original_ZIP,c.zip,"original whole ZIP identity");need(archive.complete_TAR.sha256===c.tar_sha256,"original whole TAR SHA");
 need(archive.all_regular_original_members_hashed_through_EOF===true&&archive.links_and_metadata_verified_without_following===true&&archive.all_selected_files_independently_rehashed===true,"all complete original archive verification claims retained");
 const selected=archive.selected_original_members;
 need(Array.isArray(selected)&&new Set(selected).size===selected.length&&eq(selected.slice().sort(),Object.keys(archive.complete_selected_files).sort()),"entire selected path array not substituted by count");
 const selectedFiles=transport.complete_files.filter(f=>f.path.startsWith("selected/"));
 need(eq(selectedFiles.map(f=>f.path.slice(9)).sort(),selected.slice().sort()),"all selected archive members actually received by host");
 let selectedBytes=0;for(const name of selected){const f=files.get("selected/"+name),claim=archive.complete_selected_files[name];need(f&&f.complete_identity.bytes<=c.limits.maximum_selected_member_bytes,"each selected complete byte file");same(f.complete_identity,claim.original_identity,"actual selected original identity "+name);need(claim.original_manifest_row.path===name&&claim.original_manifest_row.kind==="file","entire original selected manifest row");same({bytes:claim.original_manifest_row.size,sha256:claim.original_manifest_row.sha256},f.complete_identity,"manifest row exact whole selected hash");selectedBytes+=f.complete_identity.bytes;}
 need(selectedBytes<=64*1048576,"original total selected bound");
 same(files.get("original-manifest.json").complete_identity,archive.original_manifest,"whole original manifest bytes received");same(files.get("original-SHA256SUMS").complete_identity,archive.original_checksums,"whole original checksum bytes received");
 for(const[name,pin]of Object.entries(c.source_pins))same(files.get("selected/"+name)?.complete_identity||{},pin,"archived complete fixed source "+name);
 need(eq(Object.keys(archive.complete_original_workflow_source_pins).sort(),Object.keys(c.complete_original_workflow_source_SHA256_inputs).sort()),"all165 original workflow input claims");for(const[name,sha]of Object.entries(c.complete_original_workflow_source_SHA256_inputs))need(archive.complete_original_workflow_source_pins[name].sha256===sha,"original workflow claimed SHA "+name);
 const appPath="selected/"+c.frontend_prefix+"application/report.json",app=await object(appPath);
 need(app.schema==="heptatorch.public.dtype-complete-execution.v1"&&app.status==="FAIL_INCOMPLETE_PUBLIC_DTYPE_EXECUTION"&&app.expected_processes===6&&app.full_frontend_qualified===false,"whole original incomplete application unchanged");
 need(Array.isArray(app.records)&&app.records.length<=6&&diag.complete_process_records.length===app.records.length&&diag.original_actual_processes_started===app.actual_processes_started,"complete finite original started records");
 need(eq(diag.complete_original_traceback,app.traceback)&&diag.complete_original_status===app.status,"full original traceback retained");
 same(diag.application_report,files.get(appPath).complete_identity,"complete application identity");
 const observations=[];
 for(let ordinal=0;ordinal<app.records.length;ordinal++){
 const record=app.records[ordinal],d=diag.complete_process_records[ordinal],prefix="selected/"+c.frontend_prefix+"application/"+record.cold+"/"+record.kind+"-process/";
 need(record.cold===c.process_colds[Math.floor(ordinal/3)]&&record.kind===c.process_kinds[ordinal%3]&&d.ordinal===ordinal&&eq(d.complete_original_record,record),"ordered entire original process record");
 const byteFiles={},facts={};for(const name of c.process_members){const path=prefix+name,f=files.get(path),claim=d.complete_process_files[name];need(claim&&claim.original_member===path.slice(9)&&claim.present===!!f,"missing original process file preserved "+name);if(f){same(claim.identity,f.complete_identity,"entire original process file "+name);byteFiles[name]=await raw(path,16*1048576);facts[name]={present:true,path,identity:f.complete_identity};}else facts[name]={present:false,path};}
 const actual=record.actual,cleanup=actual&&actual.cleanup,isObject=x=>!!x&&typeof x==="object"&&!Array.isArray(x);
 const clauses={status_is_OWNED_PROCESS_COMPLETED:isObject(actual)&&actual.status==="OWNED_PROCESS_COMPLETED",returncode_type_is_exact_int:isObject(actual)&&Number.isSafeInteger(actual.returncode),returncode_equals_zero:isObject(actual)&&pyZero(actual.returncode),cleanup_complete_is_True:isObject(cleanup)&&cleanup.complete===true,exit_observed_before_deadline_is_True:isObject(actual)&&actual.exit_observed_before_deadline===true,supervisor_returncode_equals_zero:isObject(actual)&&pyZero(actual.supervisor_returncode)};
 need(eq(clauses,d.original_completed_owner_first_need_clauses)&&Object.values(clauses).every(Boolean)===d.original_completed_owner_first_need_would_accept,"all six original completed_owner clauses independently recomputed");
 need(eq(c.process_members.filter(n=>!facts[n].present),d.absent_original_process_files),"complete missing population");
 const texts={};for(const name of ["owner.json","owner.json.request.json","owner.json.stdout.log","owner.json.stderr.log","stdout.raw","stderr.raw"]){if(!byteFiles[name])continue;try{const text=UTF8.decode(byteFiles[name]);same(id(text),facts[name].identity,"exact process UTF8 bytes "+name);texts[name]={valid_UTF8:true,complete_text:text};}catch(error){texts[name]={valid_UTF8:false,complete_identity:facts[name].identity,decode_error:String(error)};}}
 observations.push({ordinal,record,complete_original_process_file_facts:facts,complete_texts_when_exact_UTF8:texts,original_completed_owner_first_need_clauses:clauses,original_completed_owner_first_need_would_accept:Object.values(clauses).every(Boolean),source_claimed_subsequent_observations:d.subsequent_original_identity_and_input_observations});
 }
 need(result.status==="COMPLETE_ORIGINAL_BYTES_READY_FOR_BOUNDED_EXPORT"&&result.complete_official_before_after_equal===true&&result.complete_source_before_after_equal===true&&result.original_application_status===app.status&&eq(result.selected_original_members,selected),"complete receiver result bound to all original evidence");
 same(result.complete_diagnostic,files.get("diagnostic.json").complete_identity,"whole diagnostic result");same(result.complete_archive_report,files.get("archive-readback.json").complete_identity,"whole archive result");
 for(const value of [archive,result,diag])need(value.original_failure_reclassified===false,"no original failure reclassification");
 return {schema:"heptatorch.public.dtype-child-host.complete-evidence-review.v1",status:"PASS_COMPLETE_ORIGINAL_FAILED_PROCESS_EVIDENCE_ONLY",official_receiver:{profile:p,run_identity:id(args.officialRunRaw),jobs_identity:id(args.officialJobsRaw),artifacts_identity:id(args.officialArtifactsRaw),whole_artifact:artifact},complete_original_failed_run:c.original,source_identity:id(args.contractRaw),complete_received_metadata:whole,complete_process_observations:observations,actual_original_bytes_received:true,original_owner_predicate_changed:false,actual_child_diagnosis_is_recorded_without_reexecution:true,host_independent_ZIP_or_TAR_payload_decode:false,full_original_manifest_member_table_independently_replayed_by_this_review:false,all165_workflow_source_claims_received_but_nonselected_bodies_not_host_rehashed:true,archived_code_executed:false,Python_executed:false,native_reexecuted:false,Torch_reexecuted:false,public_dtype_qualified:false,original_failure_reclassified:false};
 }
 return Object.freeze({review});
}