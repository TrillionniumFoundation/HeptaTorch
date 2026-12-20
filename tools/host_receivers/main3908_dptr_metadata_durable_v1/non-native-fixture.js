function createDptrMetadataNonNativeFixture(name,U,git,C,S,Adapter,Base,options) {
 "use strict";
 options=options||{};
 const pin=raw=>({blob_sha:git(raw),...U.identity(raw)}),blobs=new Map(),memory=new Map(),operations=[],pending=new Map();
 const tools={
  mcp__codex_apps__github_fetch_blob:async a=>{
   operations.push({operation:"GET",sha:a.blob_sha});
   if(options.failFrozenRead&&a.blob_sha===config.frozen_log.blob_sha){
    if(options.failFrozenRead==="throw"){const e=Error("NON_NATIVE_PRIMARY_READ_EXCEPTION");e.stack="NON_NATIVE_PRIMARY_READ_EXCEPTION_STACK";throw e;}
    return {isError:true,structuredContent:{error_code:"NON_NATIVE_PRIMARY_READ_FAILURE",error_data:{status:503,all_original_fields:["whole",0,false,null,{value:"retained"}]}},content:[{type:"text",text:"complete primary read failure response"}]};
   }
   if(options.badRead===a.blob_sha)return {isError:false,structuredContent:{sha:a.blob_sha,content:"CORRUPT_NON_NATIVE_BODY"},content:[{type:"text",text:"complete corrupt fixture response"}]};
   if(blobs.has(a.blob_sha))return {isError:false,structuredContent:{sha:a.blob_sha,content:blobs.get(a.blob_sha)},content:[{type:"text",text:"complete NON_NATIVE immutable fixture response"}]};
   return {isError:true,structuredContent:{error_code:"NOT_FOUND",error_data:{status:404,fixture:name}},content:[{type:"text",text:"complete exact404 NON_NATIVE response"}]};
  },
  mcp__codex_apps__github_create_blob:async a=>{
   const p=pin(a.content);operations.push({operation:"CREATE",sha:p.blob_sha,bytes:p.bytes,complete_content_identity:U.identity(a.content)});pending.set(p.blob_sha,a.content);
   if(options.unknownCreate){
    if(options.unknownCreate==="found")blobs.set(p.blob_sha,a.content);
    return {isError:true,structuredContent:{error_code:"UNKNOWN_NON_NATIVE_CREATE",error_data:{status:502,original_nested:{all_fields:["a",0,false,null],complete_message:"the entire original fake failure response"}}},content:[{type:"text",text:"NON_NATIVE unknown create complete body"}]};
   }
   blobs.set(p.blob_sha,a.content);return {isError:false,structuredContent:{sha:p.blob_sha},content:[{type:"text",text:"complete NON_NATIVE create response"}]};
  }
 };
 const state={get:k=>memory.get(k),set:(k,v)=>{
  if(options.secondaryCaptureThrow){const original=C.unpack(v);const prior=(original?.complete_response?.structuredContent?.error_code==="NON_NATIVE_PRIMARY_READ_FAILURE")||(Array.isArray(original)&&original.some(row=>row.status==="THROWN_READ"));
   if(prior){const e=Error("NON_NATIVE_SECONDARY_STATE_FAILURE");e.stack="NON_NATIVE_SECONDARY_STATE_FAILURE_STACK";throw e;}}
  if(options.captureThrow&&k.includes(":host-capture:0000")){const e=Error("NON_NATIVE_SYNCHRONOUS_CAPTURE_FAILURE");e.stack="NON_NATIVE_SYNCHRONOUS_CAPTURE_FAILURE_STACK";throw e;}memory.set(k,v);}};
 const config={schema:"heptatorch.main3908.dptr-inline.durable-io-configuration.v1",namespace:"NON_NATIVE_DPTR_CONTROL:"+name,source_manifest:pin("NON_NATIVE manifest "+name),
  source_read_roster:[],publication_plan:[],maximum_raw_part_bytes:675000,maximum_encoded_blob_bytes:1048576,maximum_whole_file_bytes:2687657,maximum_total_captured_binary_bytes:12657534,
  frozen_log:pin("NON_NATIVE frozen textual fixture "+name),control_pins:{},expected_controls:{}};
 blobs.set(config.frozen_log.blob_sha,"NON_NATIVE frozen textual fixture "+name);
 for(const role of ["host_start","root_authorization","runner_start"]){
  const value={NON_NATIVE_CONTROL:true,role,scenario:name,no_metadata_decoder:true},raw=S.canonical(value)+"\n";
  config.expected_controls[role]=value;config.control_pins[role]=pin(raw);blobs.set(git(raw),raw);
 }
 if(options.oldGuard)memory.set(config.namespace+":actual-guard",C.pack({status:"OLD_NON_NATIVE_START_MUST_BE_RETAINED"}));
 const io=Adapter(S,U,git,C,Base,tools,state,config);
 return {blobs,memory,operations,pending,config,io,options};
}