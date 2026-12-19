async function replayNative3908Original85ContinuationSource(ready, readBlobRawString) {
"use strict";
const U=new Function(ready.complete_utilities.identity.raw)(),UTF8=new Function(ready.complete_utilities.utf8.raw+"\nreturn createStrictUtf8;")()(),Git=new Function("return ("+ready.complete_utilities.git_identity.raw+");")()(UTF8),reads=[];
function need(v,m){if(!v)throw Error("native3908 continuation source replay: "+m);}
for(const x of Object.values(ready.complete_utilities)){const i=U.identity(x.raw);need(i.bytes===x.pin.bytes&&i.sha256===x.pin.sha256&&Git.gitBlob(U.utf8(x.raw))===x.pin.blob_sha,"complete original utility");}
async function read(name,pin){const raw=await readBlobRawString(pin.blob_sha);need(typeof raw==="string","whole source string "+name);const i=U.identity(raw);need(i.bytes===pin.bytes&&i.sha256===pin.sha256&&Git.gitBlob(U.utf8(raw))===pin.blob_sha,"whole source identity "+name);return{name,raw,pin};}
const entries=Object.entries(ready.complete_replay_sources),settled=await Promise.allSettled(entries.map(([name,pin])=>read(name,pin))),raws={};
for(let k=0;k<settled.length;k++){const item=settled[k];if(item.status!=="fulfilled")throw item.reason;const q=item.value;raws[q.name]=q.raw;reads.push({name:q.name,...q.pin,complete_remote_readback:true});}
const parseJSON=new Function(raws["strict-json.js"])(),packet=parseJSON(raws["complete-source-input.json"]).value,J=new Function(raws["exact-json.js"]+"\nreturn createNative3908HostJSON;")()();
const review=new Function(raws["source-review.js"]+"\nreturn reviewNative3908Original85Continuation;")(),result=review(packet),resultRaw=J.write(result)+"\n";
need(resultRaw===raws["source-review-result.json"],"whole source-review result byte equality");
for(const name of ["prior-captures.js","receive-continuation.js","execute-continuation.js","fixed-inputs.json"])need(raws[name]===packet.complete_sources[name].raw,"entire independent production readback "+name);
return{schema:"heptatorch.main3908.original85-host.complete-continuation-source-replay.v1",status:"PASS_COMPLETE_FIXED_CONTINUATION_SOURCE_REPLAY_ONLY",complete_source_review:result,complete_source_result_identity:U.identity(resultRaw),complete_source_reads:reads,unique_blob_reads:new Set(reads.map(r=>r.blob_sha)).size,complete_read_bytes:reads.reduce((n,r)=>n+r.bytes,0),all_complete_production_bytes_equal:true,actual_original_receiver_invocations:0,actual_continuation_receiver_invocations:0,actual_START_created:false,actual_archive_or_stream_decode:false};
}
