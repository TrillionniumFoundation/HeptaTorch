function deriveGlobalReceiptAdditions(planRaw,terminalInputs,U,git,parse){
"use strict";const checks=[];function need(v,label){if(!v)throw Error("global receipt additions: "+label);checks.push(label);}
const p=parse(planRaw).value,id=x=>({bytes:x.bytes,sha256:x.sha256}),eq=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
function pin(x){need(x&&/^[0-9a-f]{40}$/.test(x.blob_sha)&&Number.isSafeInteger(x.bytes)&&x.bytes>0&&/^[0-9a-f]{64}$/.test(x.sha256),"complete immutable pin");return {blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256};}
need(p.schema==="heptatorch.main3908.original48.complete-global1071-plan.v1"&&p.complete_original_files===1071&&p.complete_known_saved_receipts===828&&p.complete_required_receipt_additions.length===243,"original fixed1071 and missing243 population");
need(terminalInputs.length===16,"all16 complete terminal metadata bodies");
const rows=new Map(),sources=[];
for(let n=0;n<16;n++){
 const s=terminalInputs[n];need(s.window===n&&eq(U.identity(s.raw),s.pin)&&git(s.raw)===s.pin.blob_sha,"entire terminal "+n);
 const t=parse(s.raw).value;
 need(t.schema==="heptatorch.main3908.fixed1071.actual-window-terminal.v1"&&t.window===n&&t.status==="PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY","original terminal scope "+n);
 need(eq(t.complete_data_plan,p.complete_fixed_data_plan)&&t.native_or_Torch_executed===false&&t.numerical_semantics_checked===false&&t.full_application_qualified===false,"same data plan and unchanged qualification "+n);
 need(Array.isArray(t.complete_finished_files)&&t.finished_whole_file_count===t.complete_finished_files.length,"complete terminal finished population "+n);
 sources.push({window:n,terminal:pin(s.pin),complete_window_result:pin(t.complete_window_result),finished_rows:t.complete_finished_files.length});
 for(const r of t.complete_finished_files){
  need(Number.isSafeInteger(r.ordinal)&&r.ordinal>=0&&r.ordinal<1086&&!rows.has(r.ordinal),"unique exact finished ordinal "+r.ordinal);
  rows.set(r.ordinal,{window:n,terminal:pin(s.pin),row:r});
 }
 if(n===13)need(t.old_execution_still_failed===true&&t.original_unknown_CREATE_still_not_retried===true&&t.complete_independent_continuation.original_unknown_receipt.blob_sha==="c9524ed3a622ea546ef6f0f1388fa8bdac17e171"&&t.complete_independent_continuation.original_unknown_CREATE_retried===false,"original window13 failure and UNKNOWN are unchanged");
}
need(rows.size===1086,"1071 original plus15 proof rows present exactly once");
const added=[],provenance=[];let bytes=0;
for(let n=0;n<1071;n++){
 const r=rows.get(n),e=p.complete_originals[n],o=e.complete_original;
 need(r&&o.ordinal===n&&r.row.ordinal===n&&r.row.kind==="original"&&r.row.path===o.path&&eq(r.row.complete_original_identity,o.complete_identity),"original whole identity/path "+n);
 const receipt=pin(r.row.complete_receipt);
 need(receipt.blob_sha!=="c9524ed3a622ea546ef6f0f1388fa8bdac17e171","no original UNKNOWN receipt reuse "+n);
 if(n<828){need(e.saved_whole_receipt&&receipt.blob_sha===e.saved_whole_receipt.blob_sha&&eq(receipt,e.saved_whole_receipt),"existing828 receipt unchanged "+n);}
 else{
  const want=p.complete_required_receipt_additions[n-828];
  need(e.saved_whole_receipt===null&&want.ordinal===n&&want.path===o.path&&eq(want.complete_original_identity,o.complete_identity),"exact required additional receipt "+n);
  added.push({ordinal:n,whole_receipt:receipt});provenance.push({ordinal:n,path:o.path,complete_original_identity:id(o.complete_identity),window:r.window,complete_terminal:r.terminal,whole_receipt:receipt});bytes+=o.complete_identity.bytes;
 }
}
for(let n=1071;n<1086;n++)need(rows.get(n).row.kind==="current-proof","proof row excluded from original suffix "+n);
need(added.length===243&&bytes===p.complete_original_bytes-p.complete_known_saved_original_bytes,"exact243 original receipt additions and total bytes");
return {schema:"heptatorch.main3908.global1071.root-receipt-additions.v1",status:"PASS_COMPLETE_TERMINAL_METADATA_DERIVATION_ONLY",
complete_plan_identity:U.identity(planRaw),complete_terminal_sources:sources,complete_added_saved_whole_receipts:added,complete_addition_provenance:provenance,
added_original_files:added.length,added_original_bytes:bytes,known828_receipts_unchanged:true,excluded_current_proof_files:15,
complete_checks:checks,check_count:checks.length,original_window13_failure_preserved:true,original_unknown_CREATE_retried:false,
original_payload_reads:0,original_archives_redecoded:0,numerical_semantics_checked:false,native_or_Torch_executed:false,actual_STARTs:0,global_qualification:"HOLD"};
}