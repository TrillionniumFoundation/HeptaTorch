async function reviewMain3908CompleteGlobalDurableIO(sourceRaw,sourcePin,U,G){
"use strict";
const checks=[],cases=[];
function need(ok,label){checks.push({ordinal:checks.length,label,pass:!!ok});if(!ok)throw Error(label);}
need(U.identity(sourceRaw).bytes===sourcePin.bytes&&U.identity(sourceRaw).sha256===sourcePin.sha256&&G(sourceRaw,U)===sourcePin.blob_sha,"whole candidate IO source identity");
function ControlError(message){const e=new Error(message);e.stack="SOURCE_ONLY_CONTROL_STACK: "+String(message);return e;}
const factory=new Function("Error",sourceRaw+";return createMain3908CompleteGlobalGithubIO;")(ControlError);
function pin(raw){return{blob_sha:G(raw,U),...U.identity(raw)};}
function clone(v){return JSON.parse(JSON.stringify(v));}
function exception(e){return{name:String(e.name||"Error"),message:String(e.message||e),complete_stack:e.stack||null,complete_tool_response:e.complete_tool_response===undefined?null:e.complete_tool_response,detail:e.detail===undefined?null:e.detail,complete_state_failure:e.complete_state_failure===undefined?null:e.complete_state_failure};}
function nonErrorDescriptor(value){return{name:"NonErrorThrow",message:String(value),complete_stack:null,complete_thrown_value:value===null?{type:"null",value:null}:{type:"undefined"}};}
function model(label,options={}){
 const blobs={},values={},calls=[],writes=[],ns="source-only-global-io/"+label;let creates=0;
 for(const raw of options.preload||[])blobs[G(raw,U)]=raw;
 function saveCall(row){calls.push(row);return row.response;}
 const toolset={
  mcp__codex_apps__github_fetch_blob:async args=>{
   const ordinal=calls.length;let response;
   if(Object.prototype.hasOwnProperty.call(options,"throwRead")){calls.push({ordinal,operation:"GET",complete_arguments:args,complete_exception:nonErrorDescriptor(options.throwRead)});throw options.throwRead;}
   if(options.readResponse)response=options.readResponse(args,blobs,ordinal);
   else response=Object.prototype.hasOwnProperty.call(blobs,args.blob_sha)?{structuredContent:{content:blobs[args.blob_sha]},isError:false}:{isError:true,structuredContent:{error_code:"NOT_FOUND",error_data:{status:404}}};
   return saveCall({ordinal,operation:"GET",complete_arguments:args,complete_response:response,response});
  },
  mcp__codex_apps__github_create_blob:async args=>{
   creates++;need(args.repository_full_name==="TrillionniumFoundation/HeptaTorch"&&args.encoding==="utf-8"&&typeof args.content==="string",label+" exact immutable UTF8 create API");
   const sha=G(args.content,U);blobs[sha]=args.content;
   if(Object.prototype.hasOwnProperty.call(options,"throwCreate")){calls.push({ordinal:calls.length,operation:"CREATE",complete_arguments:args,complete_exception:nonErrorDescriptor(options.throwCreate)});throw options.throwCreate;}
   if(options.create==="throw"){const e=ControlError("source-only unknown create exception");calls.push({ordinal:calls.length,operation:"CREATE",complete_arguments:args,complete_exception:exception(e)});throw e;}
   const response=options.create==="unknown"?{isError:true,structuredContent:{error_code:"SOURCE_CONTROL_UNKNOWN",complete_message:"synthetic create response did not establish outcome"}}:{isError:false,structuredContent:{sha}};
   return saveCall({ordinal:calls.length,operation:"CREATE",complete_arguments:args,complete_response:response,response});
  }
 };
 const state={get:k=>values[k],set:(k,v)=>{if(options.failState&&options.failState(k,v)){if(Object.prototype.hasOwnProperty.call(options,"throwState"))throw options.throwState;throw ControlError("source-only durable capture failure");}values[k]=clone(v);writes.push({key:k,complete_value:clone(v)});}};
 const io=factory(U,raw=>G(raw,U),toolset,state,ns);
 return{io,ns,blobs,values,calls,writes,createCount:()=>creates,finish:extra=>cases.push({label,complete_tool_calls:calls,complete_state_writes:writes,complete_final_state:values,complete_IO_audit:io.audit(),...extra})};
}
const raw="Complete global SOURCE control \u03b1\n{\"x\":1,\"status\":\"source-only\"}\n",p=pin(raw);
{
 const m=model("new-and-readback");const out=await m.io.publish("complete-result",raw,p);
 need(out.existed_before===false&&out.creation_status==="CREATED_AND_VERIFIED"&&out.complete_remote_readback_verified===true,"new publication exact creation status");
 need(m.calls.map(x=>x.operation).join(",")==="GET,CREATE,GET"&&m.createCount()===1,"one initial404 then one create then one whole readback");
 need(await m.io.read(p,"new-read")===raw,"complete Unicode raw read identity and EOF");
 need(await m.io.claim("main3908-global1071:source-control")===null,"new global guard returns null");
 const duplicate=await m.io.claim("main3908-global1071:source-control");
 need(duplicate.status==="CLAIMED_ONCE_IN_THIS_RUNTIME","same runtime global guard is retained");
 let bad=null;try{await m.io.claim("main3908-finite-F32:wrong-scope");}catch(e){bad=exception(e);}
 need(bad&&bad.message.includes("one specific execution guard"),"finite-only guard cannot authorize global execution");
 m.finish({complete_publication:out,duplicate_guard:duplicate,wrong_scope_refusal:bad});
}
{
 const m=model("preexisting",{preload:[raw]}),out=await m.io.publish("START",raw,p);
 need(out.existed_before===true&&out.creation_status==="PREEXISTING_VERIFIED"&&m.createCount()===0,"preexisting publication explicitly remains preexisting");
 need(m.calls.length===1&&out.complete_remote_readback_verified===true,"preexisting START metadata is wholly read back and not silently called new");
 m.finish({complete_publication:out,executor_must_reject_preexisting_START:true});
}
{
 const denial={isError:true,structuredContent:{error_code:"DENIED",error_data:{status:403},complete_message:"source-only full permission response"}};
 const m=model("non404",{readResponse:()=>denial});let bad=null;try{await m.io.publish("p",raw,p);}catch(e){bad=exception(e);}
 need(bad&&bad.message.includes("unknown initial publication read")&&m.createCount()===0,"non404 read failure never creates");
 need(JSON.stringify(bad.complete_tool_response)===JSON.stringify(denial),"entire denied response retained");
 m.finish({complete_refusal:bad});
}
for(const kind of ["unknown","throw"]){
 const m=model("unknown-create-"+kind,{create:kind});let bad=null;try{await m.io.publish("p",raw,p);}catch(e){bad=exception(e);}
 need(bad&&bad.message.includes("unknown create retained"),kind+" unknown create stops even after immutable blob is found");
 need(m.calls.map(x=>x.operation).join(",")==="GET,CREATE,GET"&&m.createCount()===1,kind+" one readonly recovery probe and no second create");
 need(m.io.audit().quarantined===true&&m.io.audit().unknown_creates.length===1,kind+" complete unknown outcome quarantined");
 need(m.io.audit().complete_IO.find(x=>x.operation==="CREATE_GIT_BLOB").readonly_recovery.whole_found===true,kind+" found after unknown create is recorded without success promotion");
 const secondRaw=raw+"different\n";let second=null;try{await m.io.publish("different",secondRaw,pin(secondRaw));}catch(e){second=exception(e);}
 need(second&&second.message.includes("read-only recovery required")&&m.createCount()===1,kind+" quarantine prevents later create");
 m.finish({complete_refusal:bad,complete_later_refusal:second});
}
{
 const corrupt={structuredContent:{content:raw+"not-the-requested-body"},isError:false};
 const m=model("wrong-complete-body",{readResponse:()=>corrupt});let bad=null;try{await m.io.read(p,"exact-read");}catch(e){bad=exception(e);}
 need(bad&&bad.message.includes("entire requested blob identity mismatch"),"whole read rejects extra suffix");
 need(JSON.stringify(bad.complete_tool_response)===JSON.stringify(corrupt)&&m.createCount()===0,"full wrong body retained and no mutation");
 m.finish({complete_refusal:bad});
}
{
 const m=model("response-capture-fails",{preload:[raw],failState:k=>k.endsWith(":capture:tool-response-0")});let bad=null;try{await m.io.read(p,"captured-read");}catch(e){bad=exception(e);}
 const audit=m.io.audit(),saved=audit.complete_state_failures[0];
 need(bad&&audit.complete_state_failures.length===1,"capture exception remains a failure");
 need(saved.complete_value.complete_response.structuredContent.content===raw,"full received raw body retained locally before failed capture");
 need(saved.complete_original_exception.message==="source-only durable capture failure","complete capture exception separately retained");
 need(m.calls.length===1&&m.createCount()===0,"capture failure does not retry or mutate");
 m.finish({complete_refusal:bad});
}
{
 const denial={isError:true,structuredContent:{error_code:"DENIED",error_data:{status:403},complete_message:"primary full read failure"}};
 const m=model("primary-and-capture-fail",{readResponse:()=>denial,failState:k=>k.includes(":capture:failure-")});let bad=null;try{await m.io.read(p,"original-read");}catch(e){bad=exception(e);}
 const saved=m.io.audit().complete_state_failures[0];
 need(bad&&saved.complete_value.complete_error.message.includes("whole requested blob body unavailable"),"original read exception retained when failure capture also fails");
 need(JSON.stringify(saved.complete_value.complete_tool_response)===JSON.stringify(denial),"primary complete failed tool response retained during secondary capture failure");
 need(saved.complete_original_exception.message==="source-only durable capture failure","secondary capture failure never replaces primary full evidence");
 m.finish({complete_refusal:bad});
}
for(const kind of ["null","undefined"]){
 const value=kind==="null"?null:undefined,expected=nonErrorDescriptor(value);
 {
  const m=model("read-throws-"+kind,{throwRead:value});let bad=null;
  try{await m.io.read(p,"original-read");}catch(e){bad=exception(e);}
  const audit=m.io.audit();
  need(bad&&bad.message.includes("complete read threw"),kind+" read throws remains original IO failure");
  need(JSON.stringify(bad.detail.complete_original_exception)===JSON.stringify(expected),kind+" full typed read exception retained in thrown detail");
  need(audit.complete_IO.length===1&&JSON.stringify(audit.complete_IO[0].complete_exception)===JSON.stringify(expected),kind+" full typed read exception retained in IO audit");
  need(m.calls.length===1&&m.calls[0].operation==="GET"&&m.createCount()===0,kind+" failed read neither retries nor mutates");
  m.finish({complete_refusal:bad,complete_expected_original_exception:expected});
 }
 {
  const m=model("create-throws-"+kind,{throwCreate:value});let bad=null;
  try{await m.io.publish("p",raw,p);}catch(e){bad=exception(e);}
  const audit=m.io.audit();
  need(bad&&bad.message.includes("unknown create retained"),kind+" create throw remains unknown and stopped");
  need(JSON.stringify(bad.detail.complete_original_exception)===JSON.stringify(expected),kind+" full typed create exception retained in thrown detail");
  need(audit.quarantined===true&&audit.unknown_creates.length===1&&JSON.stringify(audit.unknown_creates[0].complete_exception)===JSON.stringify(expected),kind+" full typed create exception retained in quarantine");
  need(m.calls.map(x=>x.operation).join(",")==="GET,CREATE,GET"&&m.createCount()===1,kind+" create has exactly one readonly recovery and no retry");
  need(audit.complete_IO.find(x=>x.operation==="CREATE_GIT_BLOB").readonly_recovery.whole_found===true,kind+" recovery finding a whole blob never promotes unknown create to success");
  m.finish({complete_refusal:bad,complete_expected_original_exception:expected});
 }
 {
  const pending={complete_raw:raw,expected:p,scope:"SOURCE_ONLY_PENDING_VALUE"};
  const m=model("state-throws-"+kind,{failState:()=>true,throwState:value});let bad=null;
  try{m.io.capture("pending-value",pending);}catch(e){bad=exception(e);}
  const audit=m.io.audit(),saved=audit.complete_state_failures[0];
  need(bad&&audit.complete_state_failures.length===1,kind+" state throw is retained as one failure");
  need(saved&&JSON.stringify(saved.complete_value)===JSON.stringify(pending),kind+" complete pending value survives failed durable capture");
  need(JSON.stringify(saved.complete_original_exception)===JSON.stringify(expected)&&JSON.stringify(bad.complete_state_failure)===JSON.stringify(saved),kind+" typed state exception and complete pending record survive together");
  need(m.calls.length===0&&m.createCount()===0&&m.writes.length===0,kind+" state failure has zero external IO and zero false durable writes");
  m.finish({complete_refusal:bad,complete_expected_original_exception:expected});
 }
}
need(cases.length===14,"fourteen complete behavioral source controls");
return{schema:"heptatorch.main3908.complete-global-durable-io-source-review.v1",status:"PASS_FOURTEEN_SYNTHETIC_IO_CONTROLS_ONLY",complete_candidate_source:sourcePin,checks:checks.length,complete_checks:checks,complete_cases:cases,scope:{source_only:true,controlled_Error_stack_used_for_repeatable_source_evidence:true,real_GitHub_requests:0,real_blob_creates:0,actual_STARTs:0,original_payload_reads:0,archive_or_log_reads:0,native_Python_or_Torch_execution:false,actual_global_qualification:false,complete_host_wrapper_reviewed:false}};
}