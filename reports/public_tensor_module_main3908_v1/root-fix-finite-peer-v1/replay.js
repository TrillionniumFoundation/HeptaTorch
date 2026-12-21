async function replayModule3919RootFix(I,readRaw,capture){
"use strict";
if(I.schema!=="heptatorch.module3919.finite-peer-replay-input.v1"||typeof readRaw!=="function"||typeof capture!=="function")throw Error("exact input/read/capture required");
const entries=Object.entries(I.sources),raws={},reads=new Array(entries.length);
for(let at=0;at<entries.length;at+=3){
 const group=entries.slice(at,at+3),settled=await Promise.allSettled(group.map(async([name,pin],j)=>{
  const text=await readRaw(pin,"Module3919-peer/"+name);
  if(typeof text!=="string")throw Error("whole raw string "+name);
  raws[name]=text;reads[at+j]={name,...pin};return name;
 }));
 for(const r of settled)if(r.status!=="fulfilled")throw r.reason;
}
const U=new Function(raws.identity)(),T=new Function(raws.utf8+";return createStrictUtf8;")()(),H=new Function(raws.git+";return gitBlobSha;")();
function identity(raw){const b=T.encode(raw);return {blob_sha:H(b,U),...U.identity(b)};}
for(const [name,pin]of entries){const got=identity(raws[name]);if(got.blob_sha!==pin.blob_sha||got.bytes!==pin.bytes||got.sha256!==pin.sha256)throw Error("complete source identity "+name);}
const review=new Function(raws.reviewer+";return reviewModule3919RootFix;")();
const value={status:"RETURN",complete_value:review({packet:raws.packet,native_common:raws.native_common,public_common:raws.public_common,wire:raws.wire},U,T,H)};
const raw=JSON.stringify(value,null,2)+"\n";
capture({schema:"heptatorch.module3919.peer.complete-fresh-before-equality.v1",complete_result:raw,identity:identity(raw),complete_read_roster:reads});
if(raw!==raws.expected)throw Error("complete SOURCE peer output differs; full fresh result already captured");
return {schema:"heptatorch.module3919.peer.fresh.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY",complete_read_roster:reads,whole_sources:reads.length,bytes:reads.reduce((n,r)=>n+r.bytes,0),complete_result_identity:identity(raw),complete_result:value,actual_CPython:false,actual_native:false,actual_Torch:false};
}