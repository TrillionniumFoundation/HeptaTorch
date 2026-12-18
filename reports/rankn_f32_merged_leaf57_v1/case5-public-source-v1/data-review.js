function reviewCompleteMergedLeafCase5Data(report,input,identity) {
 let checks=0;const need=(ok,message)=>{checks++;if(!ok)throw Error("merged-leaf complete data review: "+message);};
 const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
 const eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const id=(raw,expected,label)=>{const actual=identity(raw);need(eq(actual,expected),label+" entire bytes/hash");return actual;};
 const hex=raw=>Array.from(raw,x=>x.toString(16).padStart(2,"0")).join("");
 const unhex=(text,label)=>{need(typeof text==="string"&&/^(?:[0-9a-f]{2})*$/.test(text),label+" canonical complete hex");return Uint8Array.from(text.match(/../g)||[],x=>parseInt(x,16));};
 const integer=(text,label)=>{need(typeof text==="string"&&/^(0|[1-9][0-9]*)$/.test(text),label+" canonical unsigned decimal");const value=BigInt(text);need(value<1n<<64n,label+" exact u64");return value;};
 const q=(raw,at)=>{need(Number.isSafeInteger(at)&&at>=0&&at+8<=raw.length,"whole word bounds");let n=0n;for(let i=7;i>=0;i--)n=n*256n+BigInt(raw[at+i]);return n;};
 const initial=unhex(report.complete_original_initial_state_hex,"initial");
 id(initial,{bytes:305808,sha256:"78e2d654800a1e993068c28d2775a59ec8a7b23551759ddfb164e5a23d67fa3a"},"original public64/131072 empty initial");
 need(eq(report.original_initial,identity(initial)),"initial declared identity");
 id(JSON.stringify(report,null,2)+"\n",{bytes:7237529,sha256:"1400c8de0df08b10d0e84437355e0cb3dad4d53843a049142dafda90987a34b1"},"entire frozen actual source report");
 id(JSON.stringify(input,null,2)+"\n",{bytes:1099006,sha256:"a494c2ea81273013692f51d3294b1f694ec106cacdd81bafad75382370182d87"},"entire frozen execution input");
 need(report.status==="PASS_COMPLETE_FINITE_ORDINARY57_MERGED_LEAF_PUBLIC_SOURCE_MODEL","actual source model terminal success");
 need(eq(report.source,input.complete_candidate_source_index.source)&&eq(report.case,input.complete_case),"source and unchanged complete original fixture binding");
 const originalDelta=eval("("+input.complete_original_byte_delta+")"),originalCapture=eval("("+input.complete_original_tensor_capture+")"),originalEmpty=eval("("+input.complete_original_final_empty_Owner_reader+")");
 const cache=new Map(),stateRows=[],known=new Set();
 function reconstruct(pin) {
  need(pin&&typeof pin.sha256==="string"&&Object.hasOwn(report.complete_states,pin.sha256),"complete state reference exists");
  const row=report.complete_states[pin.sha256];need(eq(row.identity,pin),"complete state reference identity");
  if(cache.has(pin.sha256)){const raw=cache.get(pin.sha256);cache.delete(pin.sha256);cache.set(pin.sha256,raw);return raw;}
  const d=row.complete_delta_from_initial;
  need(eq(d.base,report.original_initial)&&eq(d.result,row.identity),"all state deltas use exact initial base and result");
  need(Number.isSafeInteger(d.result_length)&&d.result_length>0&&d.result_length===pin.bytes&&d.full_bytes_compared===d.result_length,"entire delta extent and comparison count");
  need(d.base_normalization==="truncate or extend with zero bytes to result_length before applying every recorded difference","exact original delta normalization");
  need(d.truncated_base_tail_hex===(d.result_length<initial.length?hex(initial.slice(d.result_length)):""),"entire truncated initial tail");
  const raw=new Uint8Array(d.result_length);raw.set(initial.slice(0,d.result_length));let end=-1;
  for(const change of d.complete_byte_differences){
   const before=unhex(change.before_hex,"delta before"),after=unhex(change.after_hex,"delta after");
   need(Number.isSafeInteger(change.offset)&&change.offset>=0&&change.offset>end&&before.length>0&&before.length===after.length&&change.offset+after.length<=raw.length,"maximal ordered nonoverlapping complete changed intervals");
   for(let j=0;j<before.length;j++)need(raw[change.offset+j]===before[j]&&before[j]!==after[j],"entire original normalized before byte and actual difference");
   raw.set(after,change.offset);end=change.offset+after.length;
  }
  if(!known.has(pin.sha256)){
   id(raw,row.identity,"complete reconstructed state");
   need(eq(originalDelta(initial,raw,identity),d),"complete independent original delta re-encoding");
   need(Array.isArray(row.roles)&&row.roles.length>0&&new Set(row.roles).size===row.roles.length&&row.roles.every(x=>typeof x==="string"),"complete unique state roles");
   stateRows.push({identity:row.identity,roles:row.roles,complete_delta_identity:identity(JSON.stringify(d,null,2)+"\n"),difference_intervals:d.complete_byte_differences.length,full_bytes_compared:raw.length,all_initial_base_bytes_and_result_hash_checked:true});
   known.add(pin.sha256);
  }
  cache.set(pin.sha256,raw);if(cache.size>3)cache.delete(cache.keys().next().value);return raw;
 }
 for(const[sha,row]of Object.entries(report.complete_states)){need(sha===row.identity.sha256&&/^[0-9a-f]{64}$/.test(sha),"state dictionary full SHA key");reconstruct(row.identity);}
 need(stateRows.length===54,"all54 complete states, including every trial and unused state row");
 const histories=report.public_source_histories,phases=report.phases,frames=report.complete_native_replay_frames,entries=report.complete_original_entry_attempts;
 need(histories.length===106&&phases.length===106&&frames.length===106&&entries.length===107,"entire observed command/phase/frame/entry populations");
 let previous=report.original_initial,entryIndex=0,growth=0,refusals=0;const historyRows=[],entryRows=[];
 for(let i=0;i<histories.length;i++){
  const h=histories[i],phase=phases[i],frame=frames[i],request=unhex(h.request_hex,"request"),response=unhex(h.response_hex,"public response");
  id(request,h.request,"public request");id(response,h.response,"public response");
  need(eq(h.before,previous)&&eq(phase.before,h.before)&&eq(phase.after,h.after)&&phase.label===h.label&&phase.history_index===i,"all complete committed phase continuity");
  need(frame.label===h.label&&frame.request_hex===h.request_hex&&frame.expected_response_hex===h.response_hex&&frame.expected_status===h.status&&eq(frame.expected_committed_state,h.after),"entire native replay frame preserved");
  need(q(request,0)===3688527548797375560n&&q(request,8)===BigInt(h.request_words.length)&&q(request,16)===BigInt(request.length)&&q(request,24)===0n,"complete public request envelope");
  for(let r=0;r<h.request_words.length;r++){need(h.request_words[r].length===8,"all eight public words");for(let w=0;w<8;w++)need(q(request,32+r*64+w*8)===integer(h.request_words[r][w],"request word"),"all public command word bytes");}
  need(q(response,0)===0x33305053524f5448n&&q(response,8)===3n&&q(response,24)===integer(h.status,"public status"),"complete public response header/status");
  need(Array.isArray(h.attempts)&&h.attempts.length>=1&&h.attempts.length<=8,"original bounded entry attempts");
  const beforeRaw=reconstruct(h.before);let last=null;
  for(let a=0;a<h.attempts.length;a++){
   const attempt=h.attempts[a],e=entries[entryIndex++],inner=unhex(attempt.entry_response_hex,"entry response");
   need(attempt.ordinal===a&&e.stage===h.label&&e.entry==="entry"&&eq(e.source,report.source),"entire original entry ordinal/stage/source");
   need(e.request_hex===h.request_hex&&eq(e.request,h.request),"complete original entry request identity and bytes");
   need(eq(e.complete_cloned_state,attempt.cloned)&&eq(e.complete_trial_state,attempt.complete_trial_state),"complete original clone/trial references");
   need(e.complete_entry_response_hex===attempt.entry_response_hex&&eq(e.complete_entry_response,attempt.entry_response)&&e.entry_return===attempt.entry_returned&&e.source_instructions===attempt.entry_source_instructions,"complete original entry reply/return/instruction metadata");
   id(inner,attempt.entry_response,"entry response");
   need(BigInt(inner.length)===integer(attempt.entry_returned,"entry extent")&&q(inner,24)===integer(attempt.entry_status,"entry status"),"entire entry return/status bytes");
   need(Number.isSafeInteger(e.source_instructions)&&e.source_instructions>=0&&e.source_instructions<=1000000000,"unchanged original entry instruction bound");
   const cloned=reconstruct(attempt.cloned),trial=reconstruct(attempt.complete_trial_state),slots=integer(attempt.slots,"slots"),pool=integer(attempt.pool,"pool");
   need(q(cloned,139280)===slots&&q(cloned,139288)===pool,"actual complete clone capacity");
   need(q(trial,48)===integer(attempt.hint_slots,"hint slots")&&q(trial,56)===integer(attempt.hint_pool,"hint pool"),"complete actual original entry capacity hints");
   need(attempt.semantic_error_commit==="0","original ordinary57 population excludes targeted semantic-error commit");
   if(a===0&&slots===q(beforeRaw,139280)&&pool===q(beforeRaw,139288))need(eq(attempt.cloned,h.before),"whole normal first clone exactly equals prior committed Owner");
   const retry=attempt.entry_status==="3"&&(BigInt(attempt.hint_slots)>slots||BigInt(attempt.hint_pool)>pool);
   if(retry){
    growth++;need(attempt.discarded_trial_retry_from_original_committed===true&&a<h.attempts.length-1&&attempt.committed===undefined,"complete original capacity trial is discarded before retry");
    const next=h.attempts[a+1];need(BigInt(next.slots)===(BigInt(attempt.hint_slots)>slots?BigInt(attempt.hint_slots):slots)&&BigInt(next.pool)===(BigInt(attempt.hint_pool)>pool?BigInt(attempt.hint_pool):pool),"exact original capacity hint transition");
   }else{
    need(a===h.attempts.length-1,"only last attempt determines public committed result");
    if(attempt.entry_status==="0")need(attempt.committed===true&&eq(h.after,attempt.complete_trial_state)&&h.response_hex===attempt.entry_response_hex,"whole successful trial commits with unchanged complete entry response");
    else need(attempt.discarded_trial===true&&eq(h.after,h.before)&&response.length===32,"whole rejected trial discarded; original compact public refusal");
   }
   entryRows.push({ordinal:entryIndex-1,history_index:i,attempt_ordinal:a,label:h.label,cloned:attempt.cloned,trial:attempt.complete_trial_state,response:attempt.entry_response,entry_status:attempt.entry_status,instructions:e.source_instructions,growth_retry:retry});
   last=attempt;
  }
  need(last.entry_status===h.status,"terminal original entry status equals actual public status");
  const afterRaw=reconstruct(h.after);
  need(h.error===String(q(afterRaw,0))&&h.family===String(q(afterRaw,4088)),"actual committed error/family fields");
  const value=h.status==="0"&&response.length>=64?String(q(response,48)):null;need(h.value===value,"exact actual public value contract");
  if(h.status!=="0"){refusals++;need(eq(h.before,h.after)&&beforeRaw.length===afterRaw.length&&beforeRaw.every((x,k)=>x===afterRaw[k]),"all complete nonzero public responses preserve all committed Owner bytes");}
  historyRows.push({ordinal:i,label:h.label,request:h.request,response:h.response,before:h.before,after:h.after,status:h.status,attempts:h.attempts.length});
  previous=h.after;
 }
 need(entryIndex===entries.length&&growth===1&&refusals===14,"all107 actual entries, one growth retry and14 complete public refusals");
 need(eq(report.final,previous),"complete final committed state continuity");
 const tensorRows=[];
 for(const row of report.complete_tensor_observations){
  const raw=reconstruct(row.state),captured=originalCapture(raw,row.tensor.handle);
  need(eq(captured,row.tensor),"independent entire Tensor/Storage/Version/geometry capture "+row.label);
  const query=histories.find(h=>h.label===row.label+":query"),read=histories.find(h=>h.label===row.label+":read");
  need(query&&read&&query.status==="0"&&read.status==="0"&&eq(query.before,row.state)&&eq(query.after,row.state)&&eq(read.before,row.state)&&eq(read.after,row.state),"complete observation query/read Owner continuity "+row.label);
  const qb=unhex(query.response_hex,"query"),rb=unhex(read.response_hex,"logical read");
  need(qb.length===64+8*captured.complete_expected_public_query.length&&rb.length===64+captured.logical_hex.length/2,"whole observation query/read response extents");
  for(let j=0;j<captured.complete_expected_public_query.length;j++)need(q(qb,64+j*8)===BigInt(captured.complete_expected_public_query[j]),"all original public query fields "+row.label);
  need(hex(rb.slice(64))===captured.logical_hex,"complete public read bytes "+row.label);
  tensorRows.push({label:row.label,state:row.state,complete_capture_identity:identity(JSON.stringify(captured,null,2)+"\n"),Version:captured.complete_Version_row,all_original_complete_fields_equal:true});
 }
 const finalEmpty=originalEmpty(reconstruct(report.final),[]);
 need(eq(finalEmpty,report.complete_final_empty_Owner)&&finalEmpty.live_nodes.length===0,"independent complete original final empty Owner observer");
 const comparison=eval("("+input.complete_source_vs_historical_Torch_reader+")")(report,input.complete_actual_historical_Torch_case,identity);
 need(comparison.status==="PASS_COMPLETE_SOURCE_MODEL_VS_ORIGINAL_ACTUAL_TORCH_FIELDS"&&comparison.comparison_count===322&&comparison.differences.length===0,"all original23 actual Torch observations and322 original14 fields");
 need(comparison.actual_source_model_routing.ordinary57_graph_call&&comparison.actual_source_model_routing.DAG_execute&&comparison.actual_source_model_routing.DAG_deposit_fresh_sum&&comparison.actual_source_model_routing.DAG_leaf_commit&&!comparison.actual_source_model_routing.old_double_pair_backward_called,"actual recorded source VM executes merged DAG and fresh private sum instead of old double pair backward");
 return{schema:"heptatorch.ordinary57-merged-leaf.complete-case5-data-review.v1",status:"PASS_COMPLETE_SOURCE_DATA_AND_ORIGINAL_TORCH_FIELDS_ONLY",checks,source:report.source,complete_state_reviews:stateRows,complete_history_reviews:historyRows,complete_entry_reviews:entryRows,complete_tensor_reviews:tensorRows,actual_growth_retries:growth,actual_public_refusals:refusals,complete_final_empty_Owner:finalEmpty,complete_original_Torch_field_comparison:comparison,original_native_whole_Owner_CAS_received:false,source_VM_reexecuted:false,native_executed:false,Torch_reexecuted:false,old_native_four_observation_Version_mismatches_preserved:true,current_native22_failure_cause_claimed:false,qualification:"HOLD"};
}