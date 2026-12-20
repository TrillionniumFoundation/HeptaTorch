function createTensor188FiniteCoordinator(deps,profile,plan,sourceManifest,newSingle,originalGORaw){
"use strict";
const{S,U,UTF8,Git,Protocol,Writer,C,Capture,Extractor}=deps,protocol=Protocol(deps,profile,plan),opened=new Set();
const need=(v,m)=>{if(!v)throw Error("Tensor188 finite coordinator: "+m);},sha=v=>typeof v==="string"&&/^[0-9a-f]{40}$/.test(v),eq=S.eq,id=raw=>({blob_sha:Git.gitBlob(UTF8.encode(raw)),...U.identity(raw)});
function template(request,parentRaw,publications){return protocol.GO(request,parentRaw,publications,sourceManifest);}
function open(request,parentRaw,publications,environment){
 const normalized=protocol.request(request),scope=normalized.coordinator_scope;
 need(!opened.has(scope),"this prepared coordinator scope can be opened only once");opened.add(scope);
 const expected=template(normalized,parentRaw,publications);
 const local={schema:"heptatorch.public.tensor3908.finite-coordinator-local.v1",request:normalized,source_publications:publications,stage:"SOURCE_PREPARED",issued:false,complete_primary_return:{present:false,value:undefined},complete_primary_throw:{present:false,value:undefined},complete_completed_members:[],current_member:null,last_control_frontier:null,secondary:[],old_execution_status:"UNKNOWN",automatic_retry:false,automatic_resume:false};
 let called=false,stopped=false,current=null,head=null,tree=null,previous=null,lastCapture=null;
 function hold(){return{status:expected.complete_GO===null?"HOLD_REAL_PARENT_AND_BOTH_SOURCE_PUBLICATIONS":"SOURCE_BOUND_NEW_GO_AND_START_REQUIRED",request:normalized,complete_GO:expected.complete_GO,actual_started:false,original_driver_changed:false};}
 function newWriter(n,position,actual){return Writer(deps,environment,{coordinator_scope:scope,member_ordinal:n,position,complete_GO:S.pin(actual.GO),complete_START:S.pin(actual.START)});}
 function currentLocal(){return current===null?null:{member_ordinal:current.member_ordinal,complete_input:current.input??null,complete_source_preparation:current.source??null,complete_original_driver_primary:current.primary,complete_original_driver_snapshot:current.snapshot,complete_snapshot_throw:current.snapshot_throw,retained_original_driver:current.driver,retained_completion_writer:current.writer,complete_writer_snapshot:current.writer?.snapshot()??null};}
 async function run(actual){
  need(!called&&!stopped,"one explicit finite invocation; no retry or resume");called=true;local.issued=true;
  try{
   need(expected.complete_GO!==null,"real starting checkpoint and real source publications are required");
   need(actual&&actual.authorization==="ROOT_REVIEWED_TENSOR188_FINITE_ORDERED_COORDINATOR_V1","explicit finite authorization, not a single-member GO");
   let parent=normalized.starting_parent;
   head=actual.expected_head;tree=actual.expected_tree;
   current={member_ordinal:normalized.ordered_members[0],writer:newWriter(normalized.ordered_members[0],0,actual),driver:null,primary:{return_present:false,throw_present:false,complete_original_return:undefined,complete_original_throw:undefined},snapshot:null,snapshot_throw:{present:false,value:undefined}};
   await current.writer.begin({head,tree});
   const goRaw=await current.writer.read(S.pin(actual.GO),"complete-root-finite-GO"),startRaw=await current.writer.read(S.pin(actual.START),"complete-root-finite-START");
   const admitted=protocol.admit(actual,goRaw,startRaw,expected);
   const guard="Tensor188FiniteCoordinator:"+scope;
   need(current.writer.state.get(guard)===undefined,"existing finite scope guard refuses restart");
   current.writer.state.set(guard,{status:"ISSUED_ONCE",coordinator_scope:scope,complete_GO:S.pin(actual.GO),complete_START:S.pin(actual.START),ordered_members:admitted.ordered_members,starting_checkpoint:parent.checkpoint,old_execution_status:"UNKNOWN"});
   local.complete_new_admission=admitted;local.guard=guard;
   for(let position=0;position<admitted.ordered_members.length;position++){
    const n=admitted.ordered_members[position];
    if(position>0){
     current={member_ordinal:n,writer:newWriter(n,position,actual),driver:null,primary:{return_present:false,throw_present:false,complete_original_return:undefined,complete_original_throw:undefined},snapshot:null,snapshot_throw:{present:false,value:undefined}};
     local.stage="PERSIST_PREVIOUS_CONTROL_FRONTIER";
     const nextRef=await current.writer.begin({head,tree},previous);head=nextRef.head;tree=nextRef.tree;previous=null;local.last_control_frontier=null;
    }
    local.current_member=n;local.stage="BIND_COMPLETE_PUBLISHED_PARENT";
    const raws=await current.writer.parentRaws(parent),bound=protocol.parent(n,parent,raws);
    need(bound.next_member===n,"first and every next member equal original verified checkpoint cumulative_members");
    local.stage="PREPARE_FRESH_SINGLE_USE_DRIVER_FROM_FIXED_SOURCE_CACHE";
    const fresh=await newSingle(publications.single_member);
    need(fresh&&fresh.fixed_cache_only===true&&fresh.remote_reads===0&&fresh.prepared?.source?.driver_publication===publications.single_member&&fresh.prepared.source.actual_tools===0&&fresh.prepared.source.actual_member_decodes===0,"fresh original driver object from explicit complete fixed SOURCE cache");
    current.source={status:"FRESH_ORIGINAL_DRIVER_FROM_VERIFIED_FIXED_SOURCE_CACHE",complete_source_manifest:fresh.prepared.source.complete_source_manifest,complete_cached_source_reads:fresh.complete_cached_source_reads,remote_source_reads:0,source_cache_is_not_a_new_remote_read:true};
    current.input={schema:"heptatorch.public.tensor3908.single-member-driver-input.v1",member_ordinal:n,driver_scope:scope+"-member-"+String(n).padStart(3,"0"),complete_parent:parent,old_execution_status:"UNKNOWN",automatic_retry:false,automatic_member_loop:false};
    current.driver=fresh.prepared.open(current.input,raws,originalGORaw,environment,{authorization:"ROOT_REVIEWED_TENSOR188_SINGLE_MEMBER_DRIVER_V1",driver_publication:publications.single_member});
    local.stage="ORIGINAL_SINGLE_MEMBER_ONCE";
    try{current.primary.complete_original_return=await current.driver.run({head,tree});current.primary.return_present=true;}
    catch(e){current.primary.complete_original_throw=e;current.primary.throw_present=true;}
    try{current.snapshot=current.driver.getLastInvocationCapture();}
    catch(e){current.snapshot_throw={present:true,value:e};}
    if(current.primary.throw_present)throw current.primary.complete_original_throw;
    if(current.snapshot_throw.present)throw current.snapshot_throw.value;
    need(current.primary.return_present&&current.snapshot!==null,"complete original primary and same-driver snapshot before any subsequent IO");
    const result=current.primary.complete_original_return,nextParent=protocol.result(result,n,parent);
    local.stage="READ_AND_BIND_ORIGINAL_NEXT_CHECKPOINT_AND_POST_REF";
    const nextRaws=await current.writer.parentRaws(nextParent),joined=protocol.parent(n+1,nextParent,nextRaws);
    need(joined.next_member===n+1,"complete current child checkpoint advances by exactly one");
    local.stage="COMMIT_COMPLETE_ORIGINAL_DRIVER_RETURN";
    const completion=await current.writer.finish(current.primary,current.snapshot,result,joined,current.source);
    need(completion.status==="PASS_COMPLETE_MEMBER_AND_DRIVER_CAPTURE_COMMITTED"&&completion.member_ordinal===n&&eq(completion.complete_next_parent,nextParent)&&sha(completion.final_branch_head)&&sha(completion.final_branch_tree)&&sha(completion.completion_publication),"full member data storage and commit barrier");
    const frontier=completion.complete_frontier;
    need(frontier?.member_ordinal===n&&typeof frontier.raw==="string"&&eq(id(frontier.raw),S.pin(frontier.pin)),"entire control tail preserved before releasing this driver");
    local.complete_completed_members.push({member_ordinal:n,complete_original_parent:parent,complete_next_parent:nextParent,complete_original_driver_tail:S.pin(result.complete_final_capture.pin),complete_saved_driver_data:completion.complete_saved_driver_data,completion:completion.completion,completion_publication:completion.completion_publication,complete_final_control_frontier:S.pin(frontier.pin),original_checkpoint_confirmed:true,original_member_released:true,full_driver_return_durably_committed:true});
    parent=nextParent;head=completion.final_branch_head;tree=completion.final_branch_tree;previous=frontier;
    local.last_control_frontier=frontier;current=null;local.current_member=null;
   }
   need(local.complete_completed_members.length===normalized.ordered_members.length&&previous!==null,"every explicitly listed member completed in exact order");
   const result={schema:"heptatorch.public.tensor3908.finite-coordinator-result.v1",status:"PASS_EXPLICIT_FINITE_MEMBER_SEQUENCE_CHECKPOINTS_AND_DRIVER_CAPTURES_COMMITTED",coordinator_scope:scope,ordered_members:normalized.ordered_members,complete_new_GO:S.pin(actual.GO),complete_new_START:S.pin(actual.START),complete_completed_members:local.complete_completed_members,complete_next_parent:parent,final_branch_head:head,final_branch_tree:tree,complete_final_control_frontier:previous,Root_must_persist_final_control_frontier:true,final_control_frontier_remote_persistence_claimed:false,old_execution_status:"UNKNOWN",automatic_retry:false,automatic_resume:false,unlisted_member_started:false,public_tensor_qualified:false};
   local.complete_primary_return={present:true,value:result};local.stage="RETURNED_COMPLETE";return result;
  }catch(e){stopped=true;local.failed_stage=local.stage;local.stage="STOPPED_NO_RETRY_OR_RESUME";local.complete_primary_throw={present:true,value:e};throw e;}
 }

 function captureLastInvocation(){
  const attempt={complete_original_coordinator_primary:{return_present:local.complete_primary_return.present,throw_present:local.complete_primary_throw.present,complete_original_return:local.complete_primary_return.value,complete_original_throw:local.complete_primary_throw.value},complete_original_current:currentLocal(),complete_data_packet:null,complete_portable:null,complete_raw:null,complete_identity:null,capture_instance:null,complete_capture_throw:{present:false,value:undefined}};lastCapture=attempt;
  try{
   let currentData=null;
   if(current!==null){
    let driverData=null;
    if(current.snapshot!==null&&(current.primary.return_present!==current.primary.throw_present)){const extractor=Extractor(deps);driverData=extractor.extract(current.primary,current.snapshot);}
    const writerControl=current.writer.captureControl("Root.complete-current-finite-writer");
    currentData={member_ordinal:current.member_ordinal,input:current.input??null,complete_source_preparation:current.source??null,complete_original_primary:current.primary,complete_original_snapshot_throw:current.snapshot_throw,complete_driver_data:driverData,complete_writer_control:writerControl,retained_callable_interfaces_omitted_only:true};
   }
   const value={schema:"heptatorch.public.tensor3908.finite-coordinator-complete-capture.v1",request:normalized,source_publications:publications,stage:local.stage,issued:local.issued,complete_primary:attempt.complete_original_coordinator_primary,complete_completed_members:local.complete_completed_members,current_member:currentData,complete_last_control_frontier:local.last_control_frontier,complete_new_admission:local.complete_new_admission??null,failed_stage:local.failed_stage??null,secondary:local.secondary,old_execution_status:"UNKNOWN",automatic_retry:false,automatic_resume:false};
   attempt.complete_data_packet=value;
   const cap=Capture(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096});attempt.capture_instance=cap;
   const event=cap.record("Root.complete.finite-coordinator",value);attempt.complete_portable=cap.snapshot();
   need(event.capture_failed!==true,"typed Root finite capture refused; all original primary/current objects remain local");
   attempt.complete_raw=C.render(C.pack(attempt.complete_portable));attempt.complete_identity=id(attempt.complete_raw);
   return{complete_raw:attempt.complete_raw,complete_identity:attempt.complete_identity,old_execution_status:"UNKNOWN"};
  }catch(e){attempt.complete_capture_throw={present:true,value:e};throw e;}
 }
 return Object.freeze({source_pending:hold(),run,captureLastInvocation,getLastInvocationCapture:()=>({complete_local:local,complete_current:currentLocal(),complete_last_capture_attempt:lastCapture}),status:()=>({stage:local.stage,issued:local.issued,stopped,complete_member_ordinals:local.complete_completed_members.map(x=>x.member_ordinal),old_execution_status:"UNKNOWN",automatic_retry:false,automatic_resume:false})});
}
return Object.freeze({template,open,openedScopes:()=>[...opened]});
}
