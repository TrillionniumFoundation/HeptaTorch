async function replayActualStandaloneJournal(packet,readBlob){
"use strict";
if(packet.schema!=="heptatorch.public.tensor-journal.actual-replay-inputs.v1"||typeof readBlob!=="function")throw Error("whole actual replay input and blob reader required");
const identityRaw=await readBlob(packet.identity.blob_sha),U=new Function(identityRaw)();
function verify(raw,p,label){const x=U.identity(raw);if(x.bytes!==p.bytes||x.sha256!==p.sha256)throw Error("whole actual replay identity: "+label);}
verify(identityRaw,packet.identity,"identity source");
const raw=await readBlob(packet.capsule.blob_sha);verify(raw,packet.capsule,"actual capsule");
const c=JSON.parse(raw);
if(c.schema!=="heptatorch.public.tensor-journal.actual-complete-capsule.v1"||c.complete_identity_source!==identityRaw)throw Error("complete source capsule binding");
verify(c.complete_strict_JSON_source,packet.strict_JSON,"original strict JSON source");
const result=new Function("return ("+c.complete_program+");")()(c.complete_input,U,new Function(c.complete_strict_JSON_source)());
const resultRaw=JSON.stringify(result,null,2)+"\n";
verify(resultRaw,packet.expected_result,"entire actual receipt");
if(resultRaw!==c.complete_expected_result_raw||JSON.stringify(result)!==JSON.stringify(c.complete_expected_result))throw Error("entire actual original result differs");
return result;
}