async function replaySaved6NativeControllerPeer(fixed,readBlobRawString,identity){
"use strict";
const need=(v,m)=>{if(!v)throw Error("Saved6 native peer loader: "+m);};
async function read(pin){need(pin&&/^[0-9a-f]{40}$/.test(pin.blob_sha),"whole fixed blob locator");const raw=await readBlobRawString(pin.blob_sha),actual=typeof raw==="string"?identity(raw):null;need(actual&&actual.bytes===pin.bytes&&actual.sha256===pin.sha256,"full immutable input bytes "+pin.blob_sha);return raw;}
need(fixed.schema==="heptatorch.saved6-prefix3445.native-peer-fixed-inputs.v1"&&fixed.repository==="TrillionniumFoundation/HeptaTorch","fixed peer input schema");
need(fixed.subject.blob_sha==="726dc4eb27e89c3df6229783cbf39163607d1ec8"&&fixed.subject.bytes===5399777&&fixed.subject.sha256==="ceccf17cd0a6baa435099511c8ecf623b10fdb54997fce5e3e21ea0fe2d2e4c0","fixed complete source-only subject");
const packet=JSON.parse(await read(fixed.subject)),external={};
need(Array.isArray(fixed.external_sources)&&fixed.external_sources.length===26,"all26 external source paths");
for(const row of fixed.external_sources){need(typeof row.path==="string"&&!Object.hasOwn(external,row.path),"unique full source path");external[row.path]=await read(row);}
const reviewerRaw=await read({blob_sha:"efa0b9d016c16ffc053a33d639a730bfad206f95",bytes:22895,sha256:"9c49130ea1d4e27e74ac9199614b43fb04a25026798d216f97bf595b5b1cb6cc"});
const result=new Function("return ("+reviewerRaw+");")()(packet,external,identity);
need(result.status==="PASS_SOURCE_ONLY_NO_CONFIRMED_INTERFACE_BLOCKER"&&result.check_count===732,"complete deterministic peer outcome");
return result;
}