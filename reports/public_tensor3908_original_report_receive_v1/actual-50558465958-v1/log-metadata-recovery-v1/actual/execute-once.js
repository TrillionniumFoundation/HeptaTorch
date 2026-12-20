async function executeTensor3908FixedMetadataOnce(tools,load,store) {
 "use strict";
 const GUARD="T3908RECV:ACTUAL_METADATA_ONCE";
 if(load(GUARD))throw Error("Single actual metadata attempt already recorded; read-only recovery required.");
 const repo="TrillionniumFoundation/HeptaTorch",prefix=load("T3908RECV:metadata-prefix");
 const U=new Function(load("R1071:identity"))(),parseJSON=new Function(load("R1071:json"))();
 const input=parseJSON(load("T3908RECV:metadata-actual-input")).value;
 function same(raw,p){const i=U.identity(raw);if(i.bytes!==p.bytes||i.sha256!==p.sha256)throw Error("Fixed source/input identity "+p.blob_sha);}
 same(load("T3908RECV:metadata-actual-input"),load("T3908RECV:metadata-pin:actual-input"));
 same(load("T3908RECV:ACTUAL_METADATA_START"),input.execution_start);
 same(load("T3908RECV:metadata-driver"),input.entry);
 for(const [key,pin]of Object.entries(input.complete_dependency_pins))
   same(key==="strict12"?load("T3908RECV:source:strict12"):load("R1071:"+key),pin);
 same(load("T3908RECV:log"),input.log);same(load("T3908RECV:source:contract.json"),input.contract);
 const io=[],published=[];let checkpoint=null;
 function event(request){const row={ordinal:io.length,request,status:"STARTED"};io.push(row);store("T3908RECV:metadata-actual-IO",io);return row;}
 const tracked={
  async mcp__codex_apps__github_fetch_blob(args){
   if(args.repository_full_name!==repo||!/^[0-9a-f]{40}$/.test(args.blob_sha))throw Error("Only fixed-repository immutable Git reads");
   const e=event({tool:"github_fetch_blob",...args});
   try{const r=await tools.mcp__codex_apps__github_fetch_blob(args);
    if(!r.isError&&typeof r.structuredContent?.content==="string"){
     e.status="COMPLETE_TOOL_RESPONSE_WITH_WHOLE_BODY";
     e.complete_body_identity=U.identity(r.structuredContent.content);
     e.body_original_blob=args.blob_sha;
     e.response_metadata={...r.structuredContent,content:undefined};
     e.raw_content_stored_in_immutable_blob=true;
    }else{e.status="COMPLETE_TOOL_RESPONSE_UNAVAILABLE_BODY";e.complete_tool_response=r;}
    store("T3908RECV:metadata-actual-IO",io);return r;
   }catch(error){e.status="THROWN_TOOL_ERROR";e.complete_error={name:error.name,message:error.message,stack:error.stack};store("T3908RECV:metadata-actual-IO",io);throw error;}
  },
  async mcp__codex_apps__github_create_blob(args){
   if(args.repository_full_name!==repo||args.encoding!=="utf-8"||typeof args.content!=="string")throw Error("Only immutable original evidence Git blobs");
   const expected=new Function("return ("+load("R1071:git-code")+");")()(args.content,U);
   const e=event({tool:"github_create_blob",repository_full_name:repo,encoding:args.encoding,
    complete_input_identity:U.identity(args.content),expected_git_blob_sha:expected,
    input_body_at_expected_immutable_blob:true});
   store("T3908RECV:metadata-last-create-intent",{expected,raw:args.content});
   try{const r=await tools.mcp__codex_apps__github_create_blob(args);e.status="COMPLETE_CREATE_TOOL_RESPONSE";e.complete_tool_response=r;store("T3908RECV:metadata-actual-IO",io);return r;}
   catch(error){e.status="UNKNOWN_CREATE_OUTCOME";e.complete_error={name:error.name,message:error.message,stack:error.stack};store("T3908RECV:metadata-actual-IO",io);throw error;}
  }
 };
 const root=JSON.parse(load("R1071:root-tools")),get=k=>k==="identityCode"?load("R1071:identity"):k==="gitBlobShaCode"?load("R1071:git-code"):k==="repo"?repo:load(k);
 const freeze=new Function("tools","load","store",root.freeze_source+";return rootFreeze;")(tracked,get,store);
 const terminalFreeze=new Function("tools","load","store",root.freeze_source+";return rootFreeze;")(tools,get,store);
 const codec=new Function(load("R1071:codec"))(),UTF8=new Function(load("R1071:utf8")+";return createStrictUtf8;")()();
 const streamingSHA256=new Function(load("R1071:streamsha")+";return createStreamingSHA256;")()();
 const Strict=new Function(load("T3908RECV:source:strict12")+";return createShort32FailureReceiver;")()(U.identity,codec,parseJSON,streamingSHA256);
 const receive=new Function(load("T3908RECV:metadata-driver")+";return receiveTensor3908MetadataFromFixedLog;")();
 store(GUARD,{status:"ACTUAL_SINGLE_CALL_STARTED",START:input.execution_start,actual_input:load("T3908RECV:metadata-pin:actual-input")});
 let outcome;
 try{
  const result=await receive({input,log:load("T3908RECV:log"),contractRaw:load("T3908RECV:source:contract.json")},
    {U,UTF8,parseJSON,Strict,streamingSHA256,codec},{
      async save(path,raw){const row=await freeze(prefix+"/"+path,raw,"T3908RECV:METADATA_FREEZE");
        published.push(row);store("T3908RECV:metadata-durable-publication",published);return row;},
      async checkpoint(row){checkpoint=row;store("T3908RECV:metadata-progress",row);}
    });
  outcome={schema:"heptatorch.tensor3908.fixed-log-metadata-recovery.outer.v1",
    status:"PASS_COMPLETE_METADATA_RECEIPT_ONLY",START:input.execution_start,
    actual_input:load("T3908RECV:metadata-pin:actual-input"),complete_result:result,
    original_receiver_failure_preserved:true,original_ZIP_read:false,native_reexecuted:false,window2_started:false};
 }catch(error){
  outcome={schema:"heptatorch.tensor3908.fixed-log-metadata-recovery.outer.v1",
    status:"FAIL_SINGLE_METADATA_RECEIPT_ATTEMPT",START:input.execution_start,
    actual_input:load("T3908RECV:metadata-pin:actual-input"),complete_error:{name:error.name,message:error.message,stack:error.stack},
    last_durable_part:checkpoint,complete_durable_publication:published,
    original_receiver_failure_preserved:true,original_ZIP_read:false,native_reexecuted:false,window2_started:false};
 }
 const raw=JSON.stringify(outcome,null,2)+"\n";store("T3908RECV:metadata-actual-outer",raw);
 store(GUARD,{status:outcome.status,START:input.execution_start,terminal_captured:true});
 const ioRaw=JSON.stringify({schema:"heptatorch.tensor3908.fixed-log-metadata-recovery.complete-IO.v1",
  scope:"Every decoder publication immutable GET/create/readback; final IO/outer publication is separately bound and excluded from this self-referential ledger.",
  complete_events:io,event_count:io.length,full_unavailable_body_tool_responses_retained:true},null,2)+"\n";
 store("T3908RECV:metadata-actual-IO-raw",ioRaw);
 const ioPin=await terminalFreeze(prefix+"/actual/complete-IO.json",ioRaw,"T3908RECV:METADATA_FREEZE");
 store("T3908RECV:metadata-pin:IO",ioPin);
 const outerPin=await terminalFreeze(prefix+"/actual/complete-outer.json",raw,"T3908RECV:METADATA_FREEZE");
 store("T3908RECV:metadata-pin:outer",outerPin);
 store("T3908RECV:metadata-last-create-intent",null);
 return {status:outcome.status,outer:outerPin,IO:ioPin,result:outcome.complete_result||null,error:outcome.complete_error||null};
}