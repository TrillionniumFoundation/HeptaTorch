function deriveMse3991TracebackProjection(U,G,input,readRaw,capture){
"use strict";
const checks=[];
function need(ok,label){checks.push({label,passed:!!ok});if(!ok)throw new Error(label);}
function id(raw){return {blob_sha:G(raw,U),...U.identity(raw)};}
function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function read(pin){const raw=readRaw(pin);need(same(id(raw),{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}),"whole exact input "+pin.blob_sha);return raw;}
const before=read(input.current_reports),ledger=JSON.parse(read(input.aux_ledger));
need(ledger.whole_forward_and_inverse===true&&ledger.actual_fresh_report_received===false&&ledger.complete_edits.length===5,"exact proposed five source edits with actual fresh still absent");
need(same(id(ledger.before.complete_utf8),{blob_sha:ledger.before.blob_sha,bytes:ledger.before.bytes,sha256:ledger.before.sha256}),"whole old3963 reader identity");
need(same(id(ledger.after.complete_utf8),{blob_sha:ledger.after.blob_sha,bytes:ledger.after.bytes,sha256:ledger.after.sha256}),"whole proposed3963 reader identity");
let auxiliary=ledger.before.complete_utf8,after=before;const applied=[];
for(const e of ledger.complete_edits){
 need(auxiliary.split(e.before).length===2,"one old3963 literal "+e.ordinal);
 need(auxiliary.indexOf(e.before)===e.offset,"old3963 sequential offset "+e.ordinal);
 auxiliary=auxiliary.slice(0,e.offset)+e.after+auxiliary.slice(e.offset+e.before.length);
 need(after.split(e.before).length===2,"one exact same3991 literal "+e.ordinal);
 const offset=after.indexOf(e.before);
 applied.push({ordinal:e.ordinal,label:e.label,offset,before:e.before,after:e.after});
 after=after.slice(0,offset)+e.after+after.slice(offset+e.before.length);
}
need(auxiliary===ledger.after.complete_utf8,"complete original five-edit proposal reproduced");
let restored=after;
for(const e of applied.slice().reverse()){need(restored.slice(e.offset,e.offset+e.after.length)===e.after,"reverse exact after "+e.ordinal);restored=restored.slice(0,e.offset)+e.before+restored.slice(e.offset+e.after.length);}
need(restored===before,"complete3991 inverse restores every original byte");
need(after.includes('PASS_COMPLETE_UNIFIED3991_PUBLIC_SOURCE_INTERFACE_ONLY'),"own3991 public identity remains");
need(!after.includes('PASS_COMPLETE_UNIFIED3963_PUBLIC_SOURCE_INTERFACE_ONLY'),"no parent public identity substituted");
need(after.includes('projected = public_tracebacks(project(value), prefix, bound)'),"all input facts are validated before traceback projection");
const value={schema:"heptatorch.mse3991.actual-public-traceback-source-successor.v1",source_only:true,actual_Python:false,actual_fresh_report_received:false,actual_pair_comparison_performed:false,upstream_proposal:input.aux_ledger,production_before:input.current_reports,production_after:{path:input.current_reports.path,...id(after)},complete_before:before,complete_after:after,ordered_edits:applied,whole_forward_and_inverse:true,all_other_reader_bytes_unchanged:true,checks};
const raw=JSON.stringify(value,null,2)+"\n";capture("complete-source-derivation",raw);return raw;
}
