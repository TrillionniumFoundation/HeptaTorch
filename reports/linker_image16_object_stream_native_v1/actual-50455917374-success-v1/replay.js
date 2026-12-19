async function replayCompleteStreamedLinkerSuccess(packet,readBlobRawString){
"use strict";
const U=new Function(packet.complete_codec_packet.identity.source)();
const codec=new Function(packet.complete_codec_packet.codec.source)();
const parseJSON=new Function(packet.complete_strict_JSON_parser)();
const streamSHA=new Function("return ("+packet.complete_streaming_SHA256+");")()();
const utf8=new Function("return ("+packet.complete_strict_UTF8+");")()();
const transportFactory=new Function("return ("+packet.complete_original_transport_factory+");")();
const receiver=new Function("return ("+packet.complete_receiver+");")()(U,codec,parseJSON,streamSHA,utf8,transportFactory);
async function read(pin){const raw=await readBlobRawString(pin.blob_sha),actual=U.identity(raw);if(actual.bytes!==pin.bytes||actual.sha256!==pin.sha256)throw Error("whole immutable source "+pin.blob_sha);return raw;}
const official={};for(const pin of packet.complete_official_capture.complete_raw_inputs)official[pin.name]=await read(pin);
const prepared=receiver.prepare(official),ordered=[],rawReports=new Map();
const reportMap=new Map(packet.complete_report_roster.files.map(f=>[f.path,f]));
for(const file of prepared.plan.complete_files){
 const got=receiver.decodeFile(prepared,file),pin=reportMap.get(file.path);
 if(!pin)throw Error("complete original report missing from immutable roster");
 const original=await read(pin);if(got.raw!==original)throw Error("decoded full report bytes differ "+file.path);
 rawReports.set(file.path,original);
 ordered.push({...got.proof,origin:{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}});
}
const received=receiver.finish(prepared,ordered),receivedRaw=JSON.stringify(received,null,2)+"\n";
if(receivedRaw!==await read(packet.expected_complete_transport))throw Error("whole transport receipt mismatch");
const semantic=new Function("return ("+packet.complete_semantic_reader+");")();
const helper=new Function("return ("+packet.complete_actual_data_helpers+");")();
const reviewed=await semantic(packet.complete_semantic_source_inputs,U.identity,parseJSON,
 async f=>{if(!rawReports.has(f.path))throw Error("full semantic source missing "+f.path);return rawReports.get(f.path);},helper);
const reviewedRaw=JSON.stringify(reviewed,null,2)+"\n";
if(reviewedRaw!==await read(packet.expected_complete_semantic))throw Error("entire10417 semantic result mismatch");
const evidence={};
for(const name of ["run","jobs","artifacts"]){
 const origin=packet.complete_official_capture.complete_raw_inputs.find(x=>x.name===name);
 evidence[name]={raw:official[name],origin};
}
for(const[name,path]of [["source","source/result.json"],["comparison","cold-comparison.json"],["behavior","behavior/result.json"]])
 evidence[name]={raw:rawReports.get(path),origin:reportMap.get(path)};
evidence.whole_log={raw:official.log,origin:packet.complete_official_capture.complete_raw_inputs.find(x=>x.name==="log")};
evidence.complete_transport_receipt={raw:receivedRaw,origin:packet.expected_complete_transport};
const objectReports={};for(const name of Object.keys(JSON.parse(rawReports.get("behavior/result.json")).objects)){
 const path="behavior/"+name+".object.json";objectReports[name]={raw:rawReports.get(path),origin:reportMap.get(path)};
}
const qualify=new Function("return ("+packet.complete_qualification_generator+");")();
const deriveBuilder=new Function("return ("+packet.complete_builder_activation_generator+");")();
const edit=new Function("return ("+packet.complete_whole_edit_helper+");")();
const qualified=qualify({evidence,object_reports:objectReports},reviewed,U.identity,deriveBuilder,packet.complete_original_builder_recovery,edit);
const qualifiedRaw=JSON.stringify(qualified,null,2)+"\n";
if(qualifiedRaw!==await read(packet.expected_complete_qualification_and_builder))throw Error("whole actual qualification and eight-edit builder mismatch");
return{schema:"heptatorch.streamed-linker.successful-entire-replay.v1",
 status:"PASS_COMPLETE_ACTUAL_SUCCESS_TRANSPORT_SEMANTICS_AND_BUILDER",
 complete_original_reports:rawReports.size,complete_original_raw_bytes:[...rawReports.values()].reduce((n,x)=>n+U.identity(x).bytes,0),
 complete_transport:received,complete_semantic:reviewed,complete_qualification_and_builder:qualified,
 transport_raw_identity:U.identity(receivedRaw),semantic_raw_identity:U.identity(reviewedRaw),
 qualification_raw_identity:U.identity(qualifiedRaw),
 actual_linker_native:qualified.actual_native,derived_builder_source:qualified.derived_builder_source,
 original_native_reexecuted:false,original_ZIP_or_binary_downloaded:false,
 current_main3777_native_executed:false,workflow_generated_or_dispatched:false};
}
