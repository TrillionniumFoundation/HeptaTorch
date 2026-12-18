function runBoolNot3435PublicSource(input) {
"use strict";
const p=input.preparation,identity=new Function(p.complete_identity_utility)().identity;
const need=(v,m)=>{if(!v)throw Error("Bool-not3435 public source: "+m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join(""),fromHex=h=>Uint8Array.from(h.match(/../g)||[],x=>parseInt(x,16));
const SOURCE={bytes:11275915,sha256:"b01d747c89c3fd15930322046b49e1010f1164ba3d8071ad82b9bcc06b9b2e72"};
need(eq(p.source,SOURCE)&&eq(identity(input.complete_source),SOURCE),"whole exact composed3435 source");
for(const [name,pin]of Object.entries(p.fixed_code_identities))need(typeof p[name]==="string"&&eq(identity(p[name]),pin),"entire immutable primitive "+name);
need(eq(identity(JSON.stringify(p.fixture)),p.fixture_identity),"whole predeclared independent fixture");
const fixture=p.fixture;
need(fixture.schema==="heptatorch.bool-not3435.public-fixture.v1"&&fixture.initial_slots===64&&fixture.initial_pool===131072&&fixture.planned_public_commands===25&&eq(fixture.planned_refusal_statuses,["7","7","7"]),"fixed ordinary construction, limits and command population");
const parser=eval("("+p.complete_source_parser+")")(identity),parsed=parser.strictSource(input.complete_source),definitions=parsed.definitions;
need(parsed.functions===3435,"complete3435 function definitions");
const VM=eval("("+p.complete_original_engine+")"),Session=eval("("+p.complete_original_session+")"),delta=eval("("+p.complete_original_byte_delta+")"),capture=eval("("+p.complete_tensor_capture+")"),observeEmpty=eval("("+p.complete_original_final_empty_Owner_reader+")");
const tracked=[...new Set([...Object.keys(p.complete_source_composition.complete_dependency_closure),"entry","ua2019_entry","finish_command","rankn_i64_unary_command","reply_error","terror","native_targeted_grad_commit_error","native_targeted_grad_error_clear_reply","so_audit"])];
const bootstrap=VM(definitions,tracked),initial=new Uint8Array(Number(139264n+bootstrap.run("so_state_size",[64n,131072n]))),sizeInstructions=bootstrap.steps;
need(bootstrap.run("init_state",[initial,64n,131072n])===1n,"actual original init_state");
const initInstructions=bootstrap.steps,initialIdentity=identity(initial);
need(eq(initialIdentity,p.expected_original_initial),"entire original initial Owner equality");
const states={},attempts=[],phases=[],frames=[],observations=[],refusals=[],handles={};
const session=Session(definitions,p.complete_original_engine,initial,identity,tracked);
let stage="initial",finalEmpty=null,failure=null;
function retain(raw,role){const id=identity(raw),key=id.sha256;let row=states[key];if(row){need(eq(row.identity,id),"whole state identity");if(!row.roles.includes(role))row.roles.push(role);}else states[key]={identity:id,roles:[role],complete_delta_from_initial:delta(initial,raw,identity)};return id;}
retain(initial,"complete-original-initial");
const originalRun=session.vm.run.bind(session.vm);
session.vm.run=function(name,args,cap){
 if(name!=="entry")return originalRun(name,args,cap);
 const cloned=retain(args[2],stage+":cloned-committed"),request=identity(args[0]),request_hex=hex(args[0]);let returned,error=null;
 try{returned=originalRun(name,args,cap);}catch(e){error=e;}
 const instructions=session.vm.steps,trial=retain(args[2],stage+":complete-entry-trial");
 if(error){attempts.push({stage,entry:"entry",source:SOURCE,request,request_hex,complete_cloned_state:cloned,complete_trial_state:trial,entry_error:{type:error.name,message:error.message},complete_failed_output_buffer:identity(args[1]),complete_failed_output_buffer_hex:hex(args[1]),source_instructions:instructions});throw error;}
 const reply=args[1].slice(0,Number(returned));
 attempts.push({stage,entry:"entry",source:SOURCE,request,request_hex,complete_cloned_state:cloned,complete_trial_state:trial,entry_return:String(returned),complete_entry_response:identity(reply),complete_entry_response_hex:hex(reply),source_instructions:instructions});return returned;
};
function finishFrame(before,oldLength){
 retain(session.state,stage+":committed-after");
 if(session.history.length!==oldLength){
  need(session.history.length===oldLength+1,"one history per whole public command");const row=session.history.at(-1),after=identity(session.state);
  need(eq(row.before,before)&&eq(row.after,after),"whole committed endpoints");
  phases.push({label:stage,before,after,history_index:oldLength});
  frames.push({label:stage,request_hex:row.request_hex,expected_response_hex:row.response_hex,expected_status:row.status,expected_committed_state:after});
  if(row.status!=="0")need(eq(before,after),"entire committed Owner unchanged on refusal");
 }
 if(input.onProgress)input.onProgress({label:stage,public_commands:session.history.length,entry_attempts:attempts.length,states:Object.keys(states).length});
}
function call(words,label,expected=0,payload=new Uint8Array(0)){
 stage=label;need(words.length<=8,"original command width");const padded=[...words,...Array(8-words.length).fill(0)],before=retain(session.state,stage+":before"),oldLength=session.history.length;
 try{return session.enter(padded,payload,label,expected);}finally{finishFrame(before,oldLength);}
}
function create(name,row){
 stage="create-"+name;const before=retain(session.state,stage+":before"),oldLength=session.history.length;
 try{const response=session.create(row,stage);need(response.value!==null&&response.value!=="0","actual generation-bearing handle");handles[name]=response.value;return response;}
 finally{finishFrame(before,oldLength);}
}
function audit(label){need(call([53],label).value==="1","whole public53 Owner audit");}
function inspect(name,label,expected){
 const before=session.state.slice(),beforeID=identity(before),t=capture(session.state,handles[name],0);
 need(eq(identity(session.state),beforeID),"whole capture is read-only");
 need(t.dtype===expected.dtype&&eq(t.shape,expected.shape)&&eq(t.strides,expected.strides)&&t.offset_bytes===String(expected.offset*t.width)&&t.requires_grad==="0"&&t.numel===String(expected.shape.reduce((a,b)=>a*b,1)),"all independent dtype/shape/stride/offset/autograd fields");
 need(t.physical_hex===expected.physical_hex&&t.logical_hex===expected.logical_hex&&t.physical_hex.length/2===expected.storage_elements*t.width,"whole independent physical and logical bytes");
 need(t.complete_descriptor_words[25]==="1"&&t.complete_descriptor_words[26]==="0"&&t.complete_descriptor_words[50]==="0"&&t.complete_Version_row[2]==="0","single public reference, no private gradient/parent references, original Version zero");
 const qi=session.history.length,q=call([147,1,2,handles[name]],label+":query"),ri=session.history.length,r=call([147,1,3,handles[name]],label+":read");
 const qb=fromHex(q.response_hex),rb=fromHex(r.response_hex),fields=t.complete_expected_public_query;
 need(qb.length===64+8*fields.length&&eq(Array.from({length:fields.length},(_,i)=>String(session.get(qb,64+8*i))),fields),"every original public147 query word");
 need(rb.length===64+t.logical_hex.length/2&&hex(rb.slice(64))===t.logical_hex,"whole public147 logical read");
 need(session.state.length===before.length&&session.state.every((x,i)=>x===before[i]),"all Owner bytes unchanged across complete public query/read");
 observations.push({label,name,state:beforeID,tensor:t,query_history_index:qi,read_history_index:ri});return t;
}
function refuse(words,label){
 const before=session.state.slice(),row=call(words,label,7);
 need(eq(identity(before),identity(session.state))&&before.length===session.state.length&&before.every((b,i)=>b===session.state[i]),"all committed bytes equal at refusal");
 need(row.attempts.length===1&&row.attempts[0].entry_status==="7"&&row.attempts[0].semantic_error_commit==="0"&&row.attempts[0].discarded_trial===true&&fromHex(row.response_hex).length===32,"one failed trial with original complete32-byte refusal and no special commit");
 refusals.push({label,history_index:session.history.length-1,complete_history:row,whole_committed_byte_equality:true,complete_compared_bytes:before.length});
}
try{
 audit("initial-complete-Owner-audit");
 create("bool_input",fixture.bool_input);
 const boolBefore=inspect("bool_input","bool-input-before",{...fixture.bool_input,logical_hex:fixture.bool_input_logical_hex});
 const boolNot=call([157,1,4,handles.bool_input],"Bool-bitwise-not");
 need(boolNot.value!==null&&boolNot.value!=="0"&&boolNot.value!==handles.bool_input,"new owning Bool output");handles.bool_output=boolNot.value;
 const boolOutput=inspect("bool_output","bool-output",fixture.bool_output);
 need(boolOutput.complete_storage_row.join(",")!==boolBefore.complete_storage_row.join(",")&&boolOutput.complete_descriptor_words[27]!==boolBefore.complete_descriptor_words[27]&&boolOutput.complete_descriptor_words[28]!==boolBefore.complete_descriptor_words[28],"independent output Storage and Version");
 const boolAfter=inspect("bool_input","bool-input-after",{...fixture.bool_input,logical_hex:fixture.bool_input_logical_hex});
 need(eq(boolBefore,boolAfter),"all84 descriptor and full input Tensor/Storage/Version/geometry/data unchanged by not");
 refuse([157,1,4,handles.bool_input,1],"reject-reserved-word4");
 refuse([157,1,1,handles.bool_input],"reject-Bool-non-not-action");
 create("i64_input",fixture.i64_input);
 const i64Not=call([157,1,4,handles.i64_input],"original-I64-bitwise-not");
 need(i64Not.value!==null&&i64Not.value!=="0"&&i64Not.value!==handles.i64_input,"original I64 fresh output");handles.i64_output=i64Not.value;
 inspect("i64_output","original-I64-output",fixture.i64_output);
 create("f32_input",fixture.f32_input);
 refuse([157,1,4,handles.f32_input],"reject-F32-bitwise-not");
 call([147,1,5,handles.f32_input],"release-F32-input");
 call([147,1,5,handles.i64_input],"release-I64-input");
 call([147,1,5,handles.i64_output],"release-I64-output");
 call([147,1,5,handles.bool_input],"release-Bool-input");
 const surviving=inspect("bool_output","Bool-output-after-input-release",fixture.bool_output);
 need(eq(boolOutput,surviving),"whole independent output survives all other releases");
 call([147,1,5,handles.bool_output],"release-Bool-output");
 audit("final-complete-Owner-audit");finalEmpty=observeEmpty(session.state,[]);
 need(finalEmpty.live_nodes.length===0&&Object.keys(finalEmpty.seen).length===0,"original full reverse-table/descriptor census empty");
 need(session.history.length===fixture.planned_public_commands&&phases.length===25&&frames.length===25&&refusals.length===3&&eq(refusals.map(r=>r.complete_history.status),fixture.planned_refusal_statuses),"entire predeclared finite command population");
 const edges=session.vm.coverage.edges;
 need(edges.has("rankn_i64_unary_tensor.start>dtype")&&edges.has("rankn_i64_unary_tensor.dtype>logical")&&edges.has("rankn_i64_unary_tensor.dtype>previous")&&edges.has("rankn_i64_unary_tensor.start>previous"),"actual Bool branch and both original fallback gates");
}catch(error){
 failure={stage,type:error.name,message:error.message,stack:String(error.stack??"")};retain(session.state,"complete-failure-committed");if(session.last_trial)retain(session.last_trial,"complete-last-trial-after-failure");
}
return {schema:"heptatorch.bool-not3435.public-source.actual.v1",status:failure?"FAIL_COMPLETE_BOOL_NOT3435_PUBLIC_SOURCE_TRAJECTORY":"PASS_COMPLETE_BOOL_NOT3435_PUBLIC_SOURCE_TRAJECTORY",source:SOURCE,source_functions:parsed.functions,case:fixture,complete_preparation_identity:input.complete_preparation_identity??null,complete_original_initial_state_hex:hex(initial),original_initial:initialIdentity,complete_original_initialization:{size_call:{function:"so_state_size",args:["64","131072"],source_instructions:sizeInstructions},init_call:{function:"init_state",returned:"1",source_instructions:initInstructions},no_snapshot_injection:true},complete_states:states,public_source_histories:session.history,complete_original_entry_attempts:attempts,phases,complete_native_replay_frames:frames,complete_actual_refusals:refusals,complete_tensor_observations:observations,actual_created_handles:handles,final:identity(session.state),complete_final_empty_Owner:finalEmpty,actual_public_commands:session.history.length,actual_source_entry_attempts:attempts.length,actual_source_growth_retries:session.history.reduce((n,r)=>n+r.attempts.filter(a=>a.discarded_trial_retry_from_original_committed===true).length,0),actual_distinct_complete_states:Object.keys(states).length,actual_refused_public_commands:refusals.length,complete_tracked_source_execution:{tracked,blocks:[...session.vm.coverage.blocks].sort(),edges:[...session.vm.coverage.edges].sort(),calls:[...session.vm.coverage.calls].sort()},failure,ordinary_creation_and_cleanup_only:true,Owner_bytes_injected_or_mutated_by_harness:false,original_engine_and_session_unchanged:true,original_instruction_depth_retry_and_buffer_limits_unchanged:true,original3434_source_unchanged:true,HIA_source_VM_executed:true,Python_executed:false,native_executed:false,Torch_executed:false,runtime_qualified:false,other_image_qualification_transferred:false,full_pytorch_rewrite_complete:false};
}