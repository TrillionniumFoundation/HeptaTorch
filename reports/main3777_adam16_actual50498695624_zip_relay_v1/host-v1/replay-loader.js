async function restoreAdam16CompleteHostSources(packet,readBlobRawString,onProgress){
"use strict";
const U=new Function(packet.complete_identity_source)();
const need=(v,m)=>{if(!v)throw Error("Adam16 complete host source restore: "+m);};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
need(typeof readBlobRawString==="function","complete immutable blob reader");
need(same(U.identity(packet.complete_identity_source),packet.identity_source),"entire original identity implementation");
const raw={};let bytes=0;
for(const [name,want]of Object.entries(packet.files)){
 const text=await readBlobRawString(want.blob_sha);
 need(typeof text==="string"&&same(U.identity(text),{bytes:want.bytes,sha256:want.sha256}),"whole immutable source "+name);
 raw[name]=text;bytes+=want.bytes;
 if(onProgress)await onProgress({event:"whole-source-read",name,identity:{bytes:want.bytes,sha256:want.sha256}});
}
const input=JSON.parse(raw["host-source-input.json"]);
need(raw["receive.js"]===input.current_host&&raw["gzip-tar.js"]===input.current_gzip_tar&&raw["case-wire.js"]===input.current_wire,"three full current production readers");
need(raw["host-callback-isolation.json"]===JSON.stringify(input.host_callback_delta,null,2)+"\n","entire callback delta");
const review=new Function("return ("+raw["host-review.js"]+");")()(input);
const serialized=JSON.stringify(review,null,2)+"\n";
need(serialized===raw["host-review.json"],"complete finite source-review output is byte identical");
const factory=source=>new Function("return ("+source+");")();
const UTF8=factory(input.host_codecs.utf8.raw)(),codec=factory(input.host_codecs.zip_codec.raw)();
const parseJSON=new Function(input.host_codecs.json.raw)(),streamSHA=factory(input.host_codecs.stream_sha.raw)();
const host=factory(input.current_host)(U,UTF8,codec,parseJSON,streamSHA,factory(input.host_codecs.chunk_receiver.raw),factory(input.host_codecs.zip_reader.raw),factory(input.current_gzip_tar),factory(input.current_wire),input.complete_production_files);
return {schema:"heptatorch.adam16.actual50498695624.host-source-restoration.v1",status:"PASS_COMPLETE_FROZEN_HOST_SOURCES_ONLY",complete_read_sources:Object.fromEntries(Object.entries(packet.files).map(([name,v])=>[name,{...v}])),complete_read_file_count:Object.keys(raw).length,complete_read_bytes:bytes,finite_review_identity:U.identity(serialized),check_count:review.check_count,control_count:review.complete_targeted_controls.length,actual_relay_expected:input.actual_relay_expected,actual_receipt_executed:false,actual_F64_failure_cause:null,original_application_qualification:"HOLD",host};
}
