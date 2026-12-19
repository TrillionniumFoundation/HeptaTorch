async function replayRetained3439NativeGate(packet,readBlobRaw){
"use strict";
const identity=new Function(packet.complete_identity_utility)().identity;
const check=(raw,pin,label)=>{if(typeof raw!=="string"||JSON.stringify(identity(raw))!==JSON.stringify({bytes:pin.bytes,sha256:pin.sha256}))throw Error("whole immutable replay input "+label);return raw;};
const input=JSON.parse(JSON.stringify(packet.complete_replay_inputs));
for(const row of packet.complete_original_source_records){
 const raw=check(await readBlobRaw(row.blob),row,row.path);
 if(raw!==input.complete_original_files[row.name].content)throw Error("complete original source bytes differ "+row.name);
}
const plan=packet.complete_plan_dependency;input.complete_plan=check(await readBlobRaw(plan.blob),plan,plan.path);
for(const row of packet.complete_preparation_source_records){
 const raw=check(await readBlobRaw(row.blob),row,row.path);
 if(raw!==input[row.input_key])throw Error("complete current preparation source bytes differ "+row.path);
}
for(const row of packet.publication_roster){
 const raw=check(await readBlobRaw(row.blob),row,row.path);
 const expected=row.path===packet.workflow_path?input.complete_workflow.complete_current:input.complete_files[row.path.slice(packet.namespace.length+1)];
 if(raw!==expected)throw Error("complete actual publication bytes differ "+row.path);
}
const result=new Function("return ("+packet.complete_reviewer+");")()(input,identity),raw=JSON.stringify(result,null,2)+"\n";
if(raw!==packet.complete_review_result)throw Error("entire reproduced review result differs");
return {schema:"heptatorch.retained3439-native-source-replay-receipt.v1",status:"PASS_COMPLETE_SOURCE_ONLY_REPLAY",complete_source_review:result,reproduced_review:identity(raw),whole_original_files:packet.complete_original_source_records.length,whole_preparation_files:1+packet.complete_preparation_source_records.length,whole_production_files:packet.publication_roster.length,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
