async function executeTensor188BoundedCaptureV2Root(D){
"use strict";
const{U,T,G,J,C,CF,tools,state,freeze,makeIO,publish,readSource,prepareSource,sourceInput,orderedRequest,sourcePublication,callerPin}=D;
let ns="TensorFiniteCaptureV2-unbound",prefix="reports/public_tensor_main3908_finite_member_coordinator_v1/actual-segments-v2/unbound",requestedFirst=null,requestedLast=null,requestedCount=0;
const need=(v,m)=>{if(!v)throw Error("Root Tensor188 finite: "+m);},full=raw=>({blob_sha:G(raw),...U.identity(raw)}),render=v=>JSON.stringify(v,null,2)+"\n";
let Graph=null;
const cap=value=>{need(Graph!==null,"new SOURCE-bound complete capture store");return Graph.capture(value,"complete-original-Root-finite-value-v2");};
const local={stage:"SOURCE_PREPARATION",primary:{return_present:false,throw_present:false,complete_original_return:undefined,complete_original_throw:undefined},capture_primary:{return_present:false,throw_present:false,complete_original_return:undefined,complete_original_throw:undefined},publications:[],complete_paged_capture_storage:[],complete_publication_normalizations:[],completed_members_observed:0,secondary:[]};
const retained=D.retained;
need(retained&&Object.getPrototypeOf(retained)===null&&Object.isExtensible(retained)&&Object.keys(retained).length===0,"fresh caller-owned null-prototype retention object");
retained.complete_local=local;retained.complete_original_Root_throw={present:false,value:undefined};retained.complete_original_handle=null;retained.complete_original_capture_failure_getter=null;
let io=null,prepared=null,handle=null,completeGetterAfterCaptureFailure=null;
function secondary(stage,value){local.secondary.push({stage,original_throw_present:true,complete_original_throw:value});}
function progress(value){if(D.progress)try{D.progress(value);}catch(e){secondary("progress-notification",e);}}
async function save(raw,path){return freeze(raw,path,io,U,G,T);}
async function saveCapture(packet,path){
 Graph.verifyRoot(packet.raw,packet.pin);
 const durable=await Graph.persist(packet,path+".graph-v2",async(file,raw,p)=>{
  const r=await io.publish(file,raw,p);need(r.complete_remote_readback_verified===true&&JSON.stringify({blob_sha:r.blob_sha,bytes:r.bytes,sha256:r.sha256})===JSON.stringify(p),"whole root capture object publication");return{path:file,...p};
 },async(p,label)=>io.read(p,label));
 local.complete_paged_capture_storage.push(durable);const root=await save(packet.raw,path);
 return{files:[...durable.rows,...root.files],complete_graph:durable};
}
async function commit(files,label,message){
 const paths=new Map();for(const row of files){const previous=paths.get(row.path);need(!previous||JSON.stringify(previous)===JSON.stringify(row),"only exact duplicate graph paths may share one transaction");if(!previous)paths.set(row.path,row);}
 const exactFiles=[...paths.values()];local.complete_publication_normalizations.push({label,complete_original_ordered_rows:files,complete_distinct_ordered_rows:exactFiles});files=exactFiles;
 const out=await publish({parent:state.get("dev_head"),parent_tree:state.get("dev_tree"),branch:state.get("branch"),capture_namespace:ns+":Publish:"+label,files,require_all_paths_new:true,message},tools,state,U,G);
 local.publications.push({label,commit:out.commit,tree:out.tree,parent:out.parent});return out;
}
try{
 const graphSource=D.captureSource,gitSource=D.captureGitSource;
 need(typeof graphSource==="string"&&JSON.stringify(full(graphSource))===JSON.stringify({"blob_sha":"f4052da9c30ab032f11ed01bcba6f736aa319ff8","bytes":42205,"sha256":"560818b0241cc4f79d2f82c72aa562c0819bb803e735676cf0f7f1cdf20ce6d8"}),"exact reviewed new capture SOURCE bytes");
 need(typeof gitSource==="string"&&JSON.stringify(full(gitSource))===JSON.stringify({"blob_sha":"b571c825e9933f2685f82dd4f7dc8ef97f3e4c90","bytes":1648,"sha256":"2e38f1044a2fb2a2a88cef9695183afdfb75672fe69df4396ffbc19372de3914"}),"original unchanged bounded Git identity SOURCE");
 const OriginalGit=new Function(gitSource+";return createReceiptGitBlobIdentity;")()(T);
 Graph=new Function(graphSource+";return createTensor188BoundedCaptureV2;")()(U,T,OriginalGit,J,C);retained.complete_capture_store=Graph;
 need(JSON.stringify(sourceInput.source_manifest)===JSON.stringify({"blob_sha":"95abf9044ab07aa08f5e9b4e01d354f03fc45769","bytes":5935,"sha256":"307ae6792166560484a604d30ef1800bbd2c0d0175893fd027b9a2ba4209e5ca"}),"exact new single/finite SOURCE manifest");
 const sequence=orderedRequest?.ordered_members;
 need(Array.isArray(sequence)&&sequence.length>=1&&sequence.length<=4&&sequence.every((n,i)=>Number.isSafeInteger(n)&&n>=4&&n<=187&&(i===0||n===sequence[i-1]+1)),"one to four exact contiguous remaining members");
 requestedFirst=sequence[0];requestedLast=sequence[sequence.length-1];requestedCount=sequence.length;
 const expectedScope="tensor3908-segment-"+String(requestedFirst).padStart(3,"0")+"-"+String(requestedLast).padStart(3,"0")+"-capture-v2";
 need(orderedRequest.coordinator_scope===expectedScope,"exact separate bounded segment scope");
 ns="TensorFiniteCaptureV2:"+expectedScope;
 prefix="reports/public_tensor_main3908_finite_member_coordinator_v1/actual-segments-v2/"+expectedScope;
 io=makeIO(U,G,tools,state,ns+":Freeze");
need(state.get(ns+":Entered")===undefined,"one new finite invocation; no restart");
need(/^[0-9a-f]{40}$/.test(sourcePublication)&&sourceInput.source_publications.single_member===sourcePublication,"real fixed single-driver and new finite SOURCE publications");
state.set(ns+":Entered",{scope:orderedRequest.coordinator_scope,complete_request:full(render(orderedRequest)),source_publication:sourcePublication,caller:callerPin,old_execution_status:"UNKNOWN",automatic_retry:false,automatic_resume:false});
const input={...sourceInput,source_publications:{...sourceInput.source_publications,coordinator:sourcePublication}};
 prepared=await new Function(prepareSource+";return prepareTensor188FiniteCoordinator;")()(input,readSource,Graph);
 need(prepared.capture_store===Graph,"single, finite and Root share one reviewed capture store");
 need(prepared.source.actual_tools===0&&prepared.source.actual_member_decodes===0&&prepared.source.actual_payload_reads===0&&prepared.source.ref_writes===0,"actual preparation remains SOURCE only");
 const parentRaw={};for(const key of ["checkpoint","member_index","post_ref_proof"])parentRaw[key]=await readSource(orderedRequest.starting_parent[key]);
 const template=prepared.template(orderedRequest,parentRaw);
 need(template.status==="SOURCE_TEMPLATE_REQUIRES_ROOT_PUBLISHED_GO_AND_START"&&template.complete_starting_parent.next_member===requestedFirst&&template.complete_GO!==null,"original parent binder confirms exact segment starting member");
 const go=template.complete_GO;
 need(typeof go.raw==="string"&&JSON.stringify(full(go.raw))===JSON.stringify(go.pin)&&JSON.stringify(J(go.raw).value)===JSON.stringify(go.value),"complete exact source-generated finite GO");
 const sourceReceipt={schema:"heptatorch.Root.tensor188.complete-actual-finite-source-preparation.v1",complete_prepared_source:prepared.source,complete_bound_request:orderedRequest,complete_starting_parent:template.complete_starting_parent,complete_parent_raws:parentRaw,complete_source_input:input,caller:callerPin,actual_members_started:0};
 local.stage="PUBLISH_FINITE_GO";
 const goFiles=[...(await save(go.raw,prefix+"/GO.json")).files,...(await save(render(sourceReceipt),prefix+"/complete-prepared-source.json")).files];
 const goPub=await commit(goFiles,"GO","Authorize Tensor188 members "+requestedFirst+" through "+requestedLast+" from confirmed parent"+requestedFirst);
 progress({stage:"FINITE_GO_PUBLISHED",commit:goPub.commit,members:requestedCount,first:requestedFirst,last:requestedLast});
 const start=prepared.START(go.value,go.pin,goPub.commit);
 need(typeof start.raw==="string"&&JSON.stringify(full(start.raw))===JSON.stringify(start.pin),"complete exact source-generated finite START");
 local.stage="PUBLISH_FINITE_START";
 const startPub=await commit((await save(start.raw,prefix+"/START.json")).files,"START","Start one finite Tensor188 continuation with original single-member barriers");
 const actual={authorization:"ROOT_REVIEWED_TENSOR188_FINITE_CAPTURE_V2",GO:go.pin,GO_publication:goPub.commit,START:start.pin,START_publication:startPub.commit,expected_head:state.get("dev_head"),expected_tree:state.get("dev_tree")};
 state.set(ns+":ActualInput",actual);
 const monitoredState={get:k=>state.get(k),set:(k,v)=>{
  const original=state.set(k,v);
  if(k==="dev_head"&&handle!==null){const status=handle.status(),count=status.complete_member_ordinals.length;if(count>local.completed_members_observed){local.completed_members_observed=count;const observation={stage:"FINITE_MEMBERS_CONFIRMED",new_members:count,cumulative_members:requestedFirst+count,last_member:status.complete_member_ordinals[count-1],observed_after_ref:v};state.set(ns+":Progress",observation);progress(observation);}}
  return original;
 }};
 handle=prepared.open(orderedRequest,parentRaw,{tools,state:monitoredState});retained.complete_original_handle=handle;
 local.stage="RUN_ONE_FINITE_INVOCATION";
 progress({stage:"FINITE_START_PUBLISHED",commit:startPub.commit,scope:orderedRequest.coordinator_scope});
 try{local.primary.complete_original_return=await handle.run(actual);local.primary.return_present=true;}
 catch(e){local.primary.complete_original_throw=e;local.primary.throw_present=true;}
 const primaryCapture=cap(local.primary);state.set(ns+":CompletePrimary",primaryCapture);
 local.stage="CAPTURE_SAME_HANDLE_COMPLETE_INVOCATION";
 try{local.capture_primary.complete_original_return=handle.captureLastInvocation();local.capture_primary.return_present=true;}
 catch(e){local.capture_primary.complete_original_throw=e;local.capture_primary.throw_present=true;completeGetterAfterCaptureFailure=handle.getLastInvocationCapture();retained.complete_original_capture_failure_getter=completeGetterAfterCaptureFailure;}
 const captureCall=cap(local.capture_primary);state.set(ns+":CompleteCaptureCall",captureCall);
 const files=[...(await saveCapture(primaryCapture,prefix+"/complete-primary.capture.json")).files,...(await saveCapture(captureCall,prefix+"/complete-capture-call.capture.json")).files];
 let invocation=null,frontier=null;
 if(local.capture_primary.return_present){
  const received=local.capture_primary.complete_original_return;
  need(typeof received.complete_raw==="string"&&JSON.stringify(full(received.complete_raw))===JSON.stringify(received.complete_identity),"entire returned same-handle capture");
  invocation={raw:received.complete_raw,pin:received.complete_identity};state.set(ns+":CompleteInvocation",invocation);
  files.push(...(await saveCapture(invocation,prefix+"/complete-coordinator-invocation.capture.json")).files);
 }else{
  const a=completeGetterAfterCaptureFailure?.complete_last_capture_attempt;
  const retained={schema:"heptatorch.Root.tensor188.failed-finite-capture-data.v1",complete_primary:local.primary,complete_capture_call:local.capture_primary,complete_data_packet:a?.complete_data_packet??null,complete_portable:a?.complete_portable??null,complete_raw:a?.complete_raw??null,complete_identity:a?.complete_identity??null,complete_capture_throw:a?.complete_capture_throw??null,retained_callable_interfaces_not_serialized:true,complete_current_callable_snapshot_not_claimed_remote:true};
  const failure=cap(retained);state.set(ns+":CompleteFailedCaptureData",failure);files.push(...(await saveCapture(failure,prefix+"/complete-failed-capture-data.capture.json")).files);
 }
 const result=local.primary.return_present?local.primary.complete_original_return:null;
 if(result?.complete_final_control_frontier){
  frontier=result.complete_final_control_frontier;need(typeof frontier.raw==="string"&&JSON.stringify(full(frontier.raw))===JSON.stringify(frontier.pin),"entire final writer control frontier");
  state.set(ns+":CompleteFinalControlFrontier",frontier);files.push(...(await saveCapture(frontier,prefix+"/complete-final-control-frontier.capture.json")).files);
 }
 const rootControl=cap({schema:"heptatorch.Root.tensor188.complete-root-control-frontier.v2",complete_Root_local:local,complete_Root_IO:io.audit(),complete_original_Root_throw:retained.complete_original_Root_throw,cutoff:"BEFORE_ROOT_CONTROL_STORAGE_AND_TERMINAL_PUBLICATION",post_cutoff_IO_remains_in_retained_final_IO:true});
 files.push(...(await saveCapture(rootControl,prefix+"/complete-root-control-before-terminal.capture.json")).files);
 const status=handle.status(),completeSuccess=local.primary.return_present&&result.status==="PASS_EXPLICIT_FINITE_MEMBER_SEQUENCE_CHECKPOINTS_AND_DRIVER_CAPTURES_COMMITTED"&&result.complete_completed_members.length===requestedCount&&status.complete_member_ordinals.length===requestedCount&&local.capture_primary.return_present&&frontier!==null;
 const terminal={schema:"heptatorch.Root.tensor188.finite-actual-terminal.v2",capture_format:"BOUNDED_GRAPH_V2",complete_capture_roots:local.complete_paged_capture_storage.map(s=>({root:s.root,complete_object_count:s.complete_object_count,all_complete_objects_remote_readback:s.all_complete_objects_remote_readback})),previous_failed_segment_publication:"8ab6117bcc096ec3690969ae371652d054043f82",previous_failed_segment_status:"FAIL_RETAINED_NOT_RESTARTED",old_complete_capture_identity:null,complete_Root_control_before_terminal:rootControl.pin,Root_control_storage_and_terminal_IO_tail_retained_separately:true,status:completeSuccess?"PASS_COMPLETE_AUTHORIZED_BOUNDED_MEMBER_SEQUENCE_AND_FINAL_CAPTURES":local.primary.throw_present?"THROWN_OR_UNKNOWN_FINITE_MEMBER_SEQUENCE":"INCOMPLETE_FINITE_MEMBER_SEQUENCE_OR_CAPTURE",complete_source_publication:sourcePublication,scope:orderedRequest.coordinator_scope,complete_ordered_members:orderedRequest.ordered_members.slice(),authorized_first:requestedFirst,authorized_last:requestedLast,complete_GO:go.pin,GO_publication:goPub.commit,complete_START:start.pin,START_publication:startPub.commit,complete_primary:primaryCapture.pin,complete_capture_call:captureCall.pin,complete_invocation:invocation?.pin??null,complete_final_control_frontier:frontier?.pin??null,complete_status:status,complete_last_successful_parent:result?.complete_next_parent??null,new_members_confirmed:status.complete_member_ordinals.length,cumulative_members_confirmed:requestedFirst+status.complete_member_ordinals.length,old_execution_status:"UNKNOWN",automatic_retry:false,automatic_resume:false,public_tensor_qualified:false,numerical_qualification:false,full_rewrite_qualified:false,actual_unchanged_readers_still_pending:true,final_capture_remote_persistence_claimed_only_after_this_publication:true};
 const terminalRaw=render(terminal);files.push(...(await save(terminalRaw,prefix+"/complete-terminal.json")).files);
 local.stage="PUBLISH_COMPLETE_ACTUAL_OUTCOME";
 const terminalPub=await commit(files,"Terminal","Preserve complete finite Tensor188 outcome and final writer control frontier");
 for(const saved of local.complete_paged_capture_storage)Graph.confirmPublication(saved,terminalPub);
 const out={...terminal,terminal_publication:terminalPub.commit,terminal:full(terminalRaw)};state.set(ns+":Result",out);local.stage="COMPLETE_ACTUAL_OUTCOME_PUBLISHED";
 progress({stage:local.stage,status:out.status,commit:terminalPub.commit,cumulative_members:out.cumulative_members_confirmed});return out;
}catch(e){
 retained.complete_original_Root_throw={present:true,value:e};
 try{state.set(ns+":CompleteOriginalRootThrow",retained.complete_original_Root_throw);}catch(s){secondary("original-Root-throw-state",s);}
 try{
  const failure=cap({stage:local.stage,complete_original_Root_throw:retained.complete_original_Root_throw,complete_original_primary:local.primary,complete_original_capture_call:local.capture_primary,complete_publications:local.publications,complete_status:handle?.status()??null,original_getter_after_capture_failure_retained_locally:completeGetterAfterCaptureFailure!==null,complete_secondary_observations:local.secondary});
  retained.complete_root_failure_capture=failure;
  try{state.set(ns+":CompleteRootFailure",failure);}catch(s){secondary("Root-failure-capture-state",s);}
  progress({stage:local.stage,status:"ROOT_FINITE_CAPTURE_OR_PUBLICATION_STOPPED",complete_failure:failure.pin,automatic_retry:false});
 }catch(captureError){
  secondary("Root-failure-capture",captureError);
  progress({stage:local.stage,status:"ROOT_FINITE_ORIGINAL_THROW_RETAINED_CAPTURE_FAILED",automatic_retry:false});
 }
 throw e;
}finally{
 if(io!==null){
  try{retained.complete_final_IO=io.audit();}catch(e){secondary("finally-IO-audit",e);}
  if(Object.hasOwn(retained,"complete_final_IO"))try{state.set(ns+":Freeze:FinalIO",retained.complete_final_IO);}catch(e){secondary("finally-IO-state",e);}
 }
 try{state.set(ns+":LastStage",local.stage);}catch(e){secondary("finally-stage-state",e);}
 try{state.set(ns+":CompleteRootSecondary",local.secondary);}catch(e){secondary("finally-secondary-state",e);}
}
}
