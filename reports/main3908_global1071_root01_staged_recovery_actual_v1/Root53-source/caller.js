async function runRootGlobalBridge53(input,D){
"use strict";
const {U,T,G,J,C,CF,Loader,SP,IO,state,tools,freeze,publish}=D;
function need(v,m){if(!v)throw Error("Root global bridge53: "+m);}
need(input.scope==="global-root01-stage000-root53"&&input.stage_index===0&&input.source_publication==="e8108e0469f099b15f43adcaa3d9e68725a32899","exact new published SOURCE bridge scope");
need(input.execute_actual_saved_original_bytes===true&&input.previous_terminal===null&&input.permit_new_scope_read_of_old_timeout819===false,"only the declared first bridge with no old timeout access");
const ns="GlobalActual53:"+input.scope,root="reports/main3908_global1071_root01_staged_recovery_actual_v1/"+input.scope,limits={maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096},cap=CF(C,U,limits),events=[],sourceReads=[];
need(!state.get(ns+":Entered"),"once-only new Root stage launcher");
state.set(ns+":Entered",{scope:input.scope,original_executor_restarted:false});
const safeTools={};
for(const name of ["mcp__codex_apps__github_fetch_blob","mcp__codex_apps__github_create_blob"]){
safeTools[name]=async args=>{
 const e={ordinal:events.length,tool:name,complete_request:args,return_present:false,throw_present:false,complete_return:undefined,complete_throw:undefined};events.push(e);
 try{const r=await tools[name](args);e.return_present=true;e.complete_return=r;cap.required("complete-original-stage-tool-event",e);return r;}
 catch(x){if(!e.return_present){e.throw_present=true;e.complete_throw=x;}else e.complete_capture_throw=x;cap.required("complete-stage-tool-or-capture-throw",e);throw x;}
};
}
const stageInput={schema:"heptatorch.main3908.global1071.segment-input.v1",execution_id:input.scope,source_profile:input.source_profile,source_publication:input.source_publication,original_failure_publication:"4b90b7f6f4ad5497867945c72243896ef4fc1c76",stage_index:0,previous_terminal:null,permit_new_scope_read_of_old_timeout819:false,execute_actual_saved_original_bytes:true};
let prepared,returnPresent=false,throwPresent=false,originalReturn,originalThrow,originalReturnGetter,originalThrowGetter,controllerSnapshot;
const secondary=[];
try{
 prepared=await Loader(input.source_profile,stageInput,async(p,label)=>{const raw=await D.readSource(p,label);sourceReads.push({label,...p});return raw;},safeTools,state);
 cap.required("complete-original-SOURCE-preparation",prepared.SOURCE);
 const go=prepared.expectedGO(stageInput),goRaw=SP.stringify(go),goPin=SP.pin(goRaw);
 need(go.complete_stage.index===0&&go.complete_stage.phase==="bridge"&&go.complete_stage.complete_original_operations.length===0&&go.complete_stage.explicit_bridge_rereads.map(x=>x.ordinal).join(",")==="1001,935","unchanged exact two bridge rereads only");
 const io=IO(U,G,tools,state,ns+":RootAdmissionIO");
 const inputF=await freeze(SP.stringify(stageInput),root+"/actual-input.json",io,U,G,T),goF=await freeze(goRaw,root+"/Root-GO.json",io,U,G,T);
 const admission=await publish({capture_namespace:ns+":Admission",files:[...inputF.files,...goF.files],message:"Authorize new Global stage0 from saved semantic checkpoint without restarting old scope"});
 state.set(ns+":Admission",admission);state.set(ns+":RootGO",goPin);
 try{originalReturn=await prepared.execute(stageInput,goPin);returnPresent=true;state.set(ns+":CompleteOriginalReturn",originalReturn);}
 catch(e){originalThrow=e;throwPresent=true;state.set(ns+":OriginalThrowPresent",true);}
 try{cap.required("complete-original-stage-result",{return_present:returnPresent,throw_present:throwPresent,complete_return:originalReturn,complete_throw:originalThrow});}catch(e){secondary.push({phase:"Root result capture",original_throw:e});}
 try{originalReturnGetter=prepared.originalReturned();originalThrowGetter=prepared.originalThrown();cap.required("same-handle-original-getters",{originalReturnGetter,originalThrowGetter});}catch(e){secondary.push({phase:"same-handle-original-getters",original_throw:e});}
 try{controllerSnapshot=prepared.snapshot();cap.required("complete-same-handle-controller-snapshot",controllerSnapshot);}catch(e){secondary.push({phase:"same-handle-snapshot",original_throw:e});}
}catch(e){if(!throwPresent){originalThrow=e;throwPresent=true;}try{cap.required("complete-Root-launcher-throw",e);}catch(x){secondary.push({phase:"Root launcher throw capture",original_throw:x});}}
finally{
 state.set(ns+":CompleteSourceReads",sourceReads);
 state.set(ns+":CompleteToolEvents",events);
 cap.required("complete-secondary-capture-errors",secondary);
 cap.required("complete-SOURCE-read-ledger",sourceReads);
 const raw=C.render(C.pack(cap.snapshot()));state.set(ns+":CompleteCaptureRaw",raw);
 const io=IO(U,G,tools,state,ns+":FinalFreeze");
 const captured=await freeze(raw,root+"/complete-invocation.capture.json",io,U,G,T);
 const success=returnPresent&&!throwPresent&&secondary.length===0&&originalReturn.status==="PASS_COMPLETE_SEMANTIC_SEGMENT_ONLY"&&controllerSnapshot.phase==="DONE"&&originalReturnGetter.present===true&&originalThrowGetter.present===false;
 const report={schema:"heptatorch.main3908.global1071.Root-stage53-result.v1",status:success?"PASS_NEW_STAGE0_COMPLETE_CAPTURE":"FAILED_THIS_NEW_STAGE_SCOPE",scope:input.scope,return_present:returnPresent,throw_present:throwPresent,complete_capture:captured.whole,capture_storage:captured.storage,complete_terminal:success?originalReturn.complete_terminal:null,stage_index:0,complete_stage_count:success?1:0,logical_complete_originals:success?originalReturn.complete_terminal_body.logical_complete_originals:null,logical_new_originals:success?originalReturn.complete_terminal_body.logical_new_originals:null,bridge_original_ordinals:success?originalReturn.complete_terminal_body.complete_bridge_rereads:[],secondary_errors:secondary.length,old_root01_status:"FAIL_COMPLETE_GLOBAL_RESULT_STORAGE",old_executor_restarted:false,next_stage_started:false,native_Python_or_Torch_executed:false,global_qualification:"HOLD"};
 state.set(ns+":Result",report);
 const r=await freeze(JSON.stringify(report,null,2)+"\n",root+"/result.json",io,U,G,T);
 let terminal=null;if(success){const terminalRaw=SP.stringify(originalReturn.complete_terminal_body);SP.exact(terminalRaw,originalReturn.complete_terminal,"same complete original terminal");terminal=await freeze(terminalRaw,root+"/original-complete-terminal.json",io,U,G,T);}
 const rows=[...captured.files,...r.files,...(terminal?terminal.files:[])];
 const out=await publish({capture_namespace:ns+":Completion",files:rows,message:success?"Preserve complete Global stage0 result and exact next semantic state":"Preserve complete failed new Global stage0 invocation"});
 state.set(ns+":Publication",out);state.set(ns+":FinalFreezeIO",io.audit());
}
return state.get(ns+":Result");
}
