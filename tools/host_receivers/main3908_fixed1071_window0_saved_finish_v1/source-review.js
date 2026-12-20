function reviewMain3908SavedFinishOnly(source,pending,U){
"use strict";
const checks=[];function need(v,n){if(!v)throw Error("saved-finish finite source: "+n);checks.push(n);}
need(pending.status==="HOLD_EXPLICIT_SAVED_PART_FINALIZATION_REQUIRED","explicit pending result");
need(pending.complete_admission.saved_parts===254&&pending.complete_admission.prior_whole_files===43&&pending.complete_admission.remaining_whole_files===211,"entire actual saved and unfinished populations");
need(pending.complete_admission.plan_checks===18443&&pending.complete_metadata_read_roster.length===64,"all complete fixed plan/source and prior receipt metadata");
need(pending.complete_admission.raw_part_reads===0&&pending.complete_admission.original_transport_function_calls===0&&pending.complete_admission.originalZIP_or_log_reads===0,"pending performs zero original byte reads or original stream decode");
need(pending.complete_metadata_read_roster.every(r=>r.status==="PASS_COMPLETE_BODY"),"every complete source and metadata returned before pending admission");
need(pending.complete_metadata_read_roster.filter(r=>r.label.startsWith("complete prior whole-file receipt ")).length===43,"all and only43 prior whole-file receipts read");
for(const phrase of [
'input.complete_host_profile.blob_sha==="b04e9a36f4f91561890eefa3a3048f249e172ebe"',
'input.complete_original_failure.blob_sha==="ac56036a5a5d6c7fa934a4b55613f16d79dd29cc"',
'failure.complete_window_result.blob_sha==="73ceac70afd937e95ae0c81e7f41c97fd8a791e2"',
'failure.error.message==="Error: fixed1071 bounded publication: entire original readback available"',
'for(let ordinal=43;ordinal<254;ordinal++)',
'Window.finalizeFile(token,ordinal',
'{decodeBase64:codec.decodeBase64},forbidden,Plan,streamSHA',
'if(!options||options.finish_existing_saved_parts!==true)',
'need(!io.load(statePrefix+"GUARD")',
'original_failure_reclassified:false',
'complete_original_failed_attempt:input.complete_original_failure',
'original_window_restarted:false',
'prior_whole_files_not_rehashed:43',
'newly_finished_whole_files:211',
'io.store(statePrefix+"LAST_UNVALIDATED_READ",{pin,label,complete_tool_response:response})',
'row.complete_tool_response=response',
'last_unvalidated_read:io.load(statePrefix+"LAST_UNVALIDATED_READ")',
'newFiles.length%25===0',
'await publication.publish(raw,"window0-saved-finish/checkpoint-',
'complete_new_finished_files:newFiles',
'original_inflate_calls:forbiddenCalls',
'full_application_qualified:false'
])need(source.includes(phrase),"exact reviewed route or preservation: "+phrase);
need(!source.includes(".receiveWindow(")&&!source.includes(".inflateZlib(")&&!source.includes(".inflateRaw("),"no original window or inflater call exists");
need(source.includes('records(){forbiddenCalls++;throw Error("original logs forbidden");}')&&source.includes('decodeChunks(){forbiddenCalls++;throw Error("original zlib streams forbidden");}'),"both original transport interfaces are throwing stubs");
need(source.indexOf('io.store(statePrefix+"LAST_UNVALIDATED_READ",{pin,label,complete_tool_response:response})')<source.indexOf('if(typeof raw!=="string")'),"entire new missing-body tool response captured before its throw");
need(source.includes('eq(r.complete_parts,e.complete_parts.map(p=>parts.get(p.ordinal)))')&&source.includes('r.whole_file_SHA_and_EOF_verified===true'),"complete prior metadata joined without rerunning prior hashes");
need(source.includes('r.member===e.member&&r.role===e.role&&eq(r.raw_identity,e.raw_identity)')&&source.includes('eq(r.complete_original_transport.compressed_identity,e.compressed_identity)'),"all saved part names, role, interval and original stream identities retained");
need(source.includes('eq(start.complete_original_failure,input.complete_original_failure)')&&source.includes('eq(start.complete_original_window_result,failure.complete_window_result)')&&source.includes('start.first_whole_file===43&&start.last_whole_file===253'),"separate complete START fixes exact failure, saved window and remaining bounds");
return{schema:"heptatorch.main3908.fixed1071.saved-finish-source-review.v1",status:"PASS_FINITE_SOURCE_AND_METADATA_ONLY",checks:checks.length,complete_checks:checks,complete_source_identity:U.identity(source),pending_result_identity:U.identity(JSON.stringify(pending,null,2)+"\n"),actual_saved_part_finalization:false,original_transport_calls:0,full_qualification:false};
}
