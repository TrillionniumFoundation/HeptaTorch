function reviewRank2CompleteFailure(input,identity){
 const ev=s=>new Function("return ("+s+"\n);")(),r=JSON.parse(input.raw),p=JSON.parse(input.inputRaw),checks=[];
 const norm=x=>Array.isArray(x)?x.map(norm):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])])):x,eq=(x,y)=>JSON.stringify(norm(x))===JSON.stringify(norm(y)),need=(v,s)=>{if(!v)throw Error("rank2 failed evidence: "+s);checks.push(s);};
 const pin=x=>({bytes:x.bytes,sha256:x.sha256});
 need(eq(identity(input.raw),pin(input.reportLocator))&&eq(identity(input.inputRaw),pin(input.inputLocator)),"entire frozen report and execution input");
 need(r.status==="FAIL_COMPLETE_FINITE_CURRENT3424_NONRETAINING_PUBLIC_SOURCE_MODEL"&&r.mode==="candidate"&&r.case.name==="f32-three-matmul-all-rank2"&&r.coverage_case_index===3,"exact original failing case");
 need(eq(r.case,p.complete_case)&&r.case.freed_backward_expected_error===7&&eq(pin(r.complete_execution_input),pin(input.inputLocator)),"entire frozen fixture and unchanged expected7");
 need(eq(r.source,{bytes:11231760,sha256:"fe13b79194639806fbb6c2cb005ea4ce9ab0db8cbb1577215d4c718963f9d11e"}),"whole HIA source unchanged");
 for(const [k,v] of Object.entries(p.fixed_code_identities))need(eq(identity(p[k]),v),"complete fixed code "+k);
 need(r.scope.actual_received_whole_HIA_source_model&&r.scope.whole_current3424&&!r.scope.actual_python&&!r.scope.actual_native&&!r.scope.actual_Torch&&r.scope.production_qualification==="HOLD","failure remains source-only HOLD");
 const dec=ev(input.decoderCode)(identity,b=>identity(b).sha256),initial=dec.hex(r.complete_original_initial_state_hex,"whole initial"),capture=ev(p.complete_tensor_capture),cache=new Map(),wholeStates=[];
 need(eq(identity(initial),r.original_initial),"entire original initial");
 const state=pin=>{if(pin.sha256===r.original_initial.sha256){need(eq(pin,r.original_initial),"original initial pin");return initial;}
  if(cache.has(pin.sha256))return cache.get(pin.sha256);
  const row=r.complete_states[pin.sha256];need(row&&eq(row.identity,pin),"complete state row");
  const a=dec.decodeRow(initial,r.original_initial,pin.sha256,row).bytes;need(eq(identity(a),pin),"complete decoded state identity");cache.set(pin.sha256,a);while(cache.size>3)cache.delete(cache.keys().next().value);return a;};
 for(const [key,row] of Object.entries(r.complete_states)){const b=state(row.identity);need(key===row.identity.sha256,"whole state key");wholeStates.push({sha256:key,bytes:b.length});}
 let current=r.original_initial,entry=0,growth=0;const histories=[];
 for(let i=0;i<r.public_source_histories.length;i++){
  const h=r.public_source_histories[i],req=dec.hex(h.request_hex,"whole request"),res=dec.hex(h.response_hex,"whole response");
  need(eq(h.before,current)&&eq(identity(req),h.request)&&eq(identity(res),h.response),"whole frame chain and byte identities "+i);
  need(req.length>=96&&dec.get(req,0,"magic")===3688527548797375560n&&dec.get(req,8,"version")===1n&&dec.get(req,16,"length")===BigInt(req.length)&&dec.get(req,24,"reserved")===0n,"whole request header "+i);
  need(eq(h.request_words,[Array.from({length:8},(_,j)=>String(dec.get(req,32+j*8,"command")))]),"all request command words "+i);
  need(res.length>=32&&String(dec.get(res,24,"status"))===h.status,"entire actual public response status "+i);
  for(const a of h.attempts){const e=r.complete_original_entry_attempts[entry++];
   need(e&&e.stage===h.label&&e.entry==="entry"&&eq(e.source,r.source)&&eq(e.request,h.request)&&e.request_hex===h.request_hex,"whole actual entry association "+i);
   need(eq(e.complete_cloned_state,a.cloned)&&eq(e.complete_trial_state,a.complete_trial_state)&&e.entry_return===a.entry_returned&&eq(e.complete_entry_response,a.entry_response)&&e.complete_entry_response_hex===a.entry_response_hex&&e.source_instructions===a.entry_source_instructions,"every original entry field "+i);
   state(e.complete_cloned_state);state(e.complete_trial_state);
   const bytes=dec.hex(e.complete_entry_response_hex,"whole attempt response");need(eq(identity(bytes),e.complete_entry_response)&&bytes.length===Number(e.entry_return)&&String(dec.get(bytes,24,"attempt status"))===a.entry_status,"whole actual trial response "+i);
  }
  const last=h.attempts.at(-1);need(last&&h.status===last.entry_status,"final actual entry status "+i);
  if(h.status==="0")need(eq(h.response,last.entry_response)&&h.response_hex===last.entry_response_hex&&last.committed===true&&eq(h.after,last.complete_trial_state),"whole successful entry response and trial committed "+i);
  else need(res.length===32&&eq(Array.from({length:4},(_,j)=>String(dec.get(res,j*8,"original public refusal"))),["3688536413609874504","3","0",h.status])&&last.discarded_trial===true&&!Object.hasOwn(last,"committed")&&eq(h.after,h.before),"original exact public refusal normalization and whole trial discard "+i);
  for(const retry of h.attempts.slice(0,-1))need(retry.entry_status==="3"&&retry.discarded_trial_retry_from_original_committed===true&&retry.semantic_error_commit==="0","original bounded growth retry "+i);
  growth+=h.attempts.length-1;current=h.after;state(current);
  if(i<r.complete_native_replay_frames.length){const f=r.complete_native_replay_frames[i];need(f.label===h.label&&f.request_hex===h.request_hex&&f.expected_response_hex===h.response_hex&&f.expected_status===h.status&&eq(f.expected_committed_state,h.after),"entire pre-failure replay frame "+i);}
  histories.push({label:h.label,status:h.status,request:h.request,response:h.response,before:h.before,after:h.after,attempts:h.attempts.length});
 }
 need(entry===r.complete_original_entry_attempts.length&&r.complete_native_replay_frames.length===r.public_source_histories.length-1,"all entries and all completed replay frames; final failing request retained separately");
 need(eq(current,r.actual_committed)&&r.phases.length===r.public_source_histories.length-1,"whole final committed failure state and completed phases");
 const observations=[],numeric=[];
 for(const x of r.complete_tensor_observations){
  const a=capture(state(x.state),x.tensor.handle);need(eq(a,x.tensor),"all captured fields "+x.label);
  let expected=null;
  if(x.label.startsWith("forward-result:"))expected=p.complete_reference.forward[x.label.slice(15)];
  else if(x.label==="seed-before")expected=p.complete_reference.seed;
  else for(const prefix of ["first-gradient:","second-gradient:","held-first-after-clear:","held-first-after-second:"])if(x.label.startsWith(prefix))expected=p.complete_reference.leaf_gradients[x.label.slice(prefix.length)];
  if(expected){need(eq(a.shape,expected.shape)&&a.logical_hex===expected.logical_hex,"whole frozen exact values "+x.label);numeric.push({label:x.label,logical_hex:a.logical_hex,shape:a.shape});}
  if(x.label.startsWith("input:")){const v=p.complete_case.inputs[x.label.slice(6)];need(a.physical_hex===v.physical_hex&&eq(a.shape,v.shape)&&eq(a.strides,v.strides)&&a.offset_bytes===String(v.offset*a.width),"whole original physical input "+x.label);}
  observations.push({label:x.label,state:x.state,full_tensor:identity(JSON.stringify(a))});
 }
 const last=r.public_source_histories.at(-1),modern=!!p.legacy_inline_protocol_mode;
 need(r.failed_stage===last.label&&last.status===(modern?"10":"9"),"exact failure boundary preserved");
 if(modern){need(last.label==="after-freed-ordinary57"&&r.error.message.includes("observed 10 expected 7"),"freed contract mismatch unchanged");need(eq(r.public_source_histories.filter(x=>x.request_words[0][0]==="57").map(x=>[x.label,x.status]),[["wrong-seed-atomic-refusal","2"],["backward-first-retained","0"],["backward-second-freeing","0"],["after-freed-ordinary57","10"]]),"both actual backward cycles and both refusals");need(numeric.filter(x=>x.label.startsWith("forward-result:")).length===3&&numeric.filter(x=>x.label.startsWith("first-gradient:")).length===3&&numeric.filter(x=>x.label.startsWith("second-gradient:")).length===3,"all three forward and both three-leaf gradients captured");}
 else need(last.label==="forward-result:m:query"&&last.request_words[0][0]==="202"&&r.error.message.includes("observed 9 expected 0"),"original incorrect query route failure preserved");
 need(!r.public_source_histories.some(x=>x.label==="final-complete-Owner-audit"),"final lifecycle not completed and not qualified");
 return {schema:"heptatorch.current3424.rank2-failure-root-complete-receipt-review.v1",status:"ACTUAL_FAILURE_PRESERVED_AND_COMPLETE_RECEIVED_BYTES_REVIEWED",source:r.source,report:input.reportLocator,execution_input:input.inputLocator,failed_stage:r.failed_stage,expected_final_status:modern?7:0,actual_final_status:Number(last.status),checks,all_states:wholeStates,all_public_histories:histories,all_tensor_captures:observations,all_verified_numeric_observations:numeric,public_commands:r.public_source_histories.length,entry_attempts:entry,growth_retries:growth,complete_states:wholeStates.length,source_model_rerun_by_root:false,final_empty_Owner_executed:false,expected_error_changed:false,fixture_changed:false,HIA_changed:false,native:false,Torch:false,qualification:"HOLD"};
}