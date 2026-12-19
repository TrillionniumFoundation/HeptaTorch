async function replayWide3870ApplicationPeer(packet,readBlobRaw){
if(packet.schema!=="heptatorch.wide3870.application-independent-interface-peer.capsule.v1"||typeof readBlobRaw!=="function")throw new Error("exact full peer capsule and immutable raw loader required");
const U=new Function(packet.complete_identity_source)();
function check(raw,p,label){const got=U.identity(raw);if(got.bytes!==p.bytes||got.sha256!==p.sha256)throw new Error("whole identity mismatch: "+label);}
check(packet.complete_identity_source,packet.complete_identity_source_identity,"identity source");
check(packet.complete_program,packet.complete_program_origin,"independent reviewer");
check(packet.complete_expected_result,packet.complete_expected_result_origin,"entire expected result");
const raw=await readBlobRaw(packet.complete_input_origin.blob_sha);
if(typeof raw!=="string")throw new Error("entire original UTF8 input required");
check(raw,packet.complete_input_origin,"complete fixed input");
const result=new Function("return ("+packet.complete_program+");")()(JSON.parse(raw),U);
const actual=JSON.stringify(result,null,2)+"\n";
if(actual!==packet.complete_expected_result)throw new Error("entire independent finite-source result not reproduced byte for byte");
return result;
}