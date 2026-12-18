function replayNormal99SharedIncomingObserverOnOriginal25(input,identity){
"use strict";
const need=(v,m)=>{if(!v)throw Error("normal99 original25 observer replay: "+m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),unhex=s=>Uint8Array.from(s.match(/../g)||[],x=>parseInt(x,16));
need(eq(identity(input.complete_report_raw),{bytes:1271171,sha256:"b8acf67a00966bfe4da7fc70d2e0044302c28746e0a5986dbe5bd554fa43de8e"}),"whole unchanged original failed report");
const r=JSON.parse(input.complete_report_raw),p=input.original_execution_input,d=input.complete_observer_derivation;
need(eq(identity(d.complete_original),{bytes:11033,sha256:"f970e274972d9601a5ca191382da7559bb7bd298cf0f65ff3efc6c347c0c8b44"})&&d.complete_original===p.complete_boundary_reader,"entire original failing observer");
let previous=d.complete_original;
const editReports=[];
for(const e of d.edits){need(eq(identity(previous),e.original)&&previous.slice(e.at,e.at+e.before.length)===e.before&&previous.split(e.before).length===2,"whole observer forward premise");const next=previous.slice(0,e.at)+e.after+previous.slice(e.at+e.before.length);need(eq(identity(next),e.current)&&next.split(e.after).length===2&&next.replace(e.after,e.before)===previous&&next.slice(0,e.at)+e.before+next.slice(e.at+e.after.length)===previous,"entire observer forward and both inverses");editReports.push({label:e.label,original:e.original,current:e.current,whole_forward_and_two_inverses:true});previous=next;}
need(previous===d.complete_current&&eq(identity(previous),d.current)&&d.edits.length===10,"complete isolated observer revision");
need(eq(identity(p.complete_tensor_capture),{bytes:4649,sha256:"5f2eb4198fa376f3cf531ea508f76b9b0363cb72d984a6b4cbeb4f139108fa96"}),"original complete capture unchanged");
need(eq(identity(p.complete_original_final_empty_Owner_reader),{bytes:6990,sha256:"5d02a5e6925b105da421dc359062a24dc8137d61fdb7aed74578f9a934255de5"}),"original complete empty Owner reader unchanged");
need(eq(identity(p.complete_original_byte_delta),{bytes:1295,sha256:"bfcbbb37b9cfddea87b9f79a1fc0bfe8985f1f57e3c0fba878ac16182a7e2bb6"}),"whole original delta source");
const capture=eval("("+p.complete_tensor_capture+")"),empty=eval("("+p.complete_original_final_empty_Owner_reader+")"),byteDelta=eval("("+p.complete_original_byte_delta+")"),observer=eval("("+d.complete_current+")"),originalObserver=eval("("+d.complete_original+")"),initial=unhex(r.complete_initial_state.hex),cache=new Map();
need(eq(identity(initial),r.complete_initial_state.identity),"whole original initial state");
function state(pin){if(cache.has(pin.sha256))return cache.get(pin.sha256);const item=r.complete_states[pin.sha256],delta=item.complete_delta_from_initial;need(eq(item.identity,pin)&&eq(delta.result,pin)&&eq(delta.base,r.complete_initial_state.identity),"entire state delta links");const raw=new Uint8Array(delta.result_length);raw.set(initial.slice(0,raw.length));for(const change of delta.complete_byte_differences){const a=unhex(change.before_hex),b=unhex(change.after_hex);need(a.length===b.length&&change.offset>=0&&change.offset+a.length<=raw.length,"complete authentic difference extent");for(let i=0;i<a.length;i++)need(raw[change.offset+i]===a[i],"all original bytes");raw.set(b,change.offset);}need(eq(identity(raw),pin)&&eq(byteDelta(initial,raw,identity),delta),"whole state and original canonical delta");cache.set(pin.sha256,raw);return raw;}
need(r.status==="FAIL_NORMAL_PUBLIC_CAT_STACK_VARIABLE_PARENT_SOURCE_CASE"&&r.counts.public_commands===25&&r.counts.entry_attempts===26&&r.public_source_histories.every(h=>h.status==="0"),"complete original successful commands and failed observer scope");
const tokens={},live=[],baselines={},tableBaselines={},gradientBaselines={},workBaselines={},observations=[],plan=p.complete_public_plan;
let reproducedOriginalFailure=null;
for(let i=0;i<25;i++){
 const e=plan.events[i],h=r.public_source_histories[i];need(e.index===i&&h.label===e.label,"every original event association");
 if(e.bind_result){tokens[e.bind_result]=r.all_returned_public_handles[e.bind_result];need(tokens[e.bind_result]===h.value,"whole originally returned handle");live.push(e.bind_result);baselines[e.bind_result]=capture(state(h.after),tokens[e.bind_result]);}
 const boundary=plan.capture_boundaries.find(b=>b.after_event===i);if(!boundary)continue;
 const raw=state(h.after),before=identity(raw),args={raw,boundary,tokens,live_roles:live.slice(),baselines,table_baselines:tableBaselines,gradient_baselines:gradientBaselines,work_baselines:workBaselines,plan,identity,captureTensor:capture,observeEmptyOwner:empty};
 if(i===24){let error=null;try{originalObserver(args);}catch(ex){error={name:ex.name,message:ex.message};}need(error&&error.message===r.error.message&&eq(identity(raw),before),"same whole authentic stopped state reproduces original exact observer error without writes");reproducedOriginalFailure=error;}
 const now=observer(args);need(eq(identity(raw),before)&&eq(now.complete_state,h.after),"new pure observer preserves every complete Owner byte");
 const prior=r.complete_boundary_observations.find(x=>x.after_event===i);
 if(prior){const reduced={...now};delete reduced.complete_reference_conservation;delete reduced.complete_original_work_lifecycle;reduced.scope=prior.scope;need(eq(reduced,prior),"all previously recorded original boundary values remain byte-for-byte equivalent");}
 for(const [name,value]of Object.entries(now.table_records))if(!tableBaselines[name])tableBaselines[name]=value;
 for(const [name,value]of Object.entries(now.complete_original_work_lifecycle))if(!workBaselines[name])workBaselines[name]=value.original_baseline;
 observations.push(now);
}
need(observations.length===3&&observations.map(x=>x.after_event).join(",")==="12,19,24"&&reproducedOriginalFailure,"exact two previous boundaries and one originally stopped boundary");
const last=observations[2],bound=last.active_gradient_bindings;
need(bound.a.complete_gradient_capture.logical_hex===plan.reference.gradients.cat.a.logical_hex&&bound.b.complete_gradient_capture.logical_hex===plan.reference.gradients.cat.b.logical_hex,"both original actual bound gradient logical values equal the frozen independent math");
need(bound.b.complete_gradient_capture.offset_bytes==="8"&&bound.b.complete_gradient_capture.complete_descriptor_words[27]===last.tensors.seed_cat.complete_descriptor_words[27]&&bound.b.complete_gradient_capture.complete_descriptor_words[28]===last.tensors.seed_cat.complete_descriptor_words[28],"actual source-derived incoming alias retained exactly");
return{schema:"heptatorch.normal99.shared-incoming-observer-original25-replay.v1",status:"PASS_READ_ONLY_OBSERVER_REPLAY_OF_ORIGINAL25_NO_HIA_RERUN",original_report:identity(input.complete_report_raw),original_execution_status:r.status,complete_observer_edits:editReports,observer:d.current,complete_original_failure_reproduced:reproducedOriginalFailure,complete_reconstructed_states:[...cache.keys()].map(k=>r.complete_states[k].identity),complete_three_boundary_observations:observations,unchanged_previous_boundary_observations:2,newly_checked_original_stopped_boundary:24,entire_99_case_qualified:false,HIA_VM_invoked:false,Owner_modified:false,original_report_modified:false};
}