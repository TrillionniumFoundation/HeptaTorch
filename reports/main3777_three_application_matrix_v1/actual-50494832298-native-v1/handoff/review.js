function reviewCurrent3777MatrixNativeHandoff(input,U){
"use strict";
const assertions=[];function need(x,s){if(!x)throw Error(s);assertions.push(s);}
function canon(x){if(x===null||typeof x!=="object")return JSON.stringify(x);if(Array.isArray(x))return "["+x.map(canon).join(",")+"]";return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";}
function eq(a,b,s){need(canon(a)===canon(b),s);}
function pin(r){return {bytes:r.bytes,sha256:r.sha256};}
const R=input.complete_result,T=JSON.parse(input.complete_transport_raw),S=JSON.parse(input.complete_semantic_raw),O=input.complete_frozen_outputs,W=input.actual_host_writes,G=input.actual_host_reads;
eq(U.identity(input.complete_transport_raw),pin(R.transport),"complete original transport receipt bytes");
eq(U.identity(input.complete_semantic_raw),pin(R.semantic),"complete current semantic receipt bytes");
need(R.status==="PASS_COMPLETE_CURRENT_MATRIX_NATIVE_REPORT_RECEPTION"&&R.state.transport==="PASS"&&R.state.semantic==="PASS"&&R.state.stage==="complete","completed actual source/report reception only");
eq(R.actual,input.complete_execution_input.actual,"entire actual frozen run context");
eq([R.actual.run_id,R.actual.job_id,R.actual.attempt,R.actual.head_sha,R.actual.workflow_id],[50494832298,155805203695,1,"0f6e99e3e84aac4d6c0eb3dfcb1734cfe68cc237",460214570],"new exact current run/job/head");
eq([T.official.run_id,T.official.job_id,T.official.head_sha,T.official.workflow_id],[R.actual.run_id,R.actual.job_id,R.actual.head_sha,R.actual.workflow_id],"transport independently bound actual metadata");
eq([S.run_id,S.job_id,S.head_sha,S.attempt],[R.actual.run_id,R.actual.job_id,R.actual.head_sha,1],"semantic independently bound actual metadata");
eq([R.transport_checks,T.checks,R.semantic_checks,S.checks],[1768,1768,172594,172594],"actual complete check counters retained");
eq([T.complete_files.length,T.complete_streams,T.complete_binary_chunks,T.complete_raw_bytes,T.complete_encoded_characters],[81,87,176,8877767,1710804],"full actual transport census");
eq(T.index.identity,{bytes:94277,sha256:"f8323098047d054a12195b02f527c5c71145e4c670b81f35cb0f911f1847aeb4"},"entire actual original export plan identity");
eq(T.official_artifact,{...T.all_official_artifacts.find(a=>a.id===17313776420)},"selected native archive is one full original official record");
need(T.all_official_artifacts.length===4&&T.official_artifact.size_in_bytes===122371456&&T.official_artifact.digest==="sha256:842669f36ae95165f9a7ddd6014424aae2d3d758a3313e99c6c8fb7006e0aa7d","complete four artifact population and selected archive pin");
need(T.all_same_status_archive_records.length===2,"both same-status original archive records retained");
eq(T.all_same_status_archive_records.filter(r=>r.value.application_executed===false).map(r=>r.value),[T.complete_archive_producer_record],"exact native archive scope kept separate");
eq(T.complete_archive_producer_record.archive,{bytes:124030385,sha256:"536cbcb4e83843a0cecb1748261ec1f93c81e9ac7baab135e97261d472db2443"},"original entire native archive producer identity");
need(T.complete_archive_producer_record.complete_files===7705,"actual original native archive member count");
need(O.length===93&&W.length===93&&G.length===129,"all actual host complete reads and writes retained");
need(new Set(O.map(r=>r.path)).size===93,"unique publication output paths");
const original=O.filter(r=>r.kind==="original-report");
need(original.length===81&&original.reduce((n,r)=>n+r.bytes,0)===8877767,"exact frozen81 original raw files and byte total");
eq(original,R.complete_original_reports,"whole original report roster identical");
eq(original.map(r=>r.path.slice("complete-original/".length)),T.complete_files.map(r=>r.path),"all frozen original paths in transport order");
eq(S.complete_reports.map(r=>r.path),T.complete_files.map(r=>r.path),"all complete semantic and transport report populations equal");
const readCounts=new Map();
for(const r of G){const key=r.repository_full_name+"/"+r.blob_sha;if(!readCounts.has(key))readCounts.set(key,[]);readCounts.get(key).push(pin(r));}
for(const [i,r]of O.entries()){
 need(r.mode==="100644"&&r.encoding==="utf-8"&&r.complete_remote_readback===true,"complete exact output readback marker "+i);
 eq({path:W[i].path,blob_sha:W[i].blob_sha,...pin(W[i])},{path:r.path,blob_sha:r.blob_sha,...pin(r)},"entire actual immutable creation row "+i);
 const matches=readCounts.get("TrillionniumFoundation/HeptaTorch/"+r.blob_sha)||[];
 need(matches.some(p=>canon(p)===canon(pin(r))),"whole actual remote response identity "+i);
}
for(let i=0;i<original.length;i++){
 const r=original[i],name=r.path.slice("complete-original/".length);
 eq(pin(r),T.complete_files[i].complete_identity,"full original transport-to-Git identity "+name);
 eq(pin(r),pin(S.complete_reports[i]),"full semantic-to-Git identity "+name);
}
need(S.complete_current_source_files.length===15,"current exact controller source and workflow population");
eq(S.complete_current_source_files,input.complete_execution_input.current_source_files,"entire current source pin map");
eq(S.source,{bytes:12194906,sha256:"038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42"},"complete actual core source identity");
eq(S.Owner,{bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"},"complete current21-import Owner identity");
eq(S.native,{bytes:13737984,sha256:"8492f4f85a287332f01fa81be95cf321a75894a6e1b0df86413668edde80e0cd"},"whole current pair image identity actually verified by original two-cold checks");
eq(S.native,S.sections.cold.native,"same actual current cold image identity");
eq([S.sections.cold.runtime_native_children,S.sections.cold.separate_fresh_linker_children,S.sections.cold.objects,S.sections.cold.paired_products],[128,8,126,130],"all current native object/process/product populations");
need(S.sections.fresh_linker.fresh_native_children===8&&S.sections.run.supervisor_count===17&&S.sections.linker_binding.original_toolchain_processes===12,"separate8 fresh tools,17 supervisors and12 original bootstrap processes");
need(S.complete_actual_paired_products.length===130&&S.complete_actual_process_bindings.filter(r=>r.kind==="runtime-tool").length===128&&S.complete_actual_process_bindings.filter(r=>r.kind==="streamed-linker-tool").length===8&&S.complete_actual_process_bindings.filter(r=>r.kind==="supervisor").length===17,"complete underlying process/product arrays retained");
eq([S.sections.source.functions,S.sections.source.definitions,S.sections.source.exports,S.sections.source.imports,S.sections.source.source_calls,S.sections.source.predicted_external_calls],[3777,3805,3788,5513,42250,38026],"complete current source/ABI/module census");
need(S.sections.source.original_global_prediction_accepted===false&&S.original_global_prediction_accepted===false&&S.actual_ELF_relocation_rows_received===false&&S.source_call_prediction_is_not_an_ELF_count===true,"old cutoff and source/ELF distinction preserved");
for(const x of [S,R])need(x.qualification==="CURRENT3777_NATIVE_BUILD_ONLY","precise build-only qualification");
for(const k of ["application_complete_archives_received","application_qualification_performed","whole_artifact_received","raw_ELF_objects_received","actual_ELF_relocation_rows_received","original_failures_reclassified","native_executed_here","Python_executed_here","Torch_executed_here","HIA_VM_executed_here"])need(R[k]===false,"actual receipt unchanged boundary "+k);
need(S.application_complete_reports_received===false&&S.application_qualification_performed===false&&S.current_native_identity_verified_from_both_current_build_reports===true,"current identity verification never promotes matrix application qualification");
need(T.original_limits_unchanged===true&&R.original_limits_unchanged===true,"unchanged receiving limits");
return {schema:"heptatorch.current3777.matrix.actual-native.handoff-binding-review.v1",status:"PASS_COMPLETE_CURRENT_NATIVE_REPORT_HANDOFF_BINDINGS",checks:assertions.length,assertions,complete_actual_result:U.identity(JSON.stringify(R,null,2)+"\n"),complete_transport:U.identity(input.complete_transport_raw),complete_semantic:U.identity(input.complete_semantic_raw),output_paths:O.length,original_reports:81,original_raw_bytes:8877767,scope:"HANDOFF_BINDINGS_ONLY_AFTER_SEPARATE_ACTUAL1768_TRANSPORT_AND172594_SEMANTIC_CHECKS",new_transport_or_semantic_decode_executed:false,qualification:"CURRENT3777_NATIVE_BUILD_ONLY"};
}