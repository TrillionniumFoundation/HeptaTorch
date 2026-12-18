function reviewCurrent3392FillFailure(raw, expectedIdentity, expectedFixture, identity) {
const need=(x,m)=>{if(!x)throw Error("case13 full failure: "+m);};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function hex(s){need(typeof s==="string"&&s.length%2===0&&/^[0-9a-f]*$/.test(s),"canonical whole hex");return Uint8Array.from(s.match(/../g)||[],x=>parseInt(x,16));}
function same(a,b){return a.length===b.length&&a.every((v,i)=>v===b[i]);}
function word(bytes,offset){need(offset>=0&&offset+8<=bytes.length,"whole u64");let n=0n;for(let i=7;i>=0;i--)n=(n<<8n)|BigInt(bytes[offset+i]);return n.toString();}
need(eq(identity(raw),expectedIdentity),"whole original failure report identity");
const f=JSON.parse(raw);
need(f.status==="FAIL_COMPLETE_FINITE_CURRENT3392_NONRETAINING_PUBLIC_SOURCE_MODEL"
 &&f.failed_stage==="public-inplace-no-grad-fill"&&eq(f.case,expectedFixture),"exact failed original fixture/stage");
need(f.source.bytes===11120421&&f.source.sha256==="6de5aee85232dcce0c897e092f9e3a1143e74466201894a283e2b6a3292a901f","exact original3392 source");
const initial=hex(f.complete_original_initial_state_hex);need(eq(identity(initial),f.original_initial),"whole actual original initialization");
const states=new Map(),stateProof=[];
for(const [key,row]of Object.entries(f.complete_states)){
 const d=row.complete_delta_from_initial;need(eq(d.base,f.original_initial)&&eq(d.result,row.identity)&&row.identity.sha256===key
 &&Number.isSafeInteger(d.result_length)&&d.result_length===row.identity.bytes&&d.result_length>=0
 &&d.full_bytes_compared===d.result_length,"whole delta framing");
 const b=new Uint8Array(d.result_length);b.set(initial.subarray(0,Math.min(b.length,initial.length)));
 need(same(hex(d.truncated_base_tail_hex),initial.subarray(Math.min(b.length,initial.length))),"all truncated base bytes");
 let end=0,changed=0;
 for(const x of d.complete_byte_differences){
  const before=hex(x.before_hex),after=hex(x.after_hex),at=x.offset;
  need(Number.isSafeInteger(at)&&at>=end&&before.length===after.length&&before.length>0&&at+before.length<=b.length,"ordered disjoint complete deltas");
  need(same(b.subarray(at,at+before.length),before),"each whole original delta byte");
  need(before.some((v,i)=>v!==after[i]),"actual byte difference");
  b.set(after,at);end=at+after.length;changed+=after.length;
 }
 need(eq(identity(b),row.identity),"whole reconstructed state "+key);
 states.set(key,b);stateProof.push({identity:row.identity,complete_delta_rows:d.complete_byte_differences.length,complete_recorded_byte_ranges:changed});
}
need(states.size===13&&f.public_source_histories.length===28&&f.complete_original_entry_attempts.length===29,"complete failed prefix census");
function bound(id){need(states.has(id.sha256)&&eq(f.complete_states[id.sha256].identity,id),"full independently verified state reference");return states.get(id.sha256);}
let count=0;const frames=[];
for(const h of f.public_source_histories){
 const request=hex(h.request_hex),response=hex(h.response_hex);need(eq(identity(request),h.request)&&eq(identity(response),h.response),"whole request/response "+h.label);
 bound(h.before);bound(h.after);
 for(const a of h.attempts){
  const e=f.complete_original_entry_attempts[count++];
  need(e.stage===h.label&&e.entry==="entry"&&eq(e.source,f.source)&&eq(e.request,h.request)&&e.request_hex===h.request_hex
   &&eq(e.complete_cloned_state,a.cloned)&&eq(e.complete_trial_state,a.complete_trial_state)
   &&eq(e.complete_entry_response,a.entry_response)&&e.complete_entry_response_hex===a.entry_response_hex
   &&e.entry_return===a.entry_returned,"every complete original entry binding");
  bound(a.cloned);bound(a.complete_trial_state);
  need(eq(identity(hex(a.entry_response_hex)),a.entry_response),"every whole entry response");
 }
 frames.push({label:h.label,request:h.request,response:h.response,before:h.before,after:h.after,attempts:h.attempts.length,status:h.status});
}
need(count===29,"all original entry attempts consumed once");
const last=f.public_source_histories.at(-1),entry=f.complete_original_entry_attempts.at(-1),attempt=last.attempts[0];
const request=hex(last.request_hex),response=hex(last.response_hex),entryResponse=hex(entry.complete_entry_response_hex);
const words=Array.from({length:8},(_,i)=>word(request,32+i*8));
need(request.length===96&&eq(words,["201","1","1","4311744513","1048576000","1","0","0"])
 &&eq(last.request_words,[words]),"original public201 fill0.25 explicit no_grad request");
need(last.label===f.failed_stage&&last.status==="9"&&response.length===32&&word(response,24)==="9"
 &&entryResponse.length===64&&entry.entry_return==="64"&&word(entryResponse,24)==="9"
 &&word(entryResponse,32)==="201"&&word(entryResponse,40)==="9","actual original entry and public error9");
need(last.attempts.length===1&&attempt.discarded_trial===true&&attempt.semantic_error_commit==="0"
 &&attempt.hint_slots==="0"&&attempt.hint_pool==="0","actual failing trial discarded without growth or semantic commit");
const before=bound(last.before),after=bound(last.after),committed=bound(f.actual_committed),trial=bound(f.last_trial);
need(same(before,after)&&same(after,committed)&&eq(entry.complete_cloned_state,f.actual_committed)
 &&eq(entry.complete_trial_state,f.last_trial),"all actual committed Owner bytes unchanged");
const changes=[];for(let i=0;i<trial.length;i++)if(trial[i]!==committed[i])changes.push({offset:i,committed:committed[i],discarded_trial:trial[i]});
need(!f.public_source_histories.some(h=>h.request_words.some(w=>w[0]===String(f.case.backward_opcode))),"backward and Saved Version6 not yet attempted");
return {schema:"heptatorch.current3392.actual201-fill-failure-root-data-review.v1",status:"CONFIRMED_ORIGINAL_CASE13_FILL_FAILURE9_SAVED_VERSION6_UNREACHED",
 source:f.source,whole_report:expectedIdentity,original_case_unchanged:true,complete_states:stateProof,complete_public_frames:frames,
 complete_original_entry_attempts:29,failed_stage:f.failed_stage,original_expected_fill_status:0,actual_fill_status:9,
 complete_request_words:words,actual_unchanged_committed:f.actual_committed,complete_discarded_trial:f.last_trial,
 complete_discarded_trial_byte_changes:changes,all_committed_bytes_unchanged:true,backward_executed:false,Saved_Version6_verified:false,
 HIA_reexecuted_by_data_reviewer:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}