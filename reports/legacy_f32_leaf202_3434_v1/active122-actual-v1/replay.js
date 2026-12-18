async function replay3434Active122SameStageEvidence(packet,readBlobRawString){
const identity=new Function(packet.complete_identity_utility)().identity,same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function need(x,m){if(!x)throw Error("active122 evidence replay: "+m);}
async function receive(p){const raw=await readBlobRawString(p.blob);need(same(identity(raw),{bytes:p.bytes,sha256:p.sha256}),"complete immutable input "+p.blob);return raw;}
async function report(loc){const rawIndex=await receive(loc),index=JSON.parse(rawIndex);let raw="",at=0;for(let i=0;i<index.parts.length;i++){const p=index.parts[i];need(p.part===i&&p.start===at&&p.end===at+p.bytes&&p.bytes<=2800000,"exact complete part coverage");raw+=await receive(p);at=p.end;}need(at===index.whole.bytes&&same(identity(raw),index.whole),"complete joined report");return{rawIndex,raw};}
const p=JSON.parse(await receive(packet.frozen_execution_input));need(p.complete_tensor_capture===packet.complete_original_tensor_capture&&p.complete_original_byte_delta===packet.complete_original_byte_delta,"whole original decoder dependencies");
let code=packet.complete_original_failed_reader;
need(same(identity(code),packet.reader_derivation.original),"whole original failed8033 reader");
for(const e of packet.reader_derivation.complete_edits){
 need(same(identity(code),e.original),"whole reader stage original");const offsets=[];for(let a=0;(a=code.indexOf(e.before,a))>=0;a+=e.before.length)offsets.push(a);need(same(offsets,e.positions)&&offsets.length===e.occurrences,"all original edit positions");
 const next=code.split(e.before).join(e.after);need(same(identity(next),e.derived)&&next.split(e.after).join(e.before)===code,"whole global forward/inverse");
 let prior=next;for(let i=offsets.length-1;i>=0;i--){const at=offsets[i]+i*(e.after.length-e.before.length);need(prior.slice(at,at+e.after.length)===e.after,"whole inverse range");prior=prior.slice(0,at)+e.before+prior.slice(at+e.after.length);}need(prior===code,"whole coordinate inverse");code=next;
}
need(code===packet.complete_corrected_reader&&same(identity(code),packet.reader_derivation.derived),"whole corrected reader exact");
const base=await report(packet.base110_report_index),actual=await report(packet.actual122_report_index);
const scope=new Function("return ("+packet.complete_state_comparison_program+");")()(base.raw,actual.raw,identity);
need(JSON.stringify(scope,null,2)+"\n"===packet.complete_state_comparison_result_text,"entire58-state result equal");
const result=new Function("return ("+code+");")()({baseRaw:base.raw,actualRaw:actual.raw,actualIndexRaw:actual.rawIndex,completeTensorCaptureCode:p.complete_tensor_capture,completeOriginalByteDeltaCode:p.complete_original_byte_delta},identity);
need(JSON.stringify(result,null,2)+"\n"===packet.complete_corrected_reader_result_text,"entire corrected7311-check result equal");
return{status:"PASS_COMPLETE_ACTIVE122_58_STATES_AND_SAME_STAGE_CAPTURE_REPLAY",reader:identity(code),actual:identity(actual.raw),base:identity(base.raw),state_comparison:identity(packet.complete_state_comparison_result_text),semantic_review:identity(packet.complete_corrected_reader_result_text),checks:scope.checks+result.checks,actual_HIA_rerun:false,actual_native:false,actual_Torch:false};
}