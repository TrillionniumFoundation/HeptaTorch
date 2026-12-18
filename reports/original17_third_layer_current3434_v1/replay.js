async function replayThirdLayerCurrentSource(packet, readBlobRaw) {
"use strict";
const identity=new Function(packet.complete_identity_source)().identity;
const inputs={},bindings=[];
for(const pin of packet.dependencies){
 const raw=await readBlobRaw(pin.blob),got=identity(raw);
 if(got.bytes!==pin.bytes||got.sha256!==pin.sha256)throw Error("whole third-layer audit input mismatch: "+pin.name);
 bindings.push({name:pin.name,blob:pin.blob,...got,complete_bytes_bound:true});
 inputs[pin.name]=pin.json?JSON.parse(raw):raw;
}
inputs.units=[];
for(const pin of packet.current_unit_sources){
 const content=await readBlobRaw(pin.blob),got=identity(content);
 if(got.bytes!==pin.bytes||got.sha256!==pin.sha256)throw Error("whole immutable current unit mismatch: "+pin.name);
 inputs.units.push({...pin,content});bindings.push({name:pin.name,blob:pin.blob,...got,complete_bytes_bound:true});
}
const report=new Function("return ("+packet.complete_review_program+");")()(inputs,identity);
const raw=JSON.stringify(report,null,2)+"\n";
if(raw!==JSON.stringify(packet.complete_author_report,null,2)+"\n"
 ||JSON.stringify(identity(raw))!==JSON.stringify({bytes:packet.author_report.bytes,sha256:packet.author_report.sha256}))
 throw Error("complete independent third-layer audit report differs");
return {status:"PASS_COMPLETE_THIRD_LAYER_SOURCE_PROVENANCE_REPLAY",
 complete_report:report,complete_report_identity:identity(raw),complete_remote_bindings:bindings,
 HIA_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}