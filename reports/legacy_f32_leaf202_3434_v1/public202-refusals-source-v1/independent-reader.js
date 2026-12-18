function reviewCurrent3434Public202Refusals(preparation, report, identity) {
"use strict";
const checks=[],stateRows=[];
function need(v,m){if(!v)throw Error("independent current3434 refusal data: "+m);checks.push(m);}
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function bytes(h){need(typeof h==="string"&&/^(?:[0-9a-f]{2})*$/.test(h),"canonical complete byte hex");return Uint8Array.from(h.match(/../g)||[],x=>parseInt(x,16));}
const hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
function sameBytes(a,b,label){need(a.length===b.length,label+" length");for(let i=0;i<a.length;i++)if(a[i]!==b[i])throw Error("independent current3434 refusal data: "+label+" byte "+i);checks.push(label+" entire bytes");}
function pin(b,p,label){need(eq(identity(b),p),label+" complete identity");}
function word(b,at){need(Number.isSafeInteger(at)&&at>=0&&at+8<=b.length,"whole word extent");let n=0n;for(let i=7;i>=0;i--)n=(n<<8n)|BigInt(b[at+i]);return n;}
need(report.schema==="heptatorch.current3434.public202.normal-refusal.actual-source-case.v1"&&report.status==="PASS_COMPLETE_CURRENT3434_NORMAL_PUBLIC202_REFUSAL_SOURCE_TRAJECTORY"&&report.failure===null,"complete successful independent source trajectory");
need(eq(report.source,preparation.source)&&report.source_functions===3434&&eq(report.case,preparation.fixture),"whole fixed source and complete independent fixture");
need(report.HIA_source_VM_executed===true&&report.Python_executed===false&&report.native_executed===false&&report.Torch_executed===false&&report.qualification==="HOLD","source VM only, no qualification transfer");
need(report.Owner_bytes_injected_or_mutated_by_harness===false&&report.original_engine_and_session_unchanged===true&&report.current3434_HIA_changed===false&&report.existing122_161_or_workflow_changed===false,"whole original code and independent execution scope");
const initial=bytes(report.complete_original_initial_state_hex);pin(initial,preparation.expected_original_initial,"original initial");pin(initial,report.original_initial,"report original initial");
const all={};
for(const [sha,row]of Object.entries(report.complete_states)){
 const d=row.complete_delta_from_initial;
 need(sha===row.identity.sha256&&eq(d.base,report.original_initial)&&eq(d.result,row.identity),"whole state/delta original base and result");
 need(Number.isSafeInteger(d.result_length)&&d.result_length>=0&&d.result_length===row.identity.bytes&&d.full_bytes_compared===d.result_length,"all complete result extent");
 need(d.base_normalization==="truncate or extend with zero bytes to result_length before applying every recorded difference","exact original delta normalization");
 const result=new Uint8Array(d.result_length);result.set(initial.slice(0,d.result_length));
 sameBytes(bytes(d.truncated_base_tail_hex),initial.slice(Math.min(initial.length,d.result_length)),"whole omitted base tail");
 let end=0;
 for(const diff of d.complete_byte_differences){const before=bytes(diff.before_hex),after=bytes(diff.after_hex);
  need(before.length===after.length&&before.length>0&&Number.isSafeInteger(diff.offset)&&diff.offset>=end&&diff.offset+after.length<=result.length,"all ordered nonoverlapping in-bounds complete differences");
  sameBytes(result.slice(diff.offset,diff.offset+before.length),before,"whole recorded before interval");result.set(after,diff.offset);end=diff.offset+after.length;
 }
 pin(result,row.identity,"restored full state "+sha);need(Array.isArray(row.roles)&&row.roles.length>0&&new Set(row.roles).size===row.roles.length,"all state roles preserved");
 all[sha]=result;stateRows.push({identity:row.identity,roles:row.roles,full_bytes_restored:result.length,complete_difference_count:d.complete_byte_differences.length});
}
function state(id){need(Object.hasOwn(all,id.sha256),"every referenced state is retained");const raw=all[id.sha256];pin(raw,id,"referenced state");return raw;}
const H=report.public_source_histories,A=report.complete_original_entry_attempts,P=report.phases,F=report.complete_native_replay_frames;
need(H.length===13&&P.length===13&&F.length===13&&report.actual_public_commands===13,"all13 original public frames");
let previous=report.original_initial,attemptCursor=0,growth=0,refused=0;
const commandLabels=["initial-complete-Owner-audit","create-normal-F32-leaf","enable-normal-leaf-requires-grad","normal-leaf-before-refusals:query","normal-leaf-before-refusals:read","202-query-reserved-w4","202-query-zero-public-handle","202-release-zero-public-handle","normal-leaf-after-refusals:query","normal-leaf-after-refusals:read","Owner-before-final-release","release-normal-leaf","final-complete-Owner-audit"];
const completeFrames=[];
for(let i=0;i<H.length;i++){
 const h=H[i],before=state(h.before),after=state(h.after),request=bytes(h.request_hex),response=bytes(h.response_hex);
 need(h.label===commandLabels[i]&&eq(h.before,previous)&&P[i].history_index===i&&P[i].label===h.label&&eq(P[i].before,h.before)&&eq(P[i].after,h.after),"whole public chain and phase "+i);
 pin(request,h.request,"request"+i);pin(response,h.response,"response"+i);
 need(word(request,0)===3688527548797375560n&&word(request,8)===1n&&word(request,16)===BigInt(request.length)&&word(request,24)===0n&&h.request_words.length===1&&h.request_words[0].length===8,"entire original request envelope");
 need(eq(Array.from({length:8},(_,j)=>String(word(request,32+8*j))),h.request_words[0]),"all original request command words");
 need(word(response,0)===3688536413609874504n&&word(response,8)===3n&&String(word(response,24))===h.status,"entire original actual response header");
 need(h.error===String(word(after,0))&&h.family===String(word(after,4088)),"committed error and family derive complete actual Owner");
 need(h.value===(h.status==="0"&&response.length>=64?String(word(response,48)):null),"actual value uses original status and response size");
 need(h.attempts.length>0&&h.attempts.length<=8,"original retry bound");
 for(let j=0;j<h.attempts.length;j++){
  const a=h.attempts[j],e=A[attemptCursor++],clone=state(a.cloned),trial=state(a.complete_trial_state),inner=bytes(a.entry_response_hex);
  pin(inner,a.entry_response,"complete actual inner response");
  need(a.ordinal===j&&BigInt(a.entry_returned)===BigInt(inner.length)&&String(word(inner,24))===a.entry_status&&a.semantic_error_commit==="0","original actual entry result and excluded special commit");
  need(e&&e.stage===h.label&&e.entry==="entry"&&eq(e.source,report.source)&&eq(e.request,h.request)&&e.request_hex===h.request_hex&&eq(e.complete_cloned_state,a.cloned)&&eq(e.complete_trial_state,a.complete_trial_state)&&e.entry_return===a.entry_returned&&eq(e.complete_entry_response,a.entry_response)&&e.complete_entry_response_hex===a.entry_response_hex&&e.source_instructions===a.entry_source_instructions,"every complete original entry record "+(attemptCursor-1));
  need(Number.isSafeInteger(a.entry_source_instructions)&&a.entry_source_instructions>0&&a.entry_source_instructions<=1000000000,"original entry instruction cap");
  need(String(word(clone,139280))===a.slots&&String(word(clone,139288))===a.pool,"complete clone uses actual requested capacities");
  if(a.discarded_trial_retry_from_original_committed===true){growth++;need(a.entry_status==="3"&&j+1<h.attempts.length&&(BigInt(a.hint_slots)>BigInt(a.slots)||BigInt(a.hint_pool)>BigInt(a.pool)),"actual growth trial only when original condition is true");}
  else {need(j===h.attempts.length-1,"only final nonretry attempt commits or refuses");if(a.entry_status==="0"){need(a.committed===true&&eq(a.complete_trial_state,h.after),"whole successful trial committed");sameBytes(response,inner,"complete success outer/inner reply");}else{need(a.discarded_trial===true&&h.status===a.entry_status,"whole failed original trial discarded");sameBytes(before,after,"every original rejected committed Owner");}}
  need(clone.length>=305808&&trial.length===clone.length,"whole source trial buffers retained");
 }
 if(h.status!=="0"){refused++;need(response.length===32,"complete original outer refusal length");sameBytes(before,after,"all refused Owner bytes");}
 need(eq(F[i],{label:h.label,request_hex:h.request_hex,expected_response_hex:h.response_hex,expected_status:h.status,expected_committed_state:h.after}),"complete native future frame uses actual public command only");
 completeFrames.push({index:i,label:h.label,request:h.request,response:h.response,before:h.before,after:h.after,actual_entry_attempts:h.attempts.length,status:h.status});previous=h.after;
}
need(attemptCursor===A.length&&A.length===report.actual_source_entry_attempts&&growth===report.actual_source_growth_retries&&refused===3&&report.actual_refused_public_commands===3,"all actual entry/growth/refusal counts from complete rows");
need(eq(report.final,previous)&&Object.keys(all).length===report.actual_distinct_complete_states,"whole final and all state census");
const planAPI=new Function(preparation.complete_refusal_plan_generator+"\nreturn {preparePublic202RefusalPlan,verifyReceivedPublic202Refusal};")();
const plan=planAPI.preparePublic202RefusalPlan(report.actual_created_handle,identity);
need(eq(plan,report.complete_refusal_plan)&&report.complete_actual_refusals.length===3,"whole original dynamically bound3-error plan");
const fullRefusals=[];
for(let j=0;j<3;j++){const f=plan.frames[j],h=H[5+j],row=report.complete_actual_refusals[j];
 need(h.label===f.label&&h.request_hex===f.request_hex&&h.response_hex===f.expected_response_hex&&h.status===f.expected_status&&row.history_index===5+j&&eq(row.complete_history,h),"complete original expected request and error reply "+j);
 const checked=planAPI.verifyReceivedPublic202Refusal(f,state(h.before),state(h.after),bytes(h.response_hex),identity);
 need(eq(row,{...checked,history_index:5+j,complete_history:h,expected_original_status:f.expected_status,trial:h.attempts[0].complete_trial_state}),"all complete independent refusal records "+j);
 fullRefusals.push({label:f.label,expected_status:f.expected_status,request:h.request,response:h.response,before:h.before,after:h.after,trial:h.attempts[0].complete_trial_state,full_Owner_bytes_compared:h.before.bytes,full_response_hex:h.response_hex});
}
need(H[1].value===report.actual_created_handle&&H[2].value===report.actual_created_handle&&H[2].request_words[0][0]==="202"&&H[11].request_words[0][0]==="202"&&H[11].request_words[0][2]==="4"&&H[11].request_words[0][3]===report.actual_created_handle,"normal public creation/enable/drop exact handle binding");
const capture=eval("("+preparation.complete_tensor_capture+")"),queryPlan=eval("("+preparation.complete_query_plan+")"),obs=report.complete_tensor_observations;
need(obs.length===2,"whole before/after input captures");
for(const [i,o]of obs.entries()){
 const raw=state(o.state),before=raw.slice(),t=capture(raw,report.actual_created_handle,0);sameBytes(raw,before,"original independent data capture reads only");
 need(eq(t,o.tensor)&&t.dtype===0&&t.rank===2&&t.requires_grad==="1"&&t.physical_hex===preparation.fixture.input.physical_hex&&t.logical_hex===preparation.fixture.input.physical_hex,"all actual full Tensor/Storage/Version/data input values");
 const q=queryPlan(t),h=H[o.query_history_index],r=H[o.read_history_index],qb=bytes(h.response_hex),rb=bytes(r.response_hex);
 need(h.request_words[0][0]==="202"&&r.request_words[0][0]==="202"&&qb.length===64+8*q.query_fields.length&&eq(Array.from({length:q.query_fields.length},(_,k)=>String(word(qb,64+8*k))),q.query_fields),"all original202 query fields from independent capture");
 need(rb.length===80&&hex(rb.slice(64))===preparation.fixture.input.physical_hex,"complete original202 logical read");
}
need(eq(obs[0].tensor,obs[1].tensor)&&eq(obs[0].state,obs[1].state),"all descriptor words/object refs/data unchanged across3 refusals");
const empty=eval("("+preparation.complete_original_final_empty_Owner_reader+")")(state(report.final),[]);
need(eq(empty,report.complete_final_empty_Owner)&&empty.live_nodes.length===0&&Object.keys(empty.seen).length===0,"all original final-empty reverse tables/descriptors");
return {schema:"heptatorch.current3434.public202.normal-refusal.independent-data-review.v1",status:"PASS_COMPLETE_CURRENT3434_REFUSAL_DATA_ONLY",source:report.source,report:identity(JSON.stringify(report,null,2)+"\n"),checks:checks.length,complete_checks:checks,actual_public_commands:H.length,actual_entry_attempts:A.length,actual_growth_retries:growth,actual_distinct_complete_states:stateRows.length,actual_refusals:refused,complete_restored_states:stateRows,complete_frames:completeFrames,complete_three_original_refusals:fullRefusals,complete_final_empty_Owner:empty,no_HIA_VM_reexecuted:true,Python_executed:false,native_executed:false,Torch_executed:false,current3434_HIA_changed:false,scope:"Three original202 refusals from ordinary creation and final cleanup; no new fallback9 or failed-audit coverage claim.",qualification:"HOLD"};
}