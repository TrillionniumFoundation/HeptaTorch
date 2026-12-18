async function replayNormal99Publication(packet, readBlobRaw) {
"use strict";
const identity=new Function(packet.complete_identity_source)().identity;
const ev=s=>new Function("return ("+s+");")();
const bindings=[];
const read=async pin=>{
  if(!pin||typeof pin.blob!=="string"||!Number.isSafeInteger(pin.bytes)||!/^[0-9a-f]{64}$/.test(pin.sha256))throw Error("invalid complete dependency pin");
  const raw=await readBlobRaw(pin.blob),actual=identity(raw);
  if(actual.bytes!==pin.bytes||actual.sha256!==pin.sha256)throw Error("whole blob mismatch "+pin.blob);
  bindings.push({...pin,complete_bytes_verified:true});
  return raw;
};
const objects={};
for(const pin of packet.dependencies)objects[pin.name]=JSON.parse(await read(pin));
const original=objects.native22.complete_production_roster.files;
const old={};
for(const name of packet.original_native22_file_names){
  const hits=original.filter(x=>x.path.endsWith("/"+name));
  if(hits.length!==1)throw Error("old native22 unique source "+name);
  const x=hits[0],pin={name:"old/"+name,blob:x.blob??x.blob_sha,bytes:x.bytes,sha256:x.sha256};
  old[name]=await read(pin);
}
const actualIndex=objects["source-actual-index"];
let whole="",cursor=0;
for(let i=0;i<actualIndex.parts.length;i++){
  const pin=actualIndex.parts[i];
  if(pin.part!==i||pin.start!==cursor||pin.end-pin.start!==pin.bytes)throw Error("source actual part order/range");
  const raw=await read(pin);whole+=raw;cursor=pin.end;
}
if(cursor!==actualIndex.whole.bytes||JSON.stringify(identity(whole))!==JSON.stringify(actualIndex.whole))throw Error("source actual whole identity");
const sourceActual=JSON.parse(whole);whole="";
const inputs={old,shared:objects["shared-image"],producer:objects["native-producer"],sourceIndex:actualIndex,
 sourceInput:objects["catstack-input"],sourcePreparation:objects["catstack-plan"],sourceActual};
const roster=JSON.parse(await read(packet.complete_roster_locator));
if(JSON.stringify(roster)!==JSON.stringify(packet.complete_roster))throw Error("whole production roster disagreement");
for(const row of roster.files){
  const name=row.path.slice(packet.namespace.length+1),raw=packet.complete_files[name];
  if(typeof raw!=="string"||JSON.stringify(identity(raw))!==JSON.stringify({bytes:row.bytes,sha256:row.sha256}))throw Error("production full identity "+row.path);
}
const expected=await read(packet.author_review_result);
const actual=ev(packet.complete_review_program)(packet,inputs,identity);
const actualRaw=JSON.stringify(actual,null,2)+"\n";
if(actualRaw!==expected)throw Error("whole author review reexecution differs");
return {status:"PASS_COMPLETE_NORMAL99_SOURCE_REPLAY_AND_FROZEN_INPUT_BINDING",
 complete_review:actual,complete_review_identity:identity(actualRaw),complete_remote_bindings:bindings,
 Python_executed:false,native_executed:false,Torch_executed:false,source_VM_reexecuted:false,qualification:"HOLD"};
}