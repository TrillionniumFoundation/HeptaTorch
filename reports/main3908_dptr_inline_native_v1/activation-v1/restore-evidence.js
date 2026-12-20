async function restoreCompleteDptrActivationReplay(ready,readBlobRaw){
"use strict";
const U=new Function(ready.complete_identity_source)(),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),need=(v,m)=>{if(!v)throw Error("dptr activation evidence restore: "+m);};
async function read(p){const raw=await readBlobRaw(p.blob||p.blob_sha);need(typeof raw==="string"&&same(U.identity(raw),{bytes:p.bytes,sha256:p.sha256}),"whole immutable input");return raw;}
const manifest=JSON.parse(await read(ready.activation_result)),pieces=[];let offset=0;
need(manifest.schema==="heptatorch.main3908.dptr-inline.complete-activation-result-parts.v1"&&manifest.complete_parts.length===13&&same(manifest.whole,ready.expected_activation),"exact full activation storage");
for(const [i,p]of manifest.complete_parts.entries()){need(p.index===i&&p.byte_offset===offset&&p.end_exclusive-p.byte_offset===p.bytes&&p.bytes<=800000&&p.whole_readback===true,"contiguous bounded whole part");pieces.push(await read(p));offset=p.end_exclusive;}
const activationRaw=pieces.join("");need(offset===manifest.whole.bytes&&same(U.identity(activationRaw),manifest.whole),"all original activation bytes and SHA");
const reviewRaw=await read(ready.independent_review);need(same(U.identity(reviewRaw),ready.expected_review),"exact full independent reviewer output");
const representation=JSON.parse(await read(ready.fresh_replay)),envelope=representation.complete_envelope_with_null_nested_outputs;
need(representation.schema==="heptatorch.main3908.dptr-inline.activation-fresh-replay-lossless-storage.v1"&&envelope.complete_activation===null&&envelope.complete_review===null,"explicit two nested complete-output references");
need(envelope.actual_receipt_publication===ready.actual_receipt_publication&&same(representation.complete_nested_outputs.complete_activation.whole,manifest.whole)&&representation.complete_nested_outputs.complete_review.blob===ready.independent_review.blob,"same exact evidence and real publication");
envelope.complete_activation=JSON.parse(activationRaw);envelope.complete_review=JSON.parse(reviewRaw);
const raw=JSON.stringify(envelope,null,2)+"\n";need(same(U.identity(raw),representation.whole_original_replay),"entire original fresh replay reconstructed with key order preserved");
return{raw,identity:U.identity(raw),complete_activation:envelope.complete_activation,complete_review:envelope.complete_review,complete_envelope:envelope,all_original_bytes_preserved:true,native_executed:false,refs_modified:false};
}