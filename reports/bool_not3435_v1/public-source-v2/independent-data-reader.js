function reviewBoolNot3435PublicData(p,r,identity) {
"use strict";
const checks=[];function need(v,m){if(!v)throw Error("Bool3435 independent data: "+m);checks.push(m);}
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
function bytes(h){need(typeof h==="string"&&/^(?:[0-9a-f]{2})*$/.test(h),"canonical complete hex");return Uint8Array.from(h.match(/../g)||[],x=>parseInt(x,16));}
function pin(raw,id,label){need(eq(identity(raw),id),label+" full identity");}
function word(raw,at){need(Number.isSafeInteger(at)&&at>=0&&at+8<=raw.length,"full word bounds");let x=0n;for(let i=7;i>=0;i--)x=x*256n+BigInt(raw[at+i]);return x;}
function same(a,b,label){need(a.length===b.length&&a.every((v,i)=>v===b[i]),label+" all bytes");}
need(r.status==="PASS_COMPLETE_BOOL_NOT3435_PUBLIC_SOURCE_TRAJECTORY"&&r.failure===null,"complete successful second source trajectory");
need(r.source_functions===3435&&eq(r.source,p.source)&&eq(r.case,p.fixture),"full frozen source and independent fixture");
need(r.HIA_source_VM_executed===true&&r.native_executed===false&&r.Torch_executed===false&&r.Python_executed===false&&r.runtime_qualified===false,"precise source-only scope");
need(r.Owner_bytes_injected_or_mutated_by_harness===false&&r.original_engine_and_session_unchanged===true&&r.original_instruction_depth_retry_and_buffer_limits_unchanged===true,"original creation and execution limits");
const initial=bytes(r.complete_original_initial_state_hex);pin(initial,r.original_initial,"original initial");pin(initial,p.expected_original_initial,"fixed original initialization");
const restored={},stateRows=[];
for(const [sha,row] of Object.entries(r.complete_states)){
 const d=row.complete_delta_from_initial;
 need(sha===row.identity.sha256&&eq(d.base,r.original_initial)&&eq(d.result,row.identity),"full delta endpoints");
 need(d.result_length===row.identity.bytes&&d.full_bytes_compared===d.result_length&&Number.isSafeInteger(d.result_length),"entire state extent");
 need(d.base_normalization==="truncate or extend with zero bytes to result_length before applying every recorded difference","exact original delta normalization");
 const raw=new Uint8Array(d.result_length);raw.set(initial.slice(0,raw.length));same(bytes(d.truncated_base_tail_hex),initial.slice(Math.min(initial.length,raw.length)),"complete discarded base tail");
 let end=0;for(const x of d.complete_byte_differences){
  const before=bytes(x.before_hex),after=bytes(x.after_hex);
  need(before.length===after.length&&after.length>0&&Number.isSafeInteger(x.offset)&&x.offset>=end&&x.offset+after.length<=raw.length,"complete ordered disjoint difference");
  same(raw.slice(x.offset,x.offset+before.length),before,"entire original interval");raw.set(after,x.offset);end=x.offset+after.length;
 }
 pin(raw,row.identity,"restored state");restored[sha]=raw;stateRows.push({identity:row.identity,roles:row.roles,full_bytes_restored:raw.length});
}
function state(id){need(Object.hasOwn(restored,id.sha256),"referenced full state retained");const raw=restored[id.sha256];pin(raw,id,"referenced state");return raw;}
const H=r.public_source_histories,A=r.complete_original_entry_attempts,P=r.phases,F=r.complete_native_replay_frames;
need(H.length===25&&P.length===25&&F.length===25&&r.actual_public_commands===25&&A.length===26&&r.actual_source_entry_attempts===26,"complete25 commands and26 entry attempts");
let prior=r.original_initial,entryIndex=0,growth=0,refused=0;
for(let i=0;i<H.length;i++){
 const h=H[i],before=state(h.before),after=state(h.after),request=bytes(h.request_hex),response=bytes(h.response_hex);
 pin(request,h.request,"whole request");pin(response,h.response,"whole response");
 need(eq(h.before,prior)&&eq(P[i],{label:h.label,before:h.before,after:h.after,history_index:i}),"whole committed state and phase chain");
 need(word(request,0)===3688527548797375560n&&word(request,8)===1n&&word(request,16)===BigInt(request.length)&&word(request,24)===0n&&h.request_words.length===1&&h.request_words[0].length===8,"complete request header and width");
 need(eq(Array.from({length:8},(_,j)=>String(word(request,32+8*j))),h.request_words[0]),"all request words bind full bytes");
 need(word(response,0)===3688536413609874504n&&word(response,8)===3n&&word(response,16)===(h.status==="0"?1n:0n)&&word(response,24)===BigInt(h.status),"whole original response magic/version/count/status");
 need(h.value===(h.status==="0"&&response.length>=64?String(word(response,48)):null)&&h.error===String(word(after,0))&&h.family===String(word(after,4088)),"actual value and committed error/family bind complete bytes");
 need(eq(F[i],{label:h.label,request_hex:h.request_hex,expected_response_hex:h.response_hex,expected_status:h.status,expected_committed_state:h.after}),"entire exact native replay frame");
 for(let j=0;j<h.attempts.length;j++){
  const at=h.attempts[j],a=A[entryIndex++],entryResponse=bytes(at.entry_response_hex);
  need(a&&at.ordinal===j&&a.stage===h.label&&a.request_hex===h.request_hex&&eq(a.request,h.request),"complete ordered original entry binding");
  pin(entryResponse,at.entry_response,"whole inner entry reply");
  need(eq(a.complete_cloned_state,at.cloned)&&eq(a.complete_trial_state,at.complete_trial_state)&&a.complete_entry_response_hex===at.entry_response_hex&&eq(a.complete_entry_response,at.entry_response)&&a.entry_return===at.entry_returned,"all inner attempt identities and full response bytes");
  need(Number(at.entry_returned)===entryResponse.length&&word(entryResponse,24)===BigInt(at.entry_status)&&at.semantic_error_commit==="0","original extent/status and no exceptional commit");
  const trial=state(at.complete_trial_state);state(at.cloned);
  need(String(word(trial,48))===at.hint_slots&&String(word(trial,56))===at.hint_pool,"entire original trial growth hints");
  if(at.discarded_trial_retry_from_original_committed===true){need(at.entry_status==="3"&&j<h.attempts.length-1,"only actual bounded capacity retry");growth++;}
  else if(at.entry_status==="0"){need(at.committed===true&&j===h.attempts.length-1&&eq(h.after,at.complete_trial_state)&&h.response_hex===at.entry_response_hex,"whole successful trial committed");}
  else {need(at.discarded_trial===true&&j===h.attempts.length-1&&h.status==="7"&&response.length===32,"original complete refusal");same(before,after,"whole transactional refusal");}
 }
 if(h.status!=="0")refused++;
 prior=h.after;
}
need(entryIndex===A.length&&growth===1&&refused===3&&r.actual_source_growth_retries===1&&r.actual_refused_public_commands===3,"no omitted attempt or extra refusal");
need(eq(prior,r.final),"entire final endpoint");
const handles=r.actual_created_handles;
need(eq(Object.keys(handles),["bool_input","bool_output","i64_input","i64_output","f32_input"]),"exact actual handle population");
for(const [index,name]of [[1,"bool_input"],[4,"bool_output"],[11,"i64_input"],[12,"i64_output"],[15,"f32_input"]])need(H[index].value===handles[name]&&BigInt(handles[name])>0n,"actual public generation-bearing "+name);
const fixedCommands=[
 [0,[53,0,0,0,0,0,0,0]],[4,[157,1,4,handles.bool_input,0,0,0,0]],
 [9,[157,1,4,handles.bool_input,1,0,0,0]],[10,[157,1,1,handles.bool_input,0,0,0,0]],
 [12,[157,1,4,handles.i64_input,0,0,0,0]],[16,[157,1,4,handles.f32_input,0,0,0,0]],
 [17,[147,1,5,handles.f32_input,0,0,0,0]],[18,[147,1,5,handles.i64_input,0,0,0,0]],
 [19,[147,1,5,handles.i64_output,0,0,0,0]],[20,[147,1,5,handles.bool_input,0,0,0,0]],
 [23,[147,1,5,handles.bool_output,0,0,0,0]],[24,[53,0,0,0,0,0,0,0]]
];
for(const [i,words]of fixedCommands)need(eq(H[i].request_words,[words.map(String)]),"all independently fixed command words "+i);
for(const i of [0,17,18,19,20,23,24])need(H[i].value==="1"&&H[i].status==="0","original audit/release returns1 "+i);
for(const i of [9,10,16])need(H[i].status==="7","exact predeclared refusal "+i);
for(const [i,name] of [[1,"bool_input"],[11,"i64_input"],[15,"f32_input"]]){
 const f=p.fixture[name],geometry=[f.dtype,f.shape.length,f.offset,f.storage_elements,...f.shape,...f.strides],req=bytes(H[i].request_hex),n=geometry.length*8,raw=bytes(f.physical_hex);
 need(eq(H[i].request_words,[[147,1,1,96,n,96+n,raw.length,0].map(String)]),"whole original public constructor command");
 need(eq(Array.from({length:geometry.length},(_,j)=>String(word(req,96+8*j))),geometry.map(String)),"every original geometry payload word");
 same(req.slice(96+n),raw,"whole independent physical constructor payload");
}
const capture=eval("("+p.complete_tensor_capture+")"),obs=r.complete_tensor_observations;
need(obs.length===5,"all five original complete tensor observations");
for(const o of obs){
 const raw=state(o.state),before=identity(raw),t=capture(raw,handles[o.name],0);pin(raw,before,"capture reads only");
 need(eq(t,o.tensor),"entire independent84-word capture recomputed from whole Owner");
 const f=o.name==="bool_input"?{...p.fixture.bool_input,logical_hex:p.fixture.bool_input_logical_hex}:p.fixture[o.name];
 need(t.dtype===f.dtype&&eq(t.shape,f.shape)&&eq(t.strides,f.strides)&&t.offset_bytes===String(f.offset*t.width)&&t.physical_hex===f.physical_hex&&t.logical_hex===f.logical_hex,"all fixed geometry and physical/logical bytes");
 const q=H[o.query_history_index],rd=H[o.read_history_index],qb=bytes(q.response_hex),rb=bytes(rd.response_hex);
 need(eq(q.request_words,[[147,1,2,handles[o.name],0,0,0,0].map(String)])&&eq(rd.request_words,[[147,1,3,handles[o.name],0,0,0,0].map(String)]),"exact public query/read routes");
 need(eq(q.before,o.state)&&eq(rd.after,o.state),"whole query/read read-only state");
 need(qb.length===64+8*t.complete_expected_public_query.length&&eq(Array.from({length:t.complete_expected_public_query.length},(_,i)=>String(word(qb,64+8*i))),t.complete_expected_public_query),"all independent public query fields");
 need(rb.length===64+t.logical_hex.length/2&&hex(rb.slice(64))===t.logical_hex,"whole independent public logical read");
}
need(eq(obs[0].tensor,obs[2].tensor)&&eq(obs[1].tensor,obs[4].tensor),"entire unchanged input and output surviving original release");
need(obs[0].tensor.complete_descriptor_words[27]!==obs[1].tensor.complete_descriptor_words[27]&&obs[0].tensor.complete_descriptor_words[28]!==obs[1].tensor.complete_descriptor_words[28],"independent output Storage and Version");
const final=state(r.final),empty=eval("("+p.complete_original_final_empty_Owner_reader+")")(final,[]);
need(eq(empty,r.complete_final_empty_Owner)&&empty.live_nodes.length===0&&Object.keys(empty.seen).length===0,"original full final empty-Owner census independently repeated on received data");
need(Object.keys(empty.complete_eight_tables["1"]).length===0&&Object.keys(empty.complete_eight_tables["3"]).length===0,"no live Tensor or Version after actual release");
for(const edge of ["rankn_i64_unary_tensor.start>dtype","rankn_i64_unary_tensor.dtype>logical","rankn_i64_unary_tensor.dtype>previous","rankn_i64_unary_tensor.start>previous"])need(r.complete_tracked_source_execution.edges.includes(edge),"actual new Bool and retained I64 fallback edge");
return {schema:"heptatorch.bool-not3435.public-source.independent-data-review.v1",status:"PASS_COMPLETE_BOOL_NOT3435_PUBLIC_SOURCE_DATA",source:r.source,public_commands:H.length,entry_attempts:A.length,whole_reconstructed_states:stateRows,refusals:refused,growth_retries:growth,complete_tensor_observations:obs.length,full_final_empty_Owner:empty,check_count:checks.length,checks,HIA_VM_reexecuted:false,native_executed:false,Torch_executed:false,first_failed_execution_preserved:true,runtime_qualified:false,full_pytorch_rewrite_complete:false};
}