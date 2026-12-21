async function reviewOwners61Schedule(program,input,receipt,D){
 const {U,T,G,J,C,CF,SP}=D,run=new Function(program+";return runRootGlobalStages61;")(),results=[];
 for(const spec of [{name:"all_success"},{name:"throw_undefined_stage7",fail:7},{name:"fail_stage8",fail:8},{name:"undefined_return_stage7",badReturn:true},{name:"mismatched_saved_terminal",badReceipt:true},{name:"SOURCE_data_call_refused",sourceCall:true}]){
  const I=JSON.parse(JSON.stringify(input)),m=new Map([["GlobalActual61:VerifiedPredecessor",receipt]]),state={get:k=>m.get(k),set:(k,v)=>{if(v===undefined)throw Error("NON_NATIVE host store refuses undefined");return m.set(k,v);}},events=[];let calls=0,pubs=0;
  if(spec.badReceipt)I.initial_previous_terminal.sha256="0".repeat(64);
  function controller(si,wrapped){let phase="SOURCE",returned=false,thrown=false,value,error,p=null;const n=si.stage_index;return{
   expectedGO:()=>({complete_stage:{index:n,requires_prior_timeout_reaccess:false},permit_new_scope_read_of_old_timeout819:false,NON_NATIVE:true}),
   execute:async()=>{events.push(n);try{await wrapped.mcp__codex_apps__github_fetch_blob({NON_NATIVE:true,index:n});if(spec.fail===n){if(n===7)throw undefined;throw Error("NON_NATIVE finite phase failure");}
    if(spec.badReturn&&n===7){phase="DONE";returned=true;return undefined;}
    const body={logical_complete_originals:67+3*(n-6),logical_new_originals:3,complete_fresh_original_ordinals:[n],complete_bridge_rereads:[],NON_NATIVE:true};p=SP.pin(SP.stringify(body));value={status:"PASS_COMPLETE_SEMANTIC_SEGMENT_ONLY",complete_terminal_body:body,complete_terminal:p};returned=true;phase="DONE";return value;
   }catch(e){thrown=true;error=e;phase="FAILED";throw e;}},
   originalReturned:()=>({present:returned,value}),originalThrown:()=>({present:thrown,value:error}),snapshot:()=>({phase,last_complete_terminal:p?{terminalPin:p}:null})};}
  const Loader=async(profile,si,read,wrapped)=>{if(spec.sourceCall)await wrapped.mcp__codex_apps__github_fetch_blob({forbidden_SOURCE_call:true});let active=controller(si,wrapped),n=si.stage_index;const first=active;return{...first,SOURCE:{status:"PASS_COMPLETE_SOURCE_SAVED_CONTEXT_AND_PENDING_ONLY",new_actual_data_reads:0,new_STARTs:0,NON_NATIVE:true},prepareAdditionalStage:next=>{const prior=active.snapshot();if(prior.phase!=="DONE"||next.stage_index!==n+1||SP.stringify(next.previous_terminal)!==SP.stringify(prior.last_complete_terminal.terminalPin))throw Error("exact NON_NATIVE predecessor");n=next.stage_index;active=controller(next,wrapped);return active;}};};
  const tools={mcp__codex_apps__github_fetch_blob:async()=>{calls++;return{NON_NATIVE:true};},mcp__codex_apps__github_create_blob:async()=>{throw Error("unexpected NON_NATIVE create");}};
  const freeze=async(raw,path)=>({whole:SP.pin(raw),storage:"NON_NATIVE_MEMORY_ONLY",files:[{path,...SP.pin(raw)}]});
  let out,hasThrow=false;try{out=await run(I,{U,T,G,J,C,CF,SP,Loader,state,tools,freeze,IO:()=>({audit:()=>({NON_NATIVE:true})}),publish:async()=>({commit:"NON_NATIVE_"+(++pubs)}),readSource:async()=>{throw Error("unexpected NON_NATIVE SOURCE read");},progress:()=>{}});}catch(e){hasThrow=true;}
  const attempted=spec.badReceipt||spec.sourceCall?[]:spec.badReturn?[7]:spec.fail?[7,8,9,10,11].filter(x=>x<=spec.fail):[7,8,9,10,11],completed=spec.badReceipt||spec.sourceCall||spec.badReturn?[]:spec.fail?[7,8,9,10,11].filter(x=>x<spec.fail):[7,8,9,10,11];
  function need(v,s){if(!v)throw Error(spec.name+": "+s);}
  need(JSON.stringify(events)===JSON.stringify(attempted),"exact attempt order and no undeclared next stage");need(calls===attempted.length,"no SOURCE or rejected-input data callback");
  if(spec.badReceipt||spec.sourceCall)need(hasThrow&&pubs===0,"pre-admission refusal");else{need(!hasThrow&&JSON.stringify(out.complete_stages.map(x=>x.stage))===JSON.stringify(completed),"only complete prior stages");
   for(const n of completed){const ns="GlobalActual61:"+I.execution_prefix+"-s"+String(n).padStart(3,"0");need(m.get(ns+":CompleteCaptureRaw")===null&&m.get(ns+":CompleteOriginalReturn")===null&&m.get(ns+":CompleteToolEvents")===null&&m.get(ns+":DurableOriginalCapture")?.complete_capture_and_terminal_committed===true,"success cache released only after durable complete phase");}
   if(spec.fail||spec.badReturn){const n=spec.fail||7,ns="GlobalActual61:"+I.execution_prefix+"-s"+String(n).padStart(3,"0");need(out.status==="STOPPED_AT_COMPLETE_CAPTURED_NEW_STAGE_FAILURE"&&typeof m.get(ns+":CompleteCaptureRaw")==="string"&&!m.has(ns+":DurableOriginalCapture"),"failed stage full original capture retained");}
   else need(out.status==="PASS_DECLARED_FINITE_STAGES_ONLY"&&out.complete_stages.at(-1).logical_complete_originals===82,"full finite five-stage model");
  }
  results.push({name:spec.name,status:"PASS_EXPLICIT_NON_NATIVE_MODEL",attempted:events,completed,tool_stubs:calls,publications:pubs,actual_original_data_reads:0,actual_ref_writes:0});
 }
 return{schema:"heptatorch.Root.owners61.NON_NATIVE-order-and-retention.v1",status:"PASS_EXPLICIT_NON_NATIVE_MODELS",models:results.length,results,actual_native:false,original_payload_reads:0,actual_ref_writes:0};
}