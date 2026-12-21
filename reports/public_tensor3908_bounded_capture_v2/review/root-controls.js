async function runTensor188CaptureV2RootCallerModels(E){
"use strict";
const{U,T,G,J,C,callerSource,captureSource,captureGitSource,fixedInput}=E,checks=[],models=[],failures=[];
const need=(x,m)=>{if(!x)throw Error("capture v2 Root NON_NATIVE: "+m);checks.push(m);};
const full=raw=>({blob_sha:G(raw),...U.identity(raw)}),render=v=>JSON.stringify(v,null,2)+"\n";
const caller=new Function(callerSource+";return executeTensor188BoundedCaptureV2Root;")();
const prepareSource='async function prepareTensor188FiniteCoordinator(input,readSource,Graph){return readSource.prepare(input,Graph);}';
async function runCase(spec){
 const bodies=new Map(),events=[],stateData=new Map([["branch","hia/continuation-20261215"],["dev_head","a".repeat(40)],["dev_tree","b".repeat(40)]]),retained=Object.create(null);
 const count=spec.count??1,first=spec.first??4,seq=Array.from({length:count},(_,i)=>first+i),scope="tensor3908-segment-"+String(first).padStart(3,"0")+"-"+String(first+count-1).padStart(3,"0")+"-capture-v2";
 let commits=0,prepareCalls=0,memberCalls=0,ioWrites=0,handle=null,capturedGraph=null,stateThrown=false,rootIO;
 const originalThrow=spec.originalThrow,hasOriginalThrow=Object.hasOwn(spec,"originalThrow");
 const state={get:k=>stateData.get(k),set:(k,v)=>{
  if(spec.failPrimaryState&&!stateThrown&&k.endsWith(":CompletePrimary")){stateThrown=true;throw originalThrow;}
  if(spec.failFinally&&k.endsWith(":LastStage"))throw false;
  stateData.set(k,v);return v;
 }};
 const saveBody=(path,raw)=>{const p=full(raw);bodies.set(p.blob_sha,raw);events.push({kind:"MODEL_WRITE_COMPLETE_TEXT",path,pin:p,raw});return{path,...p};};
 rootIO={async publish(path,raw,p){ioWrites++;if(spec.throwFirstCapturePut&&path.includes(".graph-v2/")&&ioWrites===1)throw originalThrow;const row=saveBody(path,raw);need(JSON.stringify(full(raw))===JSON.stringify(p),"model whole expected object");return{...row,complete_remote_readback_verified:true};},async read(p,label){events.push({kind:"MODEL_READ",pin:p,label});if(!bodies.has(p.blob_sha))throw Error("model missing capture");return bodies.get(p.blob_sha);},audit:()=>({schema:"EXPLICIT_NON_NATIVE_FAKE_IO",complete_events:events,quarantined:false})};
 const freeze=async(raw,path)=>({files:[saveBody(path,raw)]});
 const publish=async request=>{
  const commit=(++commits).toString(16).padStart(40,"c"),tree=commits.toString(16).padStart(40,"d");
  const out={status:"PASS_PUBLISHED_AND_COMPLETE_TREE_VERIFIED",parent:request.parent,parent_tree:request.parent_tree,commit,tree,complete_roster:request.files};
  state.set("dev_head",commit);state.set("dev_tree",tree);events.push({kind:"MODEL_POST_TREE",complete_proof:out});return out;
 };
 const readSource=async p=>render({explicit_NON_NATIVE_parent_raw:true,pin:p});
 readSource.prepare=async(input,Graph)=>{
  prepareCalls++;capturedGraph=Graph;
  const source={actual_tools:0,actual_member_decodes:0,actual_payload_reads:0,ref_writes:0,model:true};
  return{source,capture_store:Graph,template:(request,parentRaw)=>{const value={schema:"EXPLICIT_NON_NATIVE_GO",ordered_members:seq,complete_parent_raws:parentRaw},raw=render(value);return{status:"SOURCE_TEMPLATE_REQUIRES_ROOT_PUBLISHED_GO_AND_START",complete_starting_parent:{next_member:first},complete_GO:{value,raw,pin:full(raw)}};},START:(go,pin,pub)=>{const value={schema:"EXPLICIT_NON_NATIVE_START",go,pin,pub},raw=render(value);return{value,raw,pin:full(raw)};},open:(request,parentRaw,environment)=>{
   let result,done=[];handle={status:()=>({complete_member_ordinals:done.slice(),explicit_NON_NATIVE:true}),async run(actual){
    memberCalls++;if(spec.memberThrows)throw originalThrow;
    const data={value:-0,unsafe:9007199254740992};data.self=data;
    const frontier=Graph.capture({explicit_NON_NATIVE:true,data},"NON_NATIVE_ROOT_FRONTIER");
    done=seq.slice();result={status:"PASS_EXPLICIT_FINITE_MEMBER_SEQUENCE_CHECKPOINTS_AND_DRIVER_CAPTURES_COMMITTED",complete_completed_members:done.map(member_ordinal=>({member_ordinal})),complete_final_control_frontier:{member_ordinal:seq[seq.length-1],raw:frontier.raw,pin:frontier.pin},complete_next_parent:{model:true},data};
    environment.state.set("dev_head",state.get("dev_head"));return result;
   },captureLastInvocation(){if(spec.captureThrows)throw originalThrow;const packet=Graph.capture({explicit_NON_NATIVE:true,complete_original_result:result??null},"NON_NATIVE_ROOT_INVOCATION");return{complete_raw:packet.raw,complete_identity:packet.pin};},getLastInvocationCapture:()=>({complete_last_capture_attempt:{complete_data_packet:{model:true,originalThrow},complete_capture_throw:{present:true,value:originalThrow}}})};return handle;
  }};
 };
 const p={blob_sha:"e".repeat(40),bytes:3,sha256:"f".repeat(64)},sourcePublication="3".repeat(40),input={...fixedInput,source_publications:{single_member:sourcePublication,coordinator:sourcePublication}};
 let returned=false,result,threw=false,thrown;
 const D={U,T,G,J,C,tools:{},state,freeze,makeIO:()=>rootIO,publish,readSource,prepareSource,sourceInput:input,orderedRequest:{schema:"heptatorch.public.tensor3908.finite-ordered-request.v2",coordinator_scope:scope,ordered_members:seq,starting_parent:{checkpoint:p,member_index:p,post_ref_proof:p},old_execution_status:"UNKNOWN",automatic_retry:false,automatic_resume:false},sourcePublication,callerPin:full(callerSource),retained,captureSource,captureGitSource,progress:()=>{if(spec.failProgress)throw null;}};
 try{result=await caller(D);returned=true;}catch(e){threw=true;thrown=e;failures.push({label:spec.label,type:e===null?"null":typeof e,undefined:e===undefined,negative_zero:Object.is(e,-0),name:e?.name??null,message:e?.message??null,complete_stack:e?.stack??null});}
 const local=retained.complete_local;
 if(spec.expectReject){
  need(threw,"model Root rejects "+spec.label);
  if(spec.expectExact)need(Object.is(thrown,originalThrow)&&Object.is(retained.complete_original_Root_throw.value,originalThrow),"original Root throw retained and rethrown exactly "+spec.label);
  if(spec.expectNoPrepare)need(prepareCalls===0&&memberCalls===0,"bad sequence refused before any modeled prepare/member "+spec.label);
 }else{
  need(returned&&!threw,"model Root returns complete record "+spec.label);
  if(spec.memberThrows||spec.captureThrows)need(result.status!=="PASS_COMPLETE_AUTHORIZED_BOUNDED_MEMBER_SEQUENCE_AND_FINAL_CAPTURES","modeled primary or capture failure never becomes PASS "+spec.label);
  else need(result.status==="PASS_COMPLETE_AUTHORIZED_BOUNDED_MEMBER_SEQUENCE_AND_FINAL_CAPTURES"&&result.cumulative_members_confirmed===first+count&&result.authorized_last===first+count-1,"exact modeled final frontier/count "+spec.label);
  need(result.capture_format==="BOUNDED_GRAPH_V2"&&result.old_complete_capture_identity===null&&result.complete_Root_control_before_terminal,"explicit root graph and complete pre-terminal control capture "+spec.label);
  for(const pin of [result.complete_primary,result.complete_capture_call,result.complete_invocation,result.complete_final_control_frontier,result.complete_Root_control_before_terminal].filter(Boolean)){
   const raw=bodies.get(pin.blob_sha);need(typeof raw==="string","complete modeled root manifest exists "+spec.label);
   const restored=await capturedGraph.restore({raw,pin},async p=>{need(bodies.has(p.blob_sha),"all declared root graph objects saved");return bodies.get(p.blob_sha);});
   need(restored.complete_logical_reconstruction,"entire modeled stored root restores "+spec.label);
  }
 }
 if(spec.failProgress)need(local.secondary.some(x=>x.stage==="progress-notification"&&x.complete_original_throw===null),"progress throw retained separately "+spec.label);
 if(spec.failFinally)need(local.secondary.some(x=>x.stage==="finally-stage-state"&&x.complete_original_throw===false),"finally throw retained separately "+spec.label);
 if(spec.memberThrows)need(local.primary.throw_present&&Object.is(local.primary.complete_original_throw,originalThrow),"exact modeled original member throw preserved "+spec.label);
 need(!retained.complete_original_Root_throw.present||threw,"Root failure presence cannot claim success");
 return{label:spec.label,status:"PASS_EXPLICIT_NON_NATIVE",modeled_sequence:seq,returned,threw,result:returned?result:null,prepareCalls,memberCalls,complete_model_body_roster:[...bodies].map(([blob_sha,raw])=>({blob_sha,...U.identity(raw)})),complete_model_publications:local.publications,complete_secondary:local.secondary.map(x=>({stage:x.stage,type:x.complete_original_throw===null?"null":typeof x.complete_original_throw,negative_zero:Object.is(x.complete_original_throw,-0),name:x.complete_original_throw?.name??null,message:x.complete_original_throw?.message??null})),actual_Git_calls:0,actual_member_or_payload_calls:0};
}
for(const spec of [
 {label:"one-member4",first:4,count:1},
 {label:"bounded-members4-through7",first:4,count:4},
 {label:"terminal-member187",first:187,count:1},
 {label:"old-member3-refused",first:3,count:1,expectReject:true,expectNoPrepare:true},
 {label:"fifth-member-refused",first:4,count:5,expectReject:true,expectNoPrepare:true},
 {label:"member-null-primary",memberThrows:true,originalThrow:null},
 {label:"capture-undefined",captureThrows:true,originalThrow:undefined},
 {label:"Root-state-negative-zero-plus-secondary",failPrimaryState:true,originalThrow:-0,expectReject:true,expectExact:true,failProgress:true,failFinally:true},
 {label:"Root-page-write-undefined",throwFirstCapturePut:true,originalThrow:undefined,expectReject:true,expectExact:true,failFinally:true}
])models.push(await runCase(spec));
return{schema:"heptatorch.tensor188.capture-v2.root-caller-models.v1",status:"PASS_EXPLICIT_NON_NATIVE_ROOT_CALLER_BOUNDARY_MODELS",checks:checks.length,complete_checks:checks,models:models.length,complete_models:models,complete_engine_failures:failures,real_SOURCE_prepare_replayed_elsewhere:true,modeled_parent_or_native_success_not_qualification:true,actual_tools_members_payloads_refs:0};
}
