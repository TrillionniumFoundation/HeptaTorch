async function runRootGlobalStages61(input,D){
"use strict";
const {U,T,G,J,C,CF,Loader,SP,IO,state,tools,freeze,publish}=D;
function need(x,m){if(!x)throw Error("Root Global stages61: "+m);}
const root="reports/main3908_global1071_root01_staged_recovery_actual_v1",base="GlobalActual61",limits={maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096};
need(input.schema==="heptatorch.main3908.global1071.Root-finite-stages61-input.v1"&&input.execution_prefix==="global-root01-owners61"&&JSON.stringify(input.ordered_stages)==="[7,8,9,10,11]","exact distinct five-stage owner continuation request");
need(input.source_publication==="8d9486cfb21edd6d8b4e7666db134d591ce4ebac"&&input.source_profile.blob_sha==="7942a52d1005f213bb2a96179b45989095650c55","exact published null-index repair source");
need(input.old_root53_status==="FAILED_THIS_NEW_STAGE_SCOPE"&&input.automatic_retry===false&&input.start_after_failed_stage===false,"all previous failed scopes remain failed");
const predecessor=state.get("GlobalActual61:VerifiedPredecessor");
need(predecessor&&predecessor.schema==="heptatorch.main3908.global1071.Root-stage60-result.v1"&&predecessor.status==="PASS_NEW_STAGE_COMPLETE_CAPTURE"&&predecessor.scope==="global-root01-cold60-s006"&&predecessor.stage_index===6&&predecessor.logical_complete_originals===67&&predecessor.return_present===true&&predecessor.throw_present===false&&predecessor.secondary_errors===0&&input.predecessor_verification.blob_sha==="0767284e46203e0a5b740325cf88d647b5f71dbb"&&input.predecessor_verification.bytes===1611&&input.predecessor_verification.sha256==="c6626e30b91146b6d2907ed6ce55489f711d6dc34eae49415a0759c0ad70a14d"&&input.predecessor_publication==="a03d566508333b1231543fdc4c08ad49ebe629ca"&&SP.stringify(input.initial_previous_terminal)===SP.stringify(predecessor.complete_terminal)&&input.interrupted_root57_status==="UNKNOWN_AFTER_RUNTIME_REPLACEMENT","exact complete committed stage6 predecessor and unchanged old UNKNOWN scope");
need(!state.get(base+":Entered"),"once new finite invocation");state.set(base+":Entered",input);
let active=null;const sourceDelivery=[],sourceCap=CF(C,U,limits),toolsForController={};
for(const name of ["mcp__codex_apps__github_fetch_blob","mcp__codex_apps__github_create_blob"]){
toolsForController[name]=async args=>{
 need(active!==null,"no actual data tools during SOURCE preparation");
 const e={ordinal:active.events.length,tool:name,complete_request:args,return_present:false,throw_present:false,complete_return:undefined,complete_throw:undefined};active.events.push(e);
 try{const r=await tools[name](args);e.return_present=true;e.complete_return=r;active.cap.required("complete-original-stage-tool",e);return r;}
 catch(x){if(!e.return_present){e.throw_present=true;e.complete_throw=x;}else e.complete_capture_throw=x;active.cap.required("complete-tool-or-capture-failure",e);throw x;}
};
}
function makeInput(index,previous){return{schema:"heptatorch.main3908.global1071.segment-input.v1",execution_id:input.execution_prefix+"-s"+String(index).padStart(3,"0"),source_profile:input.source_profile,source_publication:input.source_publication,original_failure_publication:"4b90b7f6f4ad5497867945c72243896ef4fc1c76",stage_index:index,previous_terminal:previous,permit_new_scope_read_of_old_timeout819:false,execute_actual_saved_original_bytes:true};}
let prepared,previous=input.initial_previous_terminal,completed=[],firstFailure=null;
try{
 prepared=await Loader(input.source_profile,makeInput(7,previous),async(p,label)=>{const raw=await D.readSource(p,label);sourceDelivery.push({label,...p});return raw;},toolsForController,state);
 sourceCap.required("complete-original-SOURCE-preparation",prepared.SOURCE);sourceCap.required("complete-fixed-SOURCE-deliveries",sourceDelivery);
 need(prepared.SOURCE.status==="PASS_COMPLETE_SOURCE_SAVED_CONTEXT_AND_PENDING_ONLY"&&prepared.SOURCE.new_actual_data_reads===0&&prepared.SOURCE.new_STARTs===0,"original production loader SOURCE boundary");
 const sourceIO=IO(U,G,tools,state,base+":SourceFreeze"),sourceRaw=C.render(C.pack(sourceCap.snapshot())),f=await freeze(sourceRaw,root+"/"+input.execution_prefix+"/complete-SOURCE.capture.json",sourceIO,U,G,T);
 const sourcePub=await publish({capture_namespace:base+":SourcePublish",files:f.files,message:"Preserve complete repaired Global SOURCE preparation before explicit finite stages"});
 state.set(base+":SourcePublication",sourcePub);
 for(const index of input.ordered_stages){
  need(completed.length===index-7&&!firstFailure,"exact ordered continuation stages only after preceding success");
  const stageInput=makeInput(index,previous),ns=base+":"+stageInput.execution_id,path=root+"/"+stageInput.execution_id,cap=CF(C,U,limits),secondary=[];
  active={cap,events:[]};let controller,returnPresent=false,throwPresent=false,originalReturn,originalThrow,snapshot,returnGetter,throwGetter,report;
  try{
   controller=index===7?prepared:prepared.prepareAdditionalStage(stageInput);
   const go=controller.expectedGO(stageInput);
   need(go.complete_stage.index===index&&!go.complete_stage.requires_prior_timeout_reaccess&&go.permit_new_scope_read_of_old_timeout819===false,"no undeclared stage or old-timeout access");
   const io=IO(U,G,tools,state,ns+":AdmissionIO"),goRaw=SP.stringify(go),goPin=SP.pin(goRaw);
   const fi=await freeze(SP.stringify(stageInput),path+"/actual-input.json",io,U,G,T),fg=await freeze(goRaw,path+"/Root-GO.json",io,U,G,T);
   const admitted=await publish({capture_namespace:ns+":Admission",files:[...fi.files,...fg.files],message:"Authorize new Global stage "+index+" after exact predecessor terminal"});
   state.set(ns+":Admission",admitted);state.set(ns+":RootGO",goPin);D.progress({stage:index,phase:"EXPLICIT_GO_PUBLISHED",commit:admitted.commit});
   try{originalReturn=await controller.execute(stageInput,goPin);returnPresent=true;if(originalReturn!==undefined)state.set(ns+":CompleteOriginalReturn",originalReturn);}
   catch(e){originalThrow=e;throwPresent=true;}
   try{cap.required("complete-original-stage-return-or-throw",{return_present:returnPresent,throw_present:throwPresent,complete_return:originalReturn,complete_throw:originalThrow});}catch(e){secondary.push({phase:"result-capture",complete_throw:e});}
   try{returnGetter=controller.originalReturned();throwGetter=controller.originalThrown();cap.required("same-handle-original-getters",{returnGetter,throwGetter});}catch(e){secondary.push({phase:"same-handle-getters",complete_throw:e});}
   try{snapshot=controller.snapshot();cap.required("complete-same-handle-controller-snapshot",snapshot);}catch(e){secondary.push({phase:"same-handle-snapshot",complete_throw:e});}
  }catch(e){if(!throwPresent){originalThrow=e;throwPresent=true;}try{cap.required("complete-Root-stage-throw",e);}catch(x){secondary.push({phase:"Root-stage-throw-capture",complete_throw:x});}}
  cap.required("complete-stage-secondary-errors",secondary);
  const captureRaw=C.render(C.pack(cap.snapshot()));state.set(ns+":CompleteCaptureRaw",captureRaw);
  const io=IO(U,G,tools,state,ns+":CompletionIO"),fc=await freeze(captureRaw,path+"/complete-invocation.capture.json",io,U,G,T);
  const ok=returnPresent&&!throwPresent&&secondary.length===0&&originalReturn!==null&&typeof originalReturn==="object"&&originalReturn.status==="PASS_COMPLETE_SEMANTIC_SEGMENT_ONLY"&&snapshot.phase==="DONE"&&returnGetter.present===true&&throwGetter.present===false;
  const files=[...fc.files];let terminal=null;
  if(ok){const raw=SP.stringify(originalReturn.complete_terminal_body);SP.exact(raw,originalReturn.complete_terminal,"whole original terminal");const ft=await freeze(raw,path+"/original-complete-terminal.json",io,U,G,T);files.push(...ft.files);terminal=originalReturn.complete_terminal;}
  report={schema:"heptatorch.main3908.global1071.Root-stage61-result.v1",status:ok?"PASS_NEW_STAGE_COMPLETE_CAPTURE":"FAILED_THIS_NEW_STAGE_SCOPE",scope:stageInput.execution_id,stage_index:index,return_present:returnPresent,throw_present:throwPresent,complete_capture:fc.whole,complete_capture_storage:fc.storage,complete_terminal:terminal,complete_predecessor_terminal:previous,logical_complete_originals:ok?originalReturn.complete_terminal_body.logical_complete_originals:null,logical_new_originals:ok?originalReturn.complete_terminal_body.logical_new_originals:null,complete_fresh_original_ordinals:ok?originalReturn.complete_terminal_body.complete_fresh_original_ordinals:[],complete_bridge_rereads:ok?originalReturn.complete_terminal_body.complete_bridge_rereads:[],secondary_errors:secondary.length,old_Root53_status:"FAILED_THIS_NEW_STAGE_SCOPE",old_root01_status:"FAIL_COMPLETE_GLOBAL_RESULT_STORAGE",old_executor_restarted:false,old_interrupted_root57_status:"UNKNOWN_AFTER_RUNTIME_REPLACEMENT",native_Python_or_Torch_executed:false,global_qualification:"HOLD"};
  state.set(ns+":Result",report);const fr=await freeze(JSON.stringify(report,null,2)+"\n",path+"/result.json",io,U,G,T);files.push(...fr.files);
  const out=await publish({capture_namespace:ns+":Completion",files,message:ok?"Commit complete Global stage "+index+" and its verified next state":"Preserve complete failed new Global stage "+index});
  state.set(ns+":Publication",out);state.set(ns+":CompleteToolEvents",active.events);state.set(ns+":CompletionIO",io.audit());
  D.progress({stage:index,status:report.status,commit:out.commit,logical_complete_originals:report.logical_complete_originals});
  if(!ok){firstFailure={stage:index,scope:stageInput.execution_id,publication:out.commit};break;}
  previous=terminal;completed.push({stage:index,scope:stageInput.execution_id,publication:out.commit,terminal,logical_complete_originals:report.logical_complete_originals});
  state.set(base+":CompletedStages",completed);active=null;
  state.set(ns+":DurableOriginalCapture",{whole:fc.whole,storage:fc.storage,files:fc.files,publication:out.commit,complete_capture_and_terminal_committed:true});
  state.set(ns+":CompleteCaptureRaw",null);state.set(ns+":CompleteOriginalReturn",null);state.set(ns+":CompleteToolEvents",null);
 }
 const result={schema:"heptatorch.main3908.global1071.Root-finite-stages61-result.v1",status:firstFailure?"STOPPED_AT_COMPLETE_CAPTURED_NEW_STAGE_FAILURE":"PASS_DECLARED_FINITE_STAGES_ONLY",ordered_stages:input.ordered_stages,complete_stages:completed,first_failure:firstFailure,last_terminal:previous,automatic_retry:false,undeclared_next_stage_started:false,old_failed_scopes_unchanged:true,old_interrupted_root57_status:"UNKNOWN_AFTER_RUNTIME_REPLACEMENT",global_qualification:"HOLD"};
 state.set(base+":Result",result);return result;
}catch(e){
 const cap=CF(C,U,limits);cap.required("complete-finite-Root-primary-throw",e);cap.required("complete-finite-Root-progress",{completed,firstFailure,previous,sourceDelivery});if(active)cap.required("complete-retained-active-stage-tools",active.events);
 state.set(base+":CompleteOuterFailure",C.render(C.pack(cap.snapshot())));throw e;
}
}
