function reviewCatStackInitialStop(report,packet,identity){
"use strict";
const need=(x,m)=>{if(!x)throw Error("root normal99 stop: "+m);},same=(a,b,m)=>need(JSON.stringify(a)===JSON.stringify(b),m),ev=s=>new Function("return ("+s+"\n);")(),unhex=s=>{need(typeof s==="string"&&s.length%2===0&&/^[0-9a-f]*$/.test(s),"whole canonical hex");return Uint8Array.from(s.match(/../g)||[],x=>parseInt(x,16));},hex=a=>Array.from(a,x=>x.toString(16).padStart(2,"0")).join("");
need(report.status==="FAIL_NORMAL_PUBLIC_CAT_STACK_VARIABLE_PARENT_SOURCE_CASE"&&report.error.event_index===24&&report.counts.public_commands===25&&report.counts.entry_attempts===26,"actual preserved first observer stop");
same(report.complete_fixture,packet.complete_fixture,"whole fixture unchanged");same(report.complete_original_public_plan,packet.complete_public_plan,"whole99 plan unchanged");same(report.execution_code_identities,packet.fixed_code_identities,"entire actual execution source identities");
const initial=unhex(report.complete_initial_state.hex);same(identity(initial),report.complete_initial_state.identity,"whole initial Owner");
const states={},delta=ev(packet.complete_original_byte_delta),capture=ev(packet.complete_tensor_capture);
for(const[key,row]of Object.entries(report.complete_states)){
 const d=row.complete_delta_from_initial;need(key===row.identity.sha256&&Number.isSafeInteger(d.result_length)&&d.result_length>=0,"whole state key and length");same(d.base,identity(initial),"complete delta base");same(d.result,row.identity,"delta result identity");
 const raw=new Uint8Array(d.result_length);raw.set(initial.subarray(0,Math.min(initial.length,raw.length)));let end=0;
 for(const r of d.complete_byte_differences){const before=unhex(r.before_hex),after=unhex(r.after_hex);need(Number.isSafeInteger(r.offset)&&r.offset>=end&&before.length===after.length&&after.length>0&&r.offset+after.length<=raw.length,"whole disjoint delta interval");same(hex(raw.subarray(r.offset,r.offset+before.length)),r.before_hex,"whole original interval");raw.set(after,r.offset);end=r.offset+after.length;}
 same(identity(raw),row.identity,"complete reconstructed actual Owner");same(delta(initial,raw,identity),d,"all original byte differences regenerated without omission");states[key]=raw;
}
need(Object.keys(states).length===10,"all ten actual original states");
const state=pin=>{const raw=states[pin.sha256];need(raw,"every endpoint present");same(identity(raw),pin,"every whole endpoint identity");return raw;};
const plan=ev(packet.complete_plan_builder)(packet.complete_fixture,identity);
need(report.phases.length===25&&report.public_source_histories.length===25&&report.native_frames.length===25,"all25 complete public records");
for(let n=0;n<25;n++){
 const phase=report.phases[n],event=plan.events[n],frame=report.native_frames[n],history=report.public_source_histories[n];
 need(phase.event_index===n&&phase.label===event.label&&history.label===event.label,"full actual public order "+n);
 need(history.status==="0"&&frame.expected_status==="0"&&event.expected_status==="0","all executed normal public commands succeeded");
 need(frame.request_hex===hex(plan.encode_public_frame(event,report.all_returned_public_handles))&&frame.request_hex===history.request_hex,"whole planned request bytes "+n);
 need(frame.expected_response_hex===history.response_hex,"whole original actual response "+n);
 state(phase.before);state(phase.after);
 if(event.whole_owner_unchanged)same(phase.before,phase.after,"whole query/read/audit unchanged "+n);
}
for(const e of report.complete_original_entry_attempts){state(e.complete_cloned_state);state(e.complete_trial_state);need(e.complete_response_extent_known===true&&!e.exception,"whole actual entry result received");const response=unhex(e.complete_entry_response_hex);same(identity(response),e.complete_entry_response,"whole original entry response");need(Number(e.entry_return)===response.length,"all original returned extents");}
const final=state(report.final_committed_state),roles=Object.keys(report.all_returned_public_handles),comparisons=[];
for(const role of roles){
 const phase=report.phases.find(p=>p.label==="create:"+role||p.label==="forward:"+role);need(phase,"original normal producer for "+role);
 const before=capture(state(phase.after),report.all_returned_public_handles[role]),after=capture(final,report.all_returned_public_handles[role]),differences={};
 for(const k of Object.keys(before))if(JSON.stringify(before[k])!==JSON.stringify(after[k]))differences[k]=Array.isArray(before[k])?before[k].flatMap((v,i)=>JSON.stringify(v)===JSON.stringify(after[k][i])?[]:[{index:i,before:v,after:after[k][i]}]):{before:before[k],after:after[k]};
 comparisons.push({role,original_normal_construction_state:phase.after,current_state:report.final_committed_state,complete_before_capture:before,complete_after_capture:after,complete_changed_fields:differences});
}
return{schema:"heptatorch.legacy3434.catstack-first-observer-stop-complete-byte-review.v1",status:"COMPLETE_ACTUAL_FAILURE_BYTES_RECONSTRUCTED_NOT_RECLASSIFIED",whole_initial:identity(initial),complete_state_identities:Object.values(report.complete_states).map(x=>x.identity),original_public_commands:25,original_entry_attempts:26,all25_original_public_statuses_zero:true,original_error:report.error,complete_six_tensor_comparisons:comparisons,source_or_reader_cause_not_assumed:true,source_HIA_reexecuted:false,native_executed:false,Torch_executed:false};
}
