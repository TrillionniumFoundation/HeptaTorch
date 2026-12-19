async function replayBool0CaptureFirstSourceReview(ready,U,readBlobRawString){
"use strict";
const need=(x,l)=>{if(!x)throw Error("Bool0 capture-first source replay: "+l);},same=(a,b)=>a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256;
async function read(pin){const raw=await readBlobRawString(pin.blob_sha);need(typeof raw==="string"&&same(U.identity(raw),pin),"whole immutable source "+pin.blob_sha);return raw;}
const program=await read(ready.source_reviewer),inputRaw=await read(ready.source_review_input),expectedRaw=await read(ready.source_review_result),input=JSON.parse(inputRaw);
for(const [name,pin]of [["harness",ready.complete_harness],["driver",ready.complete_executor],["recovery",ready.complete_recovery_inputs],["packet",ready.original_actual_inputs],["entry",ready.original_entry]])need(await read(pin)===input.sources[name].raw,"entire final production equals reviewer input "+name);
const result=await new Function(program+"\nreturn reviewBool0CaptureFirstRecoverySources;")()(input,U),raw=JSON.stringify(result,null,2)+"\n";
need(raw===expectedRaw&&same(U.identity(raw),ready.source_review_result),"entire source/limited-control result byte equality");
return{schema:"heptatorch.bool25.capture-first-source-root-replay.v1",status:"PASS_COMPLETE_SOURCE_AND_LIMITED_STORAGE_CONTROLS_REPLAY_ONLY",complete_result:U.identity(raw),checks:result.check_count,whole_original_entry_unchanged:true,actual_entry_or_archive_execution:false,external_IO_from_controls:false,refs_written:false};
}
