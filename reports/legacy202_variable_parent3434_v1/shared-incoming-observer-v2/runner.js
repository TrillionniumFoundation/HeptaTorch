function runLegacy202VariableParent99(input){
"use strict";
const {packet:p,definitions,complete_source,identity,onProgress}=input,fixture=p.complete_fixture;
const need=(v,m)=>{if(!v)throw Error(fixture.name+": "+m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),hex=b=>Array.from(b,v=>v.toString(16).padStart(2,"0")).join(""),unhex=s=>Uint8Array.from(s.match(/../g)||[],x=>parseInt(x,16));
const expectedSource={bytes:11274792,sha256:"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"};
need(eq(identity(complete_source),expectedSource)&&eq(fixture.source,expectedSource),"entire immutable3434 source");
const parse=eval("("+p.complete_source_parser+")")(identity).strictSource(complete_source);
need(parse.functions===3434&&eq(Object.keys(definitions),Object.keys(parse.definitions))&&Object.keys(definitions).every(n=>definitions[n]===parse.definitions[n]),"all3434 complete executed definitions bind directly to whole exact source");
const plan=eval("("+p.complete_plan_builder+")")(fixture,identity);
need(JSON.stringify(plan)===JSON.stringify(p.complete_public_plan)&&plan.events.length===99&&plan.capture_boundaries.length===9,"entire original frozen99 event plan");
const VM=eval("("+p.complete_instrumented_engine+")"),Session=eval("("+p.complete_original_session+")"),delta=eval("("+p.complete_original_byte_delta+")"),capture=eval("("+p.complete_tensor_capture+")"),emptyReader=eval("("+p.complete_original_final_empty_Owner_reader+")"),boundaryReader=eval("("+p.complete_boundary_reader+")");
const tracked=Object.keys(definitions).filter(n=>/^ranknlegacy202_|^ranknmmad3128_|^ranknshared3230_|^gradient_|^history_|^concat_|^incoming_|^partial_|^dtype_original_backward|^ua2019_dtype_original_gradient_audit/.test(n)||["entry","ua2019_entry","command","command_argument","finish_command","tensor_join","cat","stack","back_concat","record","record_body","node_retain","node_release","graph_parent_at","graph_edge_enabled","gradient_parent_count","release_backward_saved_body","backward_command","so_audit"].includes(n));
const bootstrap=VM(definitions,tracked),initial=new Uint8Array(Number(139264n+bootstrap.run("so_state_size",[64n,131072n])));
need(bootstrap.run("init_state",[initial,64n,131072n])===1n,"original native-aligned initialization");
const initialIdentity=identity(initial),states={},entryAttempts=[],phases=[],nativeFrames=[],observations=[],boundaries=[],tokens={},live=new Set(),baselines={},tableBaselines={},gradientBaselines={},workBaselines={},tableQueryEvidence=[];
let stage="initial",session=Session(definitions,p.complete_instrumented_engine,initial,identity,tracked),activeEvent=null,failure=null,finalEmpty=null;
function retainState(raw,role){
 const id=identity(raw),key=id.sha256;let row=states[key];
 if(row){need(eq(row.identity,id),"whole state hash and length");if(!row.roles.includes(role))row.roles.push(role);}
 else states[key]={identity:id,roles:[role],complete_delta_from_initial:delta(initial,raw,identity)};
 return id;
}
retainState(initial,"complete-original-initial");
const originalRun=session.vm.run.bind(session.vm);
session.vm.run=function(name,args,cap){
 if(name!=="entry")return originalRun(name,args,cap);
 const cloned=retainState(args[2],stage+":cloned-committed"),request=identity(args[0]),requestHex=hex(args[0]),traceStart=session.vm.originalTableCalls.length;
 let returned,exception=null;
 try{returned=originalRun(name,args,cap);}catch(e){exception={name:e.name,message:e.message,stack:e.stack};}
 const instructions=session.vm.steps,trial=retainState(args[2],stage+":complete-entry-trial"),calls=session.vm.originalTableCalls.slice(traceStart);
 const row={stage,event_index:activeEvent?.index??null,entry:"entry",source:expectedSource,request,request_hex:requestHex,complete_cloned_state:cloned,complete_trial_state:trial,source_instructions:instructions,complete_original_table_count_calls:calls};
 if(exception){row.exception=exception;row.entry_return=null;row.complete_response_extent_known=false;entryAttempts.push(row);throw Error("original entry exception: "+exception.message);}
 const reply=args[1].slice(0,Number(returned));
 Object.assign(row,{entry_return:String(returned),entry_status:String(session.get(reply,24)),complete_entry_response:identity(reply),complete_entry_response_hex:hex(reply),complete_response_extent_known:true});
 entryAttempts.push(row);return returned;
};
function tensorExpected(value,want,label){
 need(value.dtype===want.dtype&&eq(value.shape,want.shape)&&value.requires_grad===String(want.requires_grad)&&value.logical_hex===want.logical_hex,"all exact independently expected F32 geometry/data "+label);
}
const pendingQueries={};
try{

 for(const event of plan.events){
  activeEvent=event;stage=event.label;
  const before=retainState(session.state,stage+":before"),entryStart=entryAttempts.length,wire=plan.encode_public_frame(event,tokens),words=Array.from({length:8},(_,i)=>session.get(wire,32+8*i)),payload=wire.slice(96);
  const row=session.enter(words,payload,stage,null),after=retainState(session.state,stage+":committed-after");
  need(row.request_hex===hex(wire)&&eq(row.before,before)&&eq(row.after,after),"complete planned wire frame and both full state endpoints");
  phases.push({label:stage,event_index:event.index,before,after,history_index:session.history.length-1,entry_attempt_start:entryStart,entry_attempt_end:entryAttempts.length});
  nativeFrames.push({label:stage,event_index:event.index,request_hex:row.request_hex,expected_response_hex:row.response_hex,planned_expected_status:event.expected_status,expected_status:row.status,expected_committed_state:after});
  need(row.status===event.expected_status,"normal public event status observed "+row.status+" expected "+event.expected_status);
  if(event.whole_owner_unchanged)need(eq(before,after),"all Owner bytes unchanged for each separate public query/read/audit");
  if(event.bind_result){
   const h=row.value,token=BigInt(h||0);
   need(token>0n&&token>>32n>0n&&(token>>24n&255n)===1n&&!Object.values(tokens).includes(h),"distinct actual full-generation public Tensor result");
   tokens[event.bind_result]=h;live.add(event.bind_result);
   const first=capture(session.state,h);baselines[event.bind_result]=first;
   if(event.expected_tensor)tensorExpected(first,event.expected_tensor,stage);
   if(event.private_binding_owner){
    const owner=capture(session.state,tokens[event.private_binding_owner]),od=owner.complete_descriptor_words,gd=first.complete_descriptor_words;
    need(od[45]==="1"&&od[48]===first.node&&od[49]===gd[40]&&gd[50]==="1"&&gd[26]==="1","public91 publishes the exact already-bound private gradient");
    gradientBaselines[event.bind_result]=first;
    if(event.bind_result.startsWith("stack_")){
     const old=gradientBaselines["cat_grad_"+event.private_binding_owner];
     need(old&&old.handle!==first.handle&&old.node!==first.node&&old.complete_descriptor_words[27]!==gd[27]&&old.complete_descriptor_words[28]!==gd[28],"after original92 clear,other root obtains a distinct gradient node/Storage/Version while old public reference stays live");
    }
   }
  }else{
   const template=event.expected_value,match=/^\$\{([^}]+)\}$/.exec(template),wanted=match?tokens[match[1]]:template;
   need(row.value===wanted,"entire original public success value "+stage);
  }
  const queryOrRead=(words[0]===147n||words[0]===202n)&&(words[2]===2n||words[2]===3n);
  if(queryOrRead){
   const h=String(words[3]),got=capture(session.state,h),response=unhex(row.response_hex);
   tensorExpected(got,event.expected_tensor,stage);
   const key=stage.replace(/:(query|read)$/,"");
   if(words[2]===2n){
    need(response.length===64+8*got.complete_expected_public_query.length,"complete original query response extent");
    const actual=Array.from({length:got.complete_expected_public_query.length},(_,i)=>String(session.get(response,64+8*i)));
    need(eq(actual,got.complete_expected_public_query),"all original query fields match complete independent memory capture");
    pendingQueries[key]={query_event:event.index,query_label:stage,query_response:row.response,query_response_hex:row.response_hex,query_fields:actual,state:after,tensor:got};
   }else{
    need(response.length===64+got.logical_hex.length/2&&hex(response.slice(64))===got.logical_hex,"complete original public read equals all independent logical bytes");
    const first=pendingQueries[key];need(first&&first.query_event===event.index-1&&eq(first.state,after)&&eq(first.tensor,got),"query/read pair has one complete unchanged Owner and tensor");
    observations.push({...first,read_event:event.index,read_label:stage,read_response:row.response,read_response_hex:row.response_hex,public_opcode:String(words[0]),complete_expected_tensor:event.expected_tensor});
    delete pendingQueries[key];
   }
   if(words[0]===202n){
    const last=entryAttempts.slice(entryStart).filter(x=>x.entry_status==="0").at(-1);
    need(last,"completed successful original entry exists for actual202 observation");
    const expectedNodes=["cat","stack"].filter(n=>live.has(n)).map(n=>baselines[n].node),calls=last.complete_original_table_count_calls;
    need(calls.every(c=>c.returned==="3"&&expectedNodes.includes(c.node)),"every actual variable-table call belongs to a live original join and returns exact3");
    for(const n of expectedNodes)need(calls.some(c=>c.node===n),"actual table_count executed for each specific live join node "+n);
    tableQueryEvidence.push({event_index:event.index,label:stage,live_original_join_nodes:expectedNodes,complete_actual_table_count_calls:calls,successful_entry_attempt:entryAttempts.indexOf(last),complete_Owner_unchanged:eq(before,after)});
   }
  }

  if(event.gradient_binding_after==="absent"){
   const role=event.label.split(":").at(-1),c=capture(session.state,tokens[role]),d=c.complete_descriptor_words;
   need(d[45]==="0"&&d[48]==="0"&&d[49]==="0","original92 clears all three binding fields");
   const phase=event.label.split(":")[1],g=capture(session.state,tokens[phase+"_grad_"+role]);
   need(g.complete_descriptor_words[26]==="0"&&g.complete_descriptor_words[50]==="0","original92 removes the sole private gradient reference while held public reference remains");
  }
  if(event.released_role){need(live.has(event.released_role),"each normal public reference released exactly once");live.delete(event.released_role);}
  const boundary=plan.capture_boundaries.find(x=>x.after_event===event.index);
  if(boundary){
   const observed=boundaryReader({raw:session.state,boundary,tokens,live_roles:[...live],baselines,table_baselines:tableBaselines,gradient_baselines:gradientBaselines,work_baselines:workBaselines,plan,identity,captureTensor:capture,observeEmptyOwner:emptyReader});
   for(const [role,table]of Object.entries(observed.table_records))if(!tableBaselines[role])tableBaselines[role]=table;
   for(const [role,work]of Object.entries(observed.complete_original_work_lifecycle))if(!workBaselines[role])workBaselines[role]=work.original_baseline;
   if(observed.complete_original_empty_Owner)finalEmpty=observed.complete_original_empty_Owner;
   boundaries.push(observed);
  }
  if(onProgress&&phases.length%8===0)onProgress({phase:stage,commands:phases.length,attempts:entryAttempts.length,states:Object.keys(states).length,boundaries:boundaries.length});
 }
 need(phases.length===99&&session.history.length===99&&nativeFrames.length===99&&boundaries.length===9&&observations.length===32&&live.size===0&&Object.keys(pendingQueries).length===0&&finalEmpty!==null,"all original99 events,32 complete observations,nine boundaries and final cleanup completed");
 const blocks=session.vm.coverage.blocks;
 for(const name of ["ranknlegacy202_table_count.table","ranknlegacy202_table_count.done","ranknlegacy202_parent_refs.table","ranknlegacy202_parent_refs.table_ready","ranknlegacy202_leaf_lifecycle.nonempty","ranknlegacy202_leaf_lifecycle.bound","ranknlegacy202_leaf_lifecycle.empty","ranknlegacy202_leaf_lifecycle.empty_ok","ranknlegacy202_query_lookup.legacy_audit","ranknlegacy202_query_lookup.legacy_restored"])need(blocks.has(name),"actual original table/active/cleared compatibility branch reached "+name);
 need(tableQueryEvidence.length===plan.events.filter(e=>e.words[0]==="202"&&(e.words[2]==="2"||e.words[2]==="3")).length,"every normal202 query/read has actual per-node table-call evidence");
}catch(e){failure={name:e.name,message:e.message,stack:e.stack,stage,event_index:activeEvent?.index??null};}
const finalIdentity=retainState(session.state,"complete-final-committed"),lastTrial=session.last_trial?retainState(session.last_trial,"complete-final-entry-trial"):null;
return{
 schema:"heptatorch.legacy202-variable-parent3434.normal99-actual-source-report.v2",
 status:failure?"FAIL_NORMAL_PUBLIC_CAT_STACK_VARIABLE_PARENT_SOURCE_CASE":"PASS_NORMAL_PUBLIC_CAT_STACK_VARIABLE_PARENT_SOURCE_CASE",
 failed_stage:failure?stage:null,error:failure,complete_fixture:fixture,complete_original_public_plan:p.complete_public_plan,
 source:expectedSource,execution_code_identities:p.fixed_code_identities,
 complete_initial_state:{identity:initialIdentity,hex:hex(initial)},complete_states:states,
 public_source_histories:session.history,complete_original_entry_attempts:entryAttempts,phases,native_frames:nativeFrames,
 complete_tensor_observations:observations,complete_boundary_observations:boundaries,
 all_returned_public_handles:tokens,remaining_public_reference_roles:[...live],
 complete_original_table_baselines:tableBaselines,complete_original_gradient_publication_baselines:gradientBaselines,complete_original_work_baselines:workBaselines,
 complete_per_query_original_table_count_evidence:tableQueryEvidence,
 complete_table_count_calls:session.vm.originalTableCalls,
 coverage:Object.fromEntries(Object.entries(session.vm.coverage).map(([k,v])=>[k,[...v].sort()])),
 final_committed_state:finalIdentity,last_entry_trial:lastTrial,complete_final_empty_Owner:finalEmpty,
 counts:{public_commands:session.history.length,entry_attempts:entryAttempts.length,complete_states:Object.keys(states).length,public_query_read_pairs:observations.length,boundaries:boundaries.length,returned_public_references:Object.keys(tokens).length},
 scope:{actual_received_whole_HIA_source_model:true,only_normal_public_constructors_and_declared99_commands:true,original_engine_compiler_instruction_depth_and_session_budgets_unchanged:true,additional_host_observation_only_for_original_table_count_scalar_node_and_result:true,original_HIA_source_changed:false,no_direct_Owner_mutation:true,new_namespace_no_legacy_result_reclassification:true,original_final_empty_Owner_reader_unchanged:true,actual_native:false,actual_Torch:false}
};
}
