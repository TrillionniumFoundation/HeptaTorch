async function reviewRootGlobalStages57Models(program,baseInput,predecessor,D){
"use strict";
const {U,T,G,J,C,CF,SP}=D,run=new Function(program+";return runRootGlobalStages57;")(),cases=[];
const specs=[{name:"all_three_success"},{name:"failure_stage3",fail:3},{name:"failure_stage4",fail:4},{name:"failure_stage5",fail:5},{name:"throw_null",fail:3,throw_kind:"null"},{name:"throw_undefined",fail:3,throw_kind:"undefined"},{name:"return_null",return_kind:"null"},{name:"return_undefined",return_kind:"undefined"},{name:"wrong_predecessor",bad:"predecessor"},{name:"wrong_order",bad:"order"},{name:"wrong_scope",bad:"scope"},{name:"duplicate_scope",bad:"duplicate"},{name:"SOURCE_must_not_call_data_tools",source_tool_attempt:true}];
for(const spec of specs){
 const input=JSON.parse(JSON.stringify(baseInput)),values=new Map([["GlobalActual55:Result",predecessor]]),events=[],controllers=[],state={get:k=>values.get(k),set:(k,v)=>values.set(k,v)};
 if(spec.bad==="predecessor")input.initial_previous_terminal.sha256="0".repeat(64);
 if(spec.bad==="order")input.ordered_stages=[3,5];
 if(spec.bad==="scope")input.execution_prefix="wrong";
 if(spec.bad==="duplicate")values.set("GlobalActual57:Entered",{already_entered:true});
 let actualToolStubs=0;
 const fakeTools={mcp__codex_apps__github_fetch_blob:async a=>{actualToolStubs++;events.push({kind:"NON_NATIVE_tool_stub",args:a});return{model_only:true,original_data:false};},mcp__codex_apps__github_create_blob:async()=>{throw Error("unexpected model create");}};
 function makeController(si,wrapped){
  const index=si.stage_index;let phase="SOURCE_ONLY",returned=false,thrown=false,returnValue,throwValue,terminal=null;
  const c={
   expectedGO:()=>({complete_stage:{index,requires_prior_timeout_reaccess:false},permit_new_scope_read_of_old_timeout819:false,model_only:true}),
   execute:async()=>{
    events.push({kind:"execute",index});
    try{
     await wrapped.mcp__codex_apps__github_fetch_blob({model_only:true,stage_index:index});
     if(spec.fail===index){if(spec.throw_kind==="null")throw null;if(spec.throw_kind==="undefined")throw undefined;throw Error("finite NON_NATIVE stage failure "+index);}
     if(index===3&&spec.return_kind){returned=true;returnValue=spec.return_kind==="null"?null:undefined;phase="DONE";return returnValue;}
     const body={model_only:true,logical_complete_originals:55+(index-2)*3,logical_new_originals:3,complete_fresh_original_ordinals:[index*3,index*3+1,index*3+2],complete_bridge_rereads:[]};
     terminal=SP.pin(SP.stringify(body));returnValue={status:"PASS_COMPLETE_SEMANTIC_SEGMENT_ONLY",complete_terminal_body:body,complete_terminal:terminal};
     returned=true;phase="DONE";return returnValue;
    }catch(e){thrown=true;throwValue=e;phase="FAILED";throw e;}
   },
   originalReturned:()=>({present:returned,value:returnValue}),
   originalThrown:()=>({present:thrown,value:throwValue}),
   snapshot:()=>({phase,last_complete_terminal:terminal?{terminalPin:terminal}:null})
  };controllers.push({index,c});return c;
 }
 const Loader=async(profile,si,read,wrapped)=>{
  events.push({kind:"SOURCE_loader",index:si.stage_index});
  if(spec.source_tool_attempt)await wrapped.mcp__codex_apps__github_fetch_blob({model_only:true,forbidden_during_SOURCE:true});
  let current=makeController(si,wrapped),index=si.stage_index;
  const first=current;
  return{...first,SOURCE:{status:"PASS_COMPLETE_SOURCE_SAVED_CONTEXT_AND_PENDING_ONLY",new_actual_data_reads:0,new_STARTs:0,model_only:true},
   prepareAdditionalStage:next=>{const previous=current.snapshot();if(previous.phase!=="DONE"||next.stage_index!==index+1||SP.stringify(next.previous_terminal)!==SP.stringify(previous.last_complete_terminal.terminalPin))throw Error("model exact predecessor and adjacent stage");events.push({kind:"next_controller",index:next.stage_index});index=next.stage_index;current=makeController(next,wrapped);return current;}
  };
 };
 const fakeFreeze=async(raw,path)=>({whole:SP.pin(raw),storage:"EXPLICIT_NON_NATIVE_MEMORY_ONLY",path,files:[]});
 let publications=0;
 const deps={U,T,G,J,C,CF,SP,state,tools:fakeTools,Loader,IO:()=>({audit:()=>[]}),freeze:fakeFreeze,publish:async p=>{publications++;events.push({kind:"publish",namespace:p.capture_namespace,message:p.message});return{commit:"EXPLICIT_NON_NATIVE_COMMIT_"+publications};},readSource:async()=>{throw Error("unexpected model SOURCE read");},progress:p=>events.push({kind:"progress",value:p})};
 let output,throwPresent=false,error;
 try{output=await run(input,deps);}catch(e){throwPresent=true;error=e;}
 const attempted=events.filter(x=>x.kind==="execute").map(x=>x.index),completed=output?.complete_stages?.map(x=>x.stage)||[];
 const expectedAttempted=spec.bad||spec.source_tool_attempt?[]:spec.fail?[3,4,5].filter(x=>x<=spec.fail):spec.return_kind?[3]:[3,4,5];
 const expectedCompleted=spec.bad||spec.source_tool_attempt||spec.return_kind?[]:spec.fail?[3,4,5].filter(x=>x<spec.fail):[3,4,5];
 function need(v,m){if(!v)throw Error("NON_NATIVE "+spec.name+": "+m);}
 need(JSON.stringify(attempted)===JSON.stringify(expectedAttempted),"no skipped, repeated or undeclared stage");
 need(JSON.stringify(completed)===JSON.stringify(expectedCompleted),"only complete predecessors admitted");
 need(actualToolStubs===expectedAttempted.length,"no data callback during SOURCE or rejected input");
 if(spec.bad||spec.source_tool_attempt)need(throwPresent&&publications===0,"pre-admission refusal");
 else if(spec.fail||spec.return_kind){
  need(!throwPresent&&output.status==="STOPPED_AT_COMPLETE_CAPTURED_NEW_STAGE_FAILURE","finite complete failure result");
  const failed=spec.fail||3,ns="GlobalActual57:"+input.execution_prefix+"-s"+String(failed).padStart(3,"0");
  need(typeof values.get(ns+":CompleteCaptureRaw")==="string","complete same-handle failure capture");
  need(values.get(ns+":Result").status==="FAILED_THIS_NEW_STAGE_SCOPE","failed result preserved");
 }else need(!throwPresent&&output.status==="PASS_DECLARED_FINITE_STAGES_ONLY"&&publications===7,"three successful complete stages");
 cases.push({name:spec.name,status:"PASS_EXPLICIT_NON_NATIVE_MODEL",attempted,completed,publications,tool_stubs:actualToolStubs,original_remote_tool_calls:0,throw_present:throwPresent,outer_capture_preserved:values.has("GlobalActual57:CompleteOuterFailure"),events});
}
return{schema:"heptatorch.Root.GlobalStages57.NON_NATIVE-schedule-models.v1",status:"PASS_EXPLICIT_NON_NATIVE_MODELS",models:cases.length,cases,actual_original_data_reads:0,actual_STARTs:0,actual_ref_writes:0,actual_native_execution:false};
}