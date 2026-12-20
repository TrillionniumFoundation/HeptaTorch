async function replayTensor3908ReceiptZIPWindowsReady(ready,readRaw){
"use strict";
const U=new Function(ready.complete_identity_source)(),git=new Function("return ("+ready.complete_git_blob_identity_source+");")(),reads=[],checks=[];
function need(v,s){if(!v)throw Error("Tensor3908 windows complete replay: "+s);checks.push(s);}
async function get(label,pin){
 const raw=await readRaw(pin);need(typeof raw==="string"&&U.identity(raw).bytes===pin.bytes&&U.digest(raw)===pin.sha256&&git(raw,U)===pin.blob_sha,"whole exact source "+label);
 reads.push({ordinal:reads.length,label,...pin});return raw;
}
const inputRaw=await get("complete assembly input",ready.complete_input),input=JSON.parse(inputRaw);
const generatorRaw=await get("complete generator",ready.complete_generator);
const generated=new Function("return ("+generatorRaw+");")()(input,U),generatedRaw=JSON.stringify(generated,null,2)+"\n";
need(generatedRaw===await get("complete expected derivation",ready.complete_expected_derivation),"entire source generation and exact inverse record equal");
const reviewRaw=await get("independent source reviewer",ready.complete_reviewer);
const review=new Function("return ("+reviewRaw+");")()(input,generated,U),wholeReview=JSON.stringify(review,null,2)+"\n";
need(wholeReview===await get("complete expected interface review",ready.complete_expected_review),"entire original API and window source review equal");
const roster=JSON.parse(await get("complete production roster",ready.complete_production_roster));
need(roster.files===18&&roster.complete_files.length===18&&new Set(roster.complete_files.map(r=>r.path)).size===18,"all18 complete production paths");
const rows=new Map(generated.complete_output_files.map(r=>[r.path,r]));
for(const row of roster.complete_files){
 const raw=await get("production "+row.path,row),expected=rows.get(row.path);
 need(expected&&expected.complete_raw===raw&&JSON.stringify(U.identity(raw))===JSON.stringify(expected.identity),"whole generated production equality "+row.path);
}
need(generated.checks===87&&review.checks===310&&generated.complete_workflow_edits.length===15,"fixed complete source review populations");
need(generated.actual_Python_executed===false&&review.actual_CPython_controls_executed_here===false,"source-only boundary remains literal");
return{schema:"heptatorch.public.tensor3908.receipt-windows.whole-fresh-source-replay.v1",status:"PASS_COMPLETE_SOURCE_ONLY_ACTUAL_RECEIPT_PENDING",checks:checks.length,complete_checks:checks,complete_read_roster:reads,whole_derivation:U.identity(generatedRaw),complete_independent_review:review,actual_CPython_or_ZIP_executed:false,original_or_current_native_or_Torch_executed:false,original_failure_reclassified:false,refs_written:false};
}