function verifySourceReceipt(input,identity,extract) {
 function need(ok,message){if(!ok)throw Error(message);}
 const run=JSON.parse(input.run_raw),jobs=JSON.parse(input.jobs_raw),artifacts=JSON.parse(input.artifacts_raw);
 need(run.id===input.expected.run&&run.head_sha===input.expected.head&&run.run_attempt===1&&run.event==="push"&&run.status==="completed"&&run.conclusion==="success","exact completed original source run");
 need(run.path===input.expected.workflow&&jobs.total_count===jobs.jobs.length&&jobs.jobs.length===input.expected.jobs,"whole exact jobs page and workflow path");
 const source=jobs.jobs.find(j=>j.id===input.expected.job);
 need(source&&source.name==="source"&&source.status==="completed"&&source.conclusion==="success"&&source.run_id===run.id&&source.head_sha===run.head_sha,"actual exact completed source job");
 need(source.steps.every(s=>s.status==="completed"&&(s.conclusion==="success"||s.conclusion==="skipped")),"no failed or incomplete original source steps");
 const stage=source.steps.find(s=>s.name===input.expected.actual_step);
 need(stage&&stage.conclusion==="success","the actual Python source step succeeded");
 const records=extract(input.whole_log,identity);
 need(records.unfiltered_complete_JSON_records===input.expected.records,"whole unfiltered JSON record population");
 need(records.records.map(x=>JSON.stringify(x)+"\n").join("")===input.records_jsonl,"exact original unfiltered raw JSONL");
 const byStatus=records.records.map(r=>({record:r,value:JSON.parse(r.raw_json)}));
 for(const expected of input.expected.statuses)need(byStatus.filter(r=>r.value?.status===expected).length===1,"one whole actual source summary "+expected);
 need(artifacts.total_count===1&&artifacts.artifacts.length===1,"complete original artifact metadata page");
 const artifact=artifacts.artifacts[0];
 need(artifact.id===input.expected.artifact&&artifact.expired===false&&artifact.workflow_run.id===run.id&&artifact.workflow_run.head_sha===run.head_sha,"actual same-run exact-source artifact metadata");
 need(typeof artifact.digest==="string"&&/^sha256:[a-f0-9]{64}$/.test(artifact.digest)&&Number.isSafeInteger(artifact.size_in_bytes)&&artifact.size_in_bytes>0,"entire official artifact identity metadata");
 const afterRun=JSON.parse(input.after_run_raw),afterJobs=JSON.parse(input.after_jobs_raw);
 need(afterRun.id===run.id&&afterRun.head_sha===run.head_sha&&afterRun.run_attempt===1&&afterRun.status==="completed"&&afterRun.conclusion==="success","after metadata same completed attempt");
 need(JSON.stringify(afterJobs.jobs.map(j=>[j.id,j.name,j.status,j.conclusion]))===JSON.stringify(jobs.jobs.map(j=>[j.id,j.name,j.status,j.conclusion])),"after full job conclusions preserved");
 const chunkRecords=byStatus.filter(r=>r.value?.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK");
 const chunkCensus={};for(const r of chunkRecords){const m=r.value.original_member;(chunkCensus[m]??=[]).push(r.value.chunk_index);}
 const qualifications={};
 if(input.expected.kind==="short") {
   const actual=byStatus.find(r=>r.value.status==="PASS_COMPLETE_ACTUAL_SHORT32_SOURCE_GATE_ONLY").value;
   need(actual.actual_python_source_gate_passed===true&&actual.activation===false&&actual.native_executed===false&&actual.public_qualification==="HOLD"&&actual.missing.length===0,"old actual short32 gate is inactive and source-only");
   const contract=JSON.parse(input.source_snapshot.files.find(x=>x.path.endsWith("/source-contract.json")).whole_source);
   need(contract.activation===false&&contract.complete_actual_discovery_lock===null,"original inactive physical contract");
   qualifications.actual_source_gate_only=true;qualifications.native_activation=false;
 } else if(input.expected.kind==="groups") {
   const actual=byStatus.find(r=>r.value.status==="PASS_COMPLETE_TYPED2877_FULL3104_GROUPS_SOURCE_ONLY").value;
   const contract=JSON.parse(input.source_snapshot.files.find(x=>x.path===input.expected.contract_path).whole_source);
   need(actual.functions===2877&&actual.units===55&&actual.native_executed===false&&actual.public_qualification==="HOLD","exact full3104 source-only target");
   need(contract.native_execution_activation.enabled===false&&contract.native_sessions===194&&contract.native_cases===3104&&contract.committed_backward_calls===24832,"all original groups retained and native still held");
   qualifications.source_target={functions:2877,units:55,source:contract.candidate,native_sessions:194,cases:3104,backwards:24832};
   qualifications.actual_source_gate_only=true;qualifications.native_activation=false;
 } else {
   const actual=byStatus.find(r=>r.value.status==="PASS_COMPLETE_FIXED_ORIGINAL_PURE_JOIN_SOURCE_ONLY").value;
   const replay=jobs.jobs.find(j=>j.name==="replay");
   const contract=JSON.parse(input.source_snapshot.files.find(x=>x.path.endsWith("/source-contract.json")).whole_source);
   need(actual.mode==="source"&&actual.actual_complete_pure_join_executed===false&&actual.native_executed===false&&actual.compiler_executed===false&&actual.actual_Torch_executed===false,"exact source-only pure receiver summary");
   need(replay&&replay.status==="completed"&&replay.conclusion==="skipped"&&replay.steps.length===0&&contract.activation.enabled===false,"old pure replay is explicitly skipped, not accepted as replay success");
   qualifications.skipped_replay_job=replay.id;qualifications.actual_complete_pure_join_executed=false;qualifications.native_activation=false;
 }
 return {
   schema:"heptatorch.complete-source-ci.official-success-receipt.v1",status:"COMPLETE_OFFICIAL_SOURCE_SUCCESS_RECEIVED",
   run:run.id,attempt:1,head:run.head_sha,workflow:run.path,job:source.id,source_step:{name:stage.name,number:stage.number,started_at:stage.started_at,completed_at:stage.completed_at,conclusion:stage.conclusion},
   official_metadata:{run:identity(input.run_raw),jobs:identity(input.jobs_raw),artifacts:identity(input.artifacts_raw),after_run:identity(input.after_run_raw),after_jobs:identity(input.after_jobs_raw),run_bytes_unchanged:input.after_run_raw===input.run_raw,jobs_bytes_unchanged:input.after_jobs_raw===input.jobs_raw},
   official_whole_job_log:identity(input.whole_log),unfiltered_raw_JSONL:identity(input.records_jsonl),unfiltered_JSON_records:records.unfiltered_complete_JSON_records,
   non_chunk_complete_original_summaries:byStatus.filter(r=>r.value?.status!=="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK").map(r=>r.record),
   encoded_chunk_record_census:chunkCensus,encoded_chunks_preserved_in_raw_log_and_JSONL:true,embedded_exported_files_decoded_by_this_receipt:false,
   official_artifact_metadata:{id:artifact.id,name:artifact.name,bytes:artifact.size_in_bytes,sha256:artifact.digest.slice(7),expired:artifact.expired,head:artifact.workflow_run.head_sha},
   artifact_ZIP_downloaded:false,artifact_TAR_downloaded:false,archive_member_bytes_independently_received:false,
   complete_executing_snapshot:identity(JSON.stringify(input.source_snapshot,null,2)+"\n"),snapshot_file_count:input.source_snapshot.files.length,
   all_actual_source_job_steps:source.steps,all_original_job_outcomes:jobs.jobs.map(j=>({id:j.id,name:j.name,status:j.status,conclusion:j.conclusion})),
   ...qualifications,new_native_application_qualification:false,complete_3104_native_qualification:false,
   receiving_agent_reexecuted_Python_or_native_or_Torch:false,original_failures_reclassified:false,public_qualification:"HOLD"
 };
}
