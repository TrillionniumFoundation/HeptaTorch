async function replayNative3908Original85HostSource(ready, readBlobRawString) {
"use strict";
const U=new Function(ready.complete_utilities.identity.raw)();
const UTF8=new Function(ready.complete_utilities.utf8.raw+"\nreturn createStrictUtf8;")()();
const Git=new Function("return ("+ready.complete_utilities.git_identity.raw+");")()(UTF8);
const reads=[],cache=new Map();
async function read(pin,label){
 if(cache.has(pin.blob_sha)){const raw=cache.get(pin.blob_sha),p=U.identity(raw);if(p.bytes!==pin.bytes||p.sha256!==pin.sha256)throw Error("reused input identity mismatch");return raw;}
 const raw=await readBlobRawString(pin.blob_sha);if(typeof raw!=="string")throw Error("whole raw "+label);
 const p=U.identity(raw);if(p.bytes!==pin.bytes||p.sha256!==pin.sha256||Git.gitBlob(U.utf8(raw))!==pin.blob_sha)throw Error("whole original identity "+label);
 reads.push({label,...pin});cache.set(pin.blob_sha,raw);return raw;
}
for(const[name,v]of Object.entries(ready.complete_utilities)){const actual=await read(v.pin,"original utility "+name);if(actual!==v.raw)throw Error("whole inline utility");}
const input=JSON.parse(await read(ready.fixed_inputs,"fixed original host input")),programs={},producer={},official={};
for(const[name,p]of Object.entries(input.host_sources))programs[name]=await read(p,"whole host source "+name);
programs["execute-actual.js"]=await read(ready.actual_executor,"whole actual executor");
await read(input.producer_workflow,"whole original producing workflow");
for(const[name,p]of Object.entries(input.producer_sources))producer[name]=await read(p,"whole source producer "+name);
for(const name of ["run","jobs","artifacts"])official[name]=await read(input.official[name],"whole official "+name);
const reviewSource=await read(ready.source_reviewer,"complete source reviewer"),review=new Function(reviewSource+"\nreturn reviewNative3908Original85HostSource;")();
const result=await review(input,programs,producer,official,async sha=>{const p=input.logs.find(x=>x.blob_sha===sha);if(!p)throw Error("one of three exact full logs only");const raw=await read(p,"whole original window log "+p.window);cache.delete(sha);return raw;},U);
const J=new Function(programs["exact-json.js"]+"\nreturn createNative3908HostJSON;")()(),raw=J.write(result)+"\n",expected=await read(ready.source_review_result,"complete author source review");
if(raw!==expected)throw Error("whole source review result byte mismatch");
return{status:"PASS_COMPLETE_FRESH_NATIVE3908_HOST_SOURCE_REPLAY_ONLY",source_review:U.identity(raw),complete_source_review:result,complete_original_blob_reads:reads,actual_decoder_calls:0,actual_START_created:false,native_or_archive_execution:false};
}