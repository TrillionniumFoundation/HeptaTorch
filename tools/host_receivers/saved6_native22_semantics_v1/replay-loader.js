async function replaySaved6SemanticPreparedReady(ready,readGitRawString,U){
"use strict";
if(ready.schema!=="heptatorch.saved622.semantic.ready.v1"||ready.status!=="SOURCE_PREPARATION_ONLY")throw Error("exact semantic preparation ready");
const cache=new Map(),received=new Map();
async function get(pin){
 if(cache.has(pin.blob)){const text=cache.get(pin.blob);if(JSON.stringify(U.identity(text))!==JSON.stringify({bytes:pin.bytes,sha256:pin.sha256}))throw Error("conflicting complete pin");return text;}
 const text=await readGitRawString(pin.blob);if(typeof text!=="string"||JSON.stringify(U.identity(text))!==JSON.stringify({bytes:pin.bytes,sha256:pin.sha256}))throw Error("whole remote source readback "+pin.blob);
 cache.set(pin.blob,text);received.set(pin.blob,{blob:pin.blob,bytes:pin.bytes,sha256:pin.sha256});return text;
}
const roster=JSON.parse(await get(ready.roster));if(roster.namespace!==ready.namespace||roster.files.length!==20)throw Error("complete20 publication roster");
const byName={};for(const row of roster.files){if(!row.path.startsWith(ready.namespace+"/")||Object.hasOwn(byName,row.path.slice(ready.namespace.length+1)))throw Error("exact unique publication path");byName[row.path.slice(ready.namespace.length+1)]=await get(row);}
const prepare=new Function(byName["prepare.js"])(),manifest=JSON.parse(byName["fixed-inputs.json"]);
const P=await prepare(byName["fixed-inputs.json"],async blob=>{const pin=manifest.files.find(r=>r.blob===blob);if(!pin)throw Error("unexpected semantic source input");return get(pin);},U);
const review=new Function(byName["source-review.js"])(),result=await review(P),resultRaw=P.D.canonical(result)+"\n";
if(resultRaw!==byName["source-review-result.json"])throw Error("entire218 source/fixture result differs");
const required=JSON.parse(byName["required-window2.json"]);P.D.eq(required,result.complete_missing_window2,"whole765 required original file rows");
const relationships=JSON.parse(byName["complete-source-relationships.json"]);if(relationships.actual_application_received!==false||relationships.relationships.length!==10)throw Error("source-only relationship boundary");
return{schema:"heptatorch.saved622.semantic.prepared-replay.v1",status:"PASS_COMPLETE_FROZEN_SOURCE_PREPARATION_REPLAY",complete_source_review_checks:result.checks,complete_source_review_identity:U.identity(resultRaw),complete_publication_files:roster.files.map(r=>({path:r.path,blob:r.blob,bytes:r.bytes,sha256:r.sha256})),complete_received_unique_inputs:[...received.values()].sort((a,b)=>a.blob.localeCompare(b.blob)),complete_window2_required_files:required.missing_original_members.length,actual_application_received:false,actual_Owner_bytes_decoded:false,archived_code_executed:false,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
return replaySaved6SemanticPreparedReady;
