function reviewSavedWindow0ActualLedger(input,parseJSON){
"use strict";
const t=parseJSON(input.complete_terminal_raw).value,o=parseJSON(input.complete_outer_raw).value,q=parseJSON(input.complete_IO_raw).value;
const checks=[];function need(v,s){if(!v)throw Error("saved-window0 actual ledger: "+s);checks.push(s);}
need(t.status==="PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY"&&t.window===0,"exact window0 byte-only terminal");
need(t.complete_finished_files.length===254&&t.complete_part_indexes.length===254,"all254 part indexes and whole-file receipts");
need(t.complete_finished_files.every((x,i)=>x.ordinal===i)&&t.complete_part_indexes.every((x,i)=>x.ordinal===i),"exact complete0..253 populations");
need(t.prior_whole_files_not_rehashed===43&&t.newly_finished_whole_files===211,"exact43 reused and211 new");
const inner={...o.complete_result};delete inner.complete_terminal;
need(JSON.stringify(inner)===JSON.stringify(t),"entire outer inner result equals complete terminal");
need(o.complete_result.complete_terminal.blob_sha===input.pins.terminal.blob_sha,"outer binds exact frozen terminal");
need(q.complete_continuation_reads.length===276&&q.complete_continuation_reads.every(x=>x.status==="PASS_COMPLETE_BODY"),"all276 complete reads succeeded");
const pr=q.complete_continuation_reads.filter(x=>x.label.startsWith("existing canonical raw part for file "));
need(pr.length===211&&pr.every((x,i)=>x.label==="existing canonical raw part for file "+(i+43)),"only211 saved raw part reads for43..253");
need(q.complete_continuation_reads.filter(x=>x.label.startsWith("complete prior whole-file receipt ")).length===43,"prior43 are metadata receipt reads");
const pubs=q.complete_continuation_publications,nw=pubs.filter(x=>x.label.startsWith("whole-files/")),cp=pubs.filter(x=>x.label.includes("/checkpoint-"));
need(pubs.length===219&&nw.length===211&&cp.length===8,"exact211 new receipts and8 checkpoints");
need(pubs.every(x=>x.status==="PASS_ENTIRE_REMOTE_READBACK"&&x.result.complete_remote_readback_verified===true),"every emitted receipt and checkpoint has whole remote readback");
for(let i=0;i<211;i++){const p=nw[i],f=t.complete_finished_files[i+43];need(p.label==="whole-files/"+String(i+43).padStart(4,"0")+".json"&&p.result.blob_sha===f.complete_receipt.blob_sha&&p.result.bytes===f.complete_receipt.bytes&&p.result.sha256===f.complete_receipt.sha256,"new complete receipt identity "+(i+43));}
need(cp.every((x,i)=>x.label==="window0-saved-finish/checkpoint-"+((i+1)*25)+".json"),"all8 monotone durable checkpoints");
need(t.complete_finished_files.reduce((s,x)=>s+x.complete_original_identity.bytes,0)===22355869,"whole window0 original byte census22355869");
need(t.original_inflate_calls===0&&t.original_window_restarted===false&&t.original_failure_reclassified===false&&o.window1_started===false,"original transport and failure preservation");
need(t.originalZIP_or_TAR_redecoded===false&&t.native_or_Torch_executed===false&&t.numerical_semantics_checked===false&&t.full_application_qualified===false,"byte-only scope and no source execution");
return{schema:"heptatorch.main3908.fixed1071.window0.saved-finish-complete-ledger.v1",status:"PASS_COMPLETE_ACTUAL_WINDOW0_BYTE_RECEIPTS_ONLY",actual_cell:"g2:18",checks:checks.length,complete_checks:checks,
 complete_START:input.pins.START,complete_actual_input:input.pins.actual_input,complete_wrapper:input.pins.wrapper,complete_bundle:input.pins.bundle,
 complete_terminal:input.pins.terminal,complete_outer:input.pins.outer,complete_IO:input.pins.IO,
 complete_checkpoints:cp.map(x=>({label:x.label,...x.result})),
 original_failure:t.complete_original_failed_attempt,source_publication:"b689af4b3f9059c39782e72da471812e9b9d1cab",first_failure_publication:"5d19332f36bbc7b6a8193c1098c64d0bc96ec287",
 original_parts:254,original_files:254,original_bytes:22355869,prior_whole_files_not_rehashed:43,newly_finished_whole_files:211,complete_reads:276,
 original_log_reads:0,original_inflate_calls:0,whole_231MB_aggregate:false,unknown_create_outcomes:0,original_failure_reclassified:false,window1_started:false,full1071_received:false,numerical_or_application_qualified:false};
}
