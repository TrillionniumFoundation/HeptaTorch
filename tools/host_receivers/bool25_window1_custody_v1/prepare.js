async function prepareBoolWindow1HostReceiver(manifestRaw,read,U){
"use strict";
const expected={bytes:3964,sha256:"2160ed3f045dddc36185ea55a86431384e7de00c542b8a8e15bf73a56f381b7a"};
if(JSON.stringify(U.identity(manifestRaw))!==JSON.stringify(expected))throw Error("whole fixed Bool window1 host manifest");
const m=JSON.parse(manifestRaw),readbacks=[];
if(m.schema!=="heptatorch.bool25-window1-host-receiver.fixed-inputs.v1"||Object.keys(m.complete_inputs).length!==7||Object.keys(m.libraries).sort().join(",")!=="identity,json,utf8")throw Error("complete fixed host source roles");
async function get(p){if(!/^[0-9a-f]{40}$/.test(p.blob)||!Number.isSafeInteger(p.bytes)||!/^[0-9a-f]{64}$/.test(p.sha256))throw Error("whole fixed host source pin");const raw=await read(p.blob),id=U.identity(raw);if(id.bytes!==p.bytes||id.sha256!==p.sha256)throw Error("whole fixed host source readback "+p.blob);readbacks.push({blob:p.blob,bytes:p.bytes,sha256:p.sha256});return raw;}
const lib={};for(const[k,p]of Object.entries(m.libraries))lib[k]=await get(p);
const frozenIdentity=new Function(lib.identity)();if(JSON.stringify(frozenIdentity.identity(manifestRaw))!==JSON.stringify(expected))throw Error("whole original identity engine");
const J=new Function(lib.json)(),UTF8=new Function(lib.utf8+"\nreturn createStrictUtf8;")()(),inputs={};
for(const[k,p]of Object.entries(m.complete_inputs))inputs[k]=await get(p);
const source=await get(m.receiver),collections={};for(const[k,p]of Object.entries(m.complete_collections))collections[k]=await get(p);
const controlSource=await get(m.controls),controlExpected=await get(m.controls_result);
const controls=new Function(controlSource)()(U,J,UTF8,source,inputs,collections);
if(JSON.stringify(controls,null,2)+"\n"!==controlExpected)throw Error("entire complete receiver controls replay");
const reviewer=new Function(source)()(U,J,UTF8,inputs);
return Object.freeze({reviewer,source_admission:reviewer.source_admission_checks,controls,complete_input_readbacks:readbacks,complete_source_inputs:m,original_payload_reception_started:false});
}
return prepareBoolWindow1HostReceiver;
