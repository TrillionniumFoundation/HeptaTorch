async function reviewDptrRecordedToolThrows(input) {
 "use strict";
 const U=new Function(input.identity)(),G=new Function(input.git+";return gitBlobSha;")(),git=raw=>G(raw,U);
 const UTF8=new Function(input.utf8+";return createStrictUtf8;")()(),parse=new Function(input.json)();
 const S=new Function(input.support+";return createDptrMetadataSupport;")()(U,parse,UTF8,G);
 const C=new Function(input.capture+";return createDptrMetadataCaptureCodec;")()(U,parse);
 const A=new Function(input.adapter+";return createDptrMetadataDurableIO;")(),B=new Function(input.base_io+";return createMain3908FiniteGithubIO;")();
 const checks=[],cases=[],need=(v,m)=>{if(!v)throw Error("NON_NATIVE recorded tool throws: "+m);checks.push(m);};
 const pin=raw=>({blob_sha:git(raw),...U.identity(raw)});
 function fixture(name,operation,thrown,found,captureFailure){
  const memory=new Map(),blobs=new Map(),calls=[],controls={},expected={},sourceRaw="NON_NATIVE_SOURCE_"+name,source=pin(sourceRaw);
  const ns="NON_NATIVE_RECORDED_THROW:"+name,config={schema:"heptatorch.main3908.dptr-inline.durable-io-configuration.v1",namespace:ns,source_manifest:pin("NON_NATIVE_manifest"),
   source_read_roster:operation==="GET"?[{role:"NON_NATIVE_source",...source}]:[],publication_plan:[],maximum_raw_part_bytes:675000,maximum_encoded_blob_bytes:1048576,
   maximum_whole_file_bytes:2687657,maximum_total_captured_binary_bytes:12657534,frozen_log:pin("NON_NATIVE_frozen_fixture"),control_pins:controls,expected_controls:expected};
  for(const role of ["host_start","root_authorization","runner_start"]){const value={NON_NATIVE:true,role},raw=S.canonical(value)+"\n";controls[role]=pin(raw);expected[role]=value;blobs.set(git(raw),raw);}
  blobs.set(config.frozen_log.blob_sha,"NON_NATIVE_frozen_fixture");
  const tools={mcp__codex_apps__github_fetch_blob:async request=>{
   calls.push({operation:"GET",complete_request:request});
   if(operation==="GET"&&request.blob_sha===source.blob_sha)throw thrown;
   if(blobs.has(request.blob_sha))return {isError:false,structuredContent:{sha:request.blob_sha,content:blobs.get(request.blob_sha)},content:[{type:"text",text:"NON_NATIVE full successful response"}]};
   return {isError:true,structuredContent:{error_code:"NOT_FOUND",error_data:{status:404,complete_note:"NON_NATIVE exact missing"}},content:[{type:"text",text:"NON_NATIVE complete404"}]};
  },mcp__codex_apps__github_create_blob:async request=>{
   calls.push({operation:"CREATE",complete_request:request});
   if(found)blobs.set(git(request.content),request.content);
   throw thrown;
  }};
  const state={get:k=>memory.get(k),set:(k,v)=>{
   if(captureFailure&&k===ns+":tool-throw:0")throw captureFailure.value;
   memory.set(k,v);
  }};
  return {io:A(S,U,git,C,B,tools,state,config),config,calls,memory,source,blobs};
 }
 for(const original of [{label:"null",value:null},{label:"undefined",value:undefined}]){
  for(const secondary of [false,true]){
   const f=fixture("GET-"+original.label+"-"+secondary,"GET",original.value,false,secondary?{value:undefined}:null);
   let caught=false,e;try{await f.io.readBlobRaw(f.source);}catch(x){caught=true;e=x;}
   need(caught,"GET "+original.label+" rejects with capture="+secondary);
   const s=f.io.snapshot(),r=s.complete_original_tool_throw_evidence[0],live=f.io.originalToolThrows()[0];
   need(s.stopped&&s.complete_primary_IO_failure!==null,"GET primary failure retained "+original.label+"/"+secondary);
   need(r.complete_original_throw.kind===original.label&&C.unpack(r.complete_original_throw.complete_reversible_value)===original.value,"GET exact original typed value "+original.label+"/"+secondary);
   need(live.complete_original_thrown_value===original.value&&live.complete_request.blob_sha===f.source.blob_sha,"GET raw local original and request "+original.label+"/"+secondary);
   need(f.calls.length===1&&f.calls[0].operation==="GET"&&s.original_log_read_attempts===0&&!s.admitted,"GET no START/log/create/probe "+original.label+"/"+secondary);
   const thrownRow=s.complete_base_IO.complete_IO.find(row=>row.status==="THROWN_READ");need(thrownRow.complete_exception.name==="DptrRecordedToolThrow"&&r.normalization==="DISTINCT_ERROR_WRAPPER_FOR_UNCHANGED_BASE_ONLY"&&r.original_thrown_value_replaced===false,"GET wrapper explicitly distinct "+original.label+"/"+secondary);
   if(secondary)need(r.complete_secondary_capture_exception.kind==="undefined"&&C.unpack(r.complete_secondary_capture_exception.complete_reversible_value)===undefined&&s.complete_state_write_failures.length>0,"GET full secondary undefined retained");
   else need(r.complete_secondary_capture_exception===null,"GET no invented secondary");
   const count=f.calls.length;try{await f.io.readBlobRaw(f.source);}catch{}
   need(f.calls.length===count,"GET stopped without retry "+original.label+"/"+secondary);
   cases.push({name:"GET-"+original.label+"-"+secondary,complete_tool_calls:f.calls,complete_snapshot:s,wrapper:{name:e.name,message:e.message},original_value:C.pack(live.complete_original_thrown_value)});
  }
  for(const found of [false,true])for(const secondary of [false,true]){
   const f=fixture("CREATE-"+original.label+"-"+found+"-"+secondary,"CREATE",original.value,found,secondary?{value:null}:null),data=new Uint8Array([0,255]);
   f.config.publication_plan.push({path:"complete-inventory.json",kind:"complete-original-inventory",bytes:data.length,identity:U.identity(data)});
   await f.io.admit();await f.io.readBlobRaw(f.config.frozen_log);
   let caught=false;try{await f.io.publishOriginal("complete-inventory.json",data,{kind:"complete-original-inventory"});}catch{caught=true;}
   need(caught,"CREATE "+original.label+" rejects "+found+"/"+secondary);
   const s=f.io.snapshot(),r=s.complete_original_tool_throw_evidence[0],live=f.io.originalToolThrows()[0],at=f.calls.findIndex(r=>r.operation==="CREATE"),tail=f.calls.slice(at+1),created=f.calls[at];
   need(s.stopped&&s.complete_base_IO.quarantined&&s.complete_base_IO.unknown_creates.length===1&&s.next_original_publication===0,"CREATE unknown mutation stops "+original.label+"/"+found+"/"+secondary);
   need(r.complete_original_throw.kind===original.label&&C.unpack(r.complete_original_throw.complete_reversible_value)===original.value&&live.complete_original_thrown_value===original.value,"CREATE exact null/undefined retained "+original.label+"/"+found+"/"+secondary);
   need(created.complete_request.encoding==="utf-8"&&created.complete_request.content==="AP8="&&S.canonical(live.complete_request)===S.canonical(created.complete_request),"CREATE entire original request retained "+original.label+"/"+found+"/"+secondary);
   need(tail.length===1&&tail[0].operation==="GET"&&tail[0].complete_request.blob_sha===git(created.complete_request.content),"CREATE exactly one expected-SHA read-only probe "+original.label+"/"+found+"/"+secondary);
   const row=s.complete_base_IO.complete_IO.find(r=>r.operation==="CREATE_GIT_BLOB");
   need(row.readonly_recovery.whole_found===found,"CREATE exact recovery finding "+original.label+"/"+found+"/"+secondary);
   if(secondary)need(r.complete_secondary_capture_exception.kind==="null"&&C.unpack(r.complete_secondary_capture_exception.complete_reversible_value)===null&&s.complete_state_write_failures.length>0,"CREATE full secondary null retained");
   else need(r.complete_secondary_capture_exception===null,"CREATE no invented secondary");
   const count=f.calls.length;try{await f.io.publishOriginal("complete-inventory.json",data,{kind:"complete-original-inventory"});}catch{}
   need(f.calls.length===count&&f.calls.filter(r=>r.operation==="CREATE").length===1,"CREATE never retries "+original.label+"/"+found+"/"+secondary);
   cases.push({name:"CREATE-"+original.label+"-"+found+"-"+secondary,complete_tool_calls:f.calls,complete_snapshot:s,original_value:C.pack(live.complete_original_thrown_value)});
  }
 }
 function stable(v){
  if(v===null||typeof v!=="object")return v;
  if(Array.isArray(v))return v.map(stable);
  const out=Object.create(null);for(const [key,value]of Object.entries(v))out[key]=(key==="stack"||key==="complete_stack")&&typeof value==="string"?{full_engine_stack_preserved_separately:true}:stable(value);return out;
 }
 return {result:{schema:"heptatorch.main3908.dptr-inline.tool-throw-boundary-controls.v1",status:"PASS_EXPLICIT_NON_NATIVE_TOOL_THROW_CONTROLS",
  check_count:checks.length,complete_checks:checks,complete_cases:stable(cases),real_tools_called:false,actual_START_created:false,actual_log_read:false,metadata_decoder_called:false,refs_changed:false},
  complete_cases_with_engine_stacks:cases};
}