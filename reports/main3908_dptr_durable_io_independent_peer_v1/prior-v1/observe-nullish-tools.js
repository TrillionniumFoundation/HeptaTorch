async function observeDptrNullishTools(input,U,G){
 "use strict";
 const raw=Object.fromEntries(input.complete_sources.map(r=>[r.role,r.raw])),git=v=>G(v,U);
 const parse=new Function(raw.json)(),UTF8=new Function(raw.utf8+";return createStrictUtf8;")()(),S=new Function(raw.support+";return createDptrMetadataSupport;")()(U,parse,UTF8,G),C=new Function(raw.capture+";return createDptrMetadataCaptureCodec;")()(U,parse);
 const Adapter=new Function(raw.adapter+";return createDptrMetadataDurableIO;")(),Base=new Function(raw.base_io+";return createMain3908FiniteGithubIO;")();
 const pin=v=>({blob_sha:git(v),...U.identity(v)}),cases=[];
 for(const operation of ["GET","CREATE"])for(const type of ["null","undefined"])for(const secondary of [false,true]){
  const label=operation+"-"+type+(secondary?"-second-state-error":""),blobs=new Map(),memory=new Map(),ops=[];
  const sourceRaw="NON_NATIVE_FIXED_SOURCE_"+label,sourcePin={role:"independent-non-native-source",...pin(sourceRaw)},logRaw="NON_NATIVE_LOG_PLACEHOLDER_"+label;
  const config={schema:"heptatorch.main3908.dptr-inline.durable-io-configuration.v1",namespace:"NON_NATIVE_NULLISH_TOOL:"+label,source_manifest:pin("NON_NATIVE_MANIFEST"),source_read_roster:operation==="GET"?[sourcePin]:[],publication_plan:[],
   maximum_raw_part_bytes:675000,maximum_encoded_blob_bytes:1048576,maximum_whole_file_bytes:2687657,maximum_total_captured_binary_bytes:12657534,frozen_log:pin(logRaw),control_pins:{},expected_controls:{}};
  blobs.set(git(sourceRaw),sourceRaw);blobs.set(git(logRaw),logRaw);
  for(const role of ["host_start","root_authorization","runner_start"]){const v={NON_NATIVE:true,role,scenario:label},text=S.canonical(v)+"\n";config.expected_controls[role]=v;config.control_pins[role]=pin(text);blobs.set(git(text),text);}
  let primaryThrown=false;const throwOriginal=()=>{primaryThrown=true;if(type==="null")throw null;throw undefined;};
  const tools={
   mcp__codex_apps__github_fetch_blob:async args=>{
    ops.push({operation:"GET",complete_request:args});
    if(operation==="GET"&&args.blob_sha===sourcePin.blob_sha)throwOriginal();
    return blobs.has(args.blob_sha)?{isError:false,structuredContent:{content:blobs.get(args.blob_sha)}}:{isError:true,structuredContent:{error_code:"NOT_FOUND",error_data:{status:404}}};
   },
   mcp__codex_apps__github_create_blob:async args=>{
    ops.push({operation:"CREATE",complete_request:args});
    const id=git(args.content);blobs.set(id,args.content);throwOriginal();
   }
  };
  const state={get:k=>memory.get(k),set:(k,v)=>{
   if(secondary&&primaryThrown){const e=Error("NON_NATIVE_SECONDARY_CAPTURE_STATE_FAILURE");e.stack="NON_NATIVE_SECONDARY_CAPTURE_STATE_FAILURE_FIXED_STACK";throw e;}
   memory.set(k,v);
  }};
  const io=Adapter(S,U,git,C,Base,tools,state,config);let caught=false,error=null;
  try{
   if(operation==="GET")await io.readBlobRaw(sourcePin);
   else{
    await io.admit();await io.readBlobRaw(config.frozen_log);
    const bytes=Uint8Array.from([0,255,128,1]);
    config.publication_plan.push({path:"complete-inventory.json",kind:"complete-original-inventory",bytes:bytes.length,identity:U.identity(bytes)});
    await io.publishOriginal("complete-inventory.json",bytes,{kind:"complete-original-inventory"});
   }
  }catch(e){caught=true;
   const own={};if(e&&typeof e==="object")for(const key of Object.getOwnPropertyNames(e))own[key]=e[key];
   error={thrown_type:e===null?"null":typeof e,name:e?.name??null,message:e?.message??null,complete_own_properties:own};
  }
  let snapshot=null,snapshotFailure=null;try{snapshot=io.snapshot();}catch(e){snapshotFailure={name:e?.name,message:e?.message,stack:e?.stack};}
  const row={scenario:label,operation,deliberate_original_throw:{type,value:type==="null"?null:{type:"undefined"}},secondary_state_throw_enabled:secondary,primary_tool_throw_executed:primaryThrown,
   caught,complete_caught_error:error,complete_operations:ops,complete_snapshot:snapshot,complete_snapshot_failure:snapshotFailure,complete_state_fallback:io.stateRows(),complete_external_state:Array.from(memory,([key,value])=>({key,value})),real_tool_calls:0,real_START_publications:0,real_original_log_reads:0,codec_calls:0};
  cases.push(row);
 }
 return {schema:"heptatorch.main3908.dptr-independent-nullish-tool-observations.v1",cases,case_count:cases.length,production_source:input.complete_sources.find(r=>r.role==="adapter").pin,real_tool_calls:0,actual_STARTs:0,actual_original_log_reads:0,actual_decoder_calls:0,refs_changed:false};
}