async function replayCompleteStreamedLinkerFailure(packet,readBlobRawString){
  "use strict";
  const U=new Function(packet.complete_codec_packet.identity.source)();
  const codec=new Function(packet.complete_codec_packet.codec.source)();
  const parseJSON=new Function(packet.complete_strict_JSON_parser)();
  const streamSHA=new Function("return ("+packet.complete_streaming_SHA256+");")()();
  const utf8=new Function("return ("+packet.complete_strict_UTF8+");")()();
  const transportFactory=new Function("return ("+packet.complete_original_transport_factory+");")();
  const receiver=new Function("return ("+packet.complete_receiver+");")()(U,codec,parseJSON,streamSHA,utf8,transportFactory);
  async function read(pin){
    const raw=await readBlobRawString(pin.blob_sha),actual=U.identity(raw);
    if(actual.bytes!==pin.bytes||actual.sha256!==pin.sha256)throw Error("complete immutable input "+pin.blob_sha);
    return raw;
  }
  const official={};
  for(const p of packet.complete_official_capture.complete_raw_inputs)official[p.name]=await read(p);
  const prepared=receiver.prepare(official),ordered=[],rawReports=new Map();
  const reportMap=new Map(packet.complete_report_roster.files.map(f=>[f.path.split("/original/")[1],f]));
  for(const file of prepared.plan.complete_files){
    const got=receiver.decodeFile(prepared,file),pin=reportMap.get(file.path);
    if(!pin)throw Error("whole original report absent from fixed roster");
    const original=await read(pin);
    if(got.raw!==original)throw Error("complete decoded original report differs "+file.path);
    rawReports.set(file.path,original);
    ordered.push({...got.proof,origin:{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}});
  }
  const received=receiver.finish(prepared,ordered);
  const receivedRaw=JSON.stringify(received,null,2)+"\n";
  if(receivedRaw!==packet.complete_expected_transport_raw)throw Error("entire original transport receipt replay mismatch");
  const semantic=new Function("return ("+packet.complete_semantic_reader+");")();
  const reviewed=await semantic({...packet.complete_semantic_source_inputs,roster:packet.complete_report_roster},U.identity,parseJSON,
    async pin=>{const key=pin.path.split("/original/")[1];if(!rawReports.has(key))throw Error("missing whole original report "+key);return rawReports.get(key);});
  const reviewedRaw=JSON.stringify(reviewed,null,2)+"\n";
  if(reviewedRaw!==packet.complete_expected_semantic_raw)throw Error("entire failure semantic review replay mismatch");
  return{status:"PASS_COMPLETE_FAILURE_TRANSPORT_AND_SEMANTIC_REPLAY",original_workflow_failure_preserved:true,
    complete_transport:received,complete_semantic_review:reviewed,transport_raw_identity:U.identity(receivedRaw),
    semantic_raw_identity:U.identity(reviewedRaw),actual_native_reexecuted:false,original_ZIP_downloaded:false};
}