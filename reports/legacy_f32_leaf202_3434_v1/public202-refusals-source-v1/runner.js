function runCurrent3434Public202Refusals(input) {
"use strict";
const p=input.preparation,identity=new Function(p.complete_identity_utility)().identity;
const need=(v,m)=>{if(!v)throw Error("current3434 normal202 refusal: "+m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join(""),fromHex=h=>Uint8Array.from(h.match(/../g)||[],x=>parseInt(x,16));
const SOURCE={bytes:11274792,sha256:"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"};
need(eq(p.source,SOURCE)&&eq(identity(input.complete_source),SOURCE),"entire fixed original3434 source, no injected definitions");
for(const [name,pin]of Object.entries(p.fixed_code_identities))need(typeof p[name]==="string"&&eq(identity(p[name]),pin),"entire immutable code "+name);
need(eq(identity(JSON.stringify(p.fixture)),p.fixture_identity),"entire fixed independent fixture");
const fixture=p.fixture;
need(fixture.schema==="heptatorch.current3434.public202.normal-refusal-fixture.v1"&&fixture.initial_slots===64&&fixture.initial_pool===131072&&fixture.input.dtype===0&&eq(fixture.input.shape,[2,2])&&eq(fixture.input.strides,[2,1])&&fixture.input.offset===0&&fixture.input.storage_elements===4&&fixture.input.physical_hex==="0000803f000000400000404000008040"&&fixture.planned_public_commands===13,"fixed normal finite construction and13 commands");
const parser=eval("("+p.complete_source_parser+")")(identity),parsed=parser.strictSource(input.complete_source);
need(parsed.functions===3434,"all3434 complete original functions, exact order consumed");
for(const [name,row]of Object.entries(p.complete_source_predicate_functions))need(parsed.definitions[name]===row.body&&eq(identity(row.body),{bytes:row.bytes,sha256:row.sha256}),"whole original predicate function "+name);
const definitions=parsed.definitions,VM=eval("("+p.complete_original_engine+")"),Session=eval("("+p.complete_original_session+")"),delta=eval("("+p.complete_original_byte_delta+")"),capture=eval("("+p.complete_tensor_capture+")"),queryPlan=eval("("+p.complete_query_plan+")"),observeEmpty=eval("("+p.complete_original_final_empty_Owner_reader+")");
const refusalAPI=new Function(p.complete_refusal_plan_generator+"\nreturn {preparePublic202RefusalPlan,verifyReceivedPublic202Refusal};")();
const tracked=Object.keys(definitions).filter(n=>/^ranknlegacy202_/.test(n)||["entry","ua2019_entry","finish_command","u1524_rankn_leaf_command","ranknmmad3128_query_lookup","ranknmmad3128_drop_tensor","ranknmmad3128_any","ranknmmad3128_basic","ranknmmad3128_leaf","rankn_previous_public_node","reply_error","terror","native_targeted_grad_commit_error","native_targeted_grad_error_clear_reply","so_audit"].includes(n));
const bootstrap=VM(definitions,tracked),initial=new Uint8Array(Number(139264n+bootstrap.run("so_state_size",[64n,131072n]))),sizeInstructions=bootstrap.steps;
need(bootstrap.run("init_state",[initial,64n,131072n])===1n,"actual whole original source init_state");const initInstructions=bootstrap.steps,initialIdentity=identity(initial);
need(eq(initialIdentity,p.expected_original_initial),"same complete original initialization bytes");
const states={},attempts=[],phases=[],frames=[],observations=[],refusals=[],initialization={source:SOURCE,size_call:{function:"so_state_size",args:["64","131072"],source_instructions:sizeInstructions},init_call:{function:"init_state",args:["complete_initial_buffer","64","131072"],returned:"1",source_instructions:initInstructions},entire_actual_initial:initialIdentity,no_snapshot_injection:true};
const session=Session(definitions,p.complete_original_engine,initial,identity,tracked);let stage="initial",handle=null,refusalPlan=null,finalEmpty=null,failure=null;
function retain(raw,role){const id=identity(raw),key=id.sha256;let row=states[key];if(row){need(eq(row.identity,id),"entire state identity");if(!row.roles.includes(role))row.roles.push(role);}else states[key]={identity:id,roles:[role],complete_delta_from_initial:delta(initial,raw,identity)};return id;}
retain(initial,"complete-original-initial");
const originalRun=session.vm.run.bind(session.vm);
session.vm.run=function(name,args,cap){
 if(name!=="entry")return originalRun(name,args,cap);
 const cloned=retain(args[2],stage+":cloned-committed"),request=identity(args[0]),request_hex=hex(args[0]);
 let returned,error=null;
 try{returned=originalRun(name,args,cap);}
 catch(e){error=e;}
 const instructions=session.vm.steps,trial=retain(args[2],stage+":complete-entry-trial");
 if(error){attempts.push({stage,entry:"entry",source:SOURCE,request,request_hex,complete_cloned_state:cloned,complete_trial_state:trial,entry_error:{type:error.name,message:error.message},complete_failed_output_buffer:identity(args[1]),complete_failed_output_buffer_hex:hex(args[1]),source_instructions:instructions});throw error;}
 const reply=args[1].slice(0,Number(returned));
 attempts.push({stage,entry:"entry",source:SOURCE,request,request_hex,complete_cloned_state:cloned,complete_trial_state:trial,entry_return:String(returned),complete_entry_response:identity(reply),complete_entry_response_hex:hex(reply),source_instructions:instructions});return returned;
};
function finishFrame(before,oldLength){
 retain(session.state,stage+":committed-after");
 if(session.history.length!==oldLength){need(session.history.length===oldLength+1,"one complete public history per command");const row=session.history.at(-1),after=identity(session.state);need(eq(row.before,before)&&eq(row.after,after),"whole public endpoints");phases.push({label:stage,before,after,history_index:oldLength});frames.push({label:stage,request_hex:row.request_hex,expected_response_hex:row.response_hex,expected_status:row.status,expected_committed_state:after});if(row.status!=="0")need(eq(before,after),"all complete committed Owner bytes preserved on refusal");}
 if(input.onProgress)input.onProgress({label:stage,public_commands:session.history.length,entry_attempts:attempts.length,states:Object.keys(states).length});
}
function call(words,label,expected=0,payload=new Uint8Array(0)){stage=label;need(words.length<=8,"original command width");const padded=[...words,...Array(8-words.length).fill(0)],before=retain(session.state,stage+":before"),oldLength=session.history.length;try{return session.enter(padded,payload,label,expected);}finally{finishFrame(before,oldLength);}}
function create(){stage="create-normal-F32-leaf";const before=retain(session.state,stage+":before"),oldLength=session.history.length;try{const row=session.create(fixture.input,stage);need(row.value!==null&&row.value!=="0","actual generation-bearing public handle");handle=row.value;return row;}finally{finishFrame(before,oldLength);}}
function audit(label){need(call([53],label).value==="1","entire public53 Owner audit");}
function inspect(label){const before=session.state.slice(),beforeID=identity(before),t=capture(session.state,handle,0);need(eq(identity(session.state),beforeID),"original full capture reads only");
 need(t.dtype===0&&t.rank===2&&t.width===4&&t.numel==="4"&&eq(t.shape,[2,2])&&eq(t.strides,[2,1])&&t.offset_bytes==="0"&&t.requires_grad==="1"&&t.physical_hex===fixture.input.physical_hex&&t.logical_hex===fixture.input.physical_hex,"entire independent input geometry/physical/value bits");
 need(t.complete_descriptor_words[25]==="1"&&t.complete_descriptor_words[50]==="0"&&t.complete_descriptor_words[26]==="0","one public reference, no private binding or parent reference");
 const query=queryPlan(t);need(eq(query.query_words(handle),[202,1,2,handle])&&eq(query.read_words(handle),[202,1,3,handle]),"same original202 query and read route");
 const q=call(query.query_words(handle),label+":query"),r=call(query.read_words(handle),label+":read"),qb=fromHex(q.response_hex),rb=fromHex(r.response_hex);
 need(qb.length===64+8*query.query_fields.length&&eq(Array.from({length:query.query_fields.length},(_,i)=>String(session.get(qb,64+8*i))),query.query_fields),"all original public query words");
 need(rb.length===64+fixture.input.physical_hex.length/2&&hex(rb.slice(64))===fixture.input.physical_hex,"entire actual public read");
 need(session.state.length===before.length&&session.state.every((x,i)=>x===before[i]),"whole Owner unchanged across complete202 query/read");
 observations.push({label,state:beforeID,tensor:t,query_history_index:phases.length-2,read_history_index:phases.length-1});return t;
}
try{
 audit("initial-complete-Owner-audit");
 create();
 need(call([202,1,1,handle],"enable-normal-leaf-requires-grad").value===handle,"requires-grad setter preserves handle");
 inspect("normal-leaf-before-refusals");
 refusalPlan=refusalAPI.preparePublic202RefusalPlan(handle,identity);
 for(const f of refusalPlan.frames){const before=session.state.slice(),row=call(f.words,f.label,Number(f.expected_status));need(row.request_hex===f.request_hex&&eq(row.request,f.request),"whole original planned request");
  const compared=refusalAPI.verifyReceivedPublic202Refusal(f,before,session.state,fromHex(row.response_hex),identity);
  need(row.attempts.length===1&&row.attempts[0].entry_status===f.expected_status&&row.attempts[0].semantic_error_commit==="0"&&row.attempts[0].discarded_trial===true,"one original failed trial discarded without special142 commit");
  refusals.push({...compared,history_index:session.history.length-1,complete_history:row,expected_original_status:f.expected_status,trial:row.attempts[0].complete_trial_state});
 }
 inspect("normal-leaf-after-refusals");
 need(eq(observations[0].tensor,observations[1].tensor)&&eq(observations[0].state,observations[1].state),"all84 words, complete object rows, refs and data unchanged across all3 refusals");
 audit("Owner-before-final-release");
 call([202,1,4,handle],"release-normal-leaf");
 audit("final-complete-Owner-audit");
 finalEmpty=observeEmpty(session.state,[]);
 need(finalEmpty.live_nodes.length===0&&Object.keys(finalEmpty.seen).length===0,"complete original final-empty reverse table and descriptor census");
 need(session.history.length===13&&phases.length===13&&frames.length===13&&refusals.length===3&&eq(refusals.map(x=>x.expected_original_status),["7","1","1"]),"entire declared public population, no omitted or extra command");
}catch(error){failure={stage,type:error.name,message:error.message,stack:String(error.stack??"")};retain(session.state,"complete-failure-committed");if(session.last_trial)retain(session.last_trial,"complete-last-trial-after-failure");}
const report={schema:"heptatorch.current3434.public202.normal-refusal.actual-source-case.v1",status:failure?"FAIL_COMPLETE_CURRENT3434_NORMAL_PUBLIC202_REFUSAL_SOURCE_TRAJECTORY":"PASS_COMPLETE_CURRENT3434_NORMAL_PUBLIC202_REFUSAL_SOURCE_TRAJECTORY",source:SOURCE,source_functions:parsed.functions,case:fixture,complete_preparation_identity:input.complete_preparation_identity??null,complete_original_initial_state_hex:hex(initial),original_initial:initialIdentity,complete_original_initialization:initialization,complete_states:states,public_source_histories:session.history,complete_original_entry_attempts:attempts,phases,complete_native_replay_frames:frames,complete_refusal_plan:refusalPlan,complete_actual_refusals:refusals,complete_tensor_observations:observations,actual_created_handle:handle,final:identity(session.state),complete_final_empty_Owner:finalEmpty,actual_public_commands:session.history.length,actual_source_entry_attempts:attempts.length,actual_source_growth_retries:session.history.reduce((n,r)=>n+r.attempts.filter(a=>a.discarded_trial_retry_from_original_committed===true).length,0),actual_distinct_complete_states:Object.keys(states).length,actual_refused_public_commands:session.history.filter(x=>x.status!=="0").length,complete_tracked_source_execution:{tracked,blocks:[...session.vm.coverage.blocks].sort(),edges:[...session.vm.coverage.edges].sort(),calls:[...session.vm.coverage.calls].sort()},failure,ordinary_creation_and_cleanup_only:true,Owner_bytes_injected_or_mutated_by_harness:false,original_engine_and_session_unchanged:true,original_instruction_depth_retry_and_buffer_limits_unchanged:true,current3434_HIA_changed:false,existing122_161_or_workflow_changed:false,HIA_source_VM_executed:true,Python_executed:false,native_executed:false,Torch_executed:false,new_fallback9_failed_audit_exercised:false,unrestricted202_qualification:false,qualification:"HOLD"};
return report;
}