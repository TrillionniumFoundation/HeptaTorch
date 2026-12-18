function reviewRank2PostBackwardLeafFailure(input,identity){
 const ev=s=>new Function("return ("+s+"\n);")(),r=JSON.parse(input.raw),p=JSON.parse(input.inputRaw),checks=[];
 const norm=x=>Array.isArray(x)?x.map(norm):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])])):x,eq=(x,y)=>JSON.stringify(norm(x))===JSON.stringify(norm(y)),need=(v,s)=>{if(!v)throw Error("rank2 failed evidence: "+s);checks.push(s);};
 const pin=x=>({bytes:x.bytes,sha256:x.sha256});
 need(eq(identity(input.raw),pin(input.reportLocator))&&eq(identity(input.inputRaw),pin(input.inputLocator)),"entire frozen report and execution input");
 need(r.status==="FAIL_COMPLETE_FINITE_CURRENT3424_NONRETAINING_PUBLIC_SOURCE_MODEL"&&r.mode==="candidate"&&r.case.name==="f32-three-matmul-all-rank2-legacy-inline-freed10-contract"&&r.coverage_case_index===3,"exact separately named legacy freed10 case");
 need(eq(r.case,p.complete_case)&&r.case.freed_backward_expected_error===10&&eq(pin(r.complete_execution_input),pin(input.inputLocator)),"entire frozen legacy-contract fixture and expected10");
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
 const last=r.public_source_histories.at(-1);
 need(r.failed_stage===last.label&&last.label==="input-final-before-release:a:query"&&last.status==="9"&&last.request_words[0][0]==="202"&&last.request_words[0][2]==="2"&&r.error.message.includes("observed 9 expected 0"),"exact final input query failure remains expected0 actual9");
 need(eq(r.public_source_histories.filter(x=>x.request_words[0][0]==="57").map(x=>[x.label,x.status]),[["wrong-seed-atomic-refusal","2"],["backward-first-retained","0"],["backward-second-freeing","0"],["after-freed-ordinary57","10"]]),"both actual backward cycles and both exact original refusals");
 need(numeric.filter(x=>x.label.startsWith("forward-result:")).length===3&&numeric.filter(x=>x.label.startsWith("first-gradient:")).length===3&&numeric.filter(x=>x.label.startsWith("second-gradient:")).length===3,"all three forward and both three-leaf gradients captured");
 need(r.public_source_histories.length===76&&entry===77&&wholeStates.length===31&&observations.length===20&&r.complete_native_replay_frames.length===75,"complete exact failure population");
 for(let i=0;i<r.phases.length;i++){const ph=r.phases[i],h=r.public_source_histories[i];need(ph.history_index===i&&ph.label===h.label&&eq(ph.before,h.before)&&eq(ph.after,h.after),"complete original phase "+i);}
 const publicCaptureReads=[];
 for(const x of r.complete_tensor_observations){
  const q=r.public_source_histories.find(h=>h.label===x.label+":query"),rd=r.public_source_histories.find(h=>h.label===x.label+":read"),a=x.tensor;
  need(q&&rd&&q.status==="0"&&rd.status==="0"&&q.request_words[0][3]===a.handle&&rd.request_words[0][3]===a.handle&&q.request_words[0][2]==="2"&&rd.request_words[0][2]==="3","complete query/read pair actual token and action "+x.label);
  need(q.request_words[0][0]===String(x.public_protocol_opcode)&&rd.request_words[0][0]===String(x.public_protocol_opcode),"actual route exactly captured protocol "+x.label);
  need(eq(q.before,q.after)&&eq(rd.before,rd.after)&&eq(q.after,rd.before)&&eq(rd.after,x.state),"all Owner bytes unchanged by both observations "+x.label);
  const qb=dec.hex(q.response_hex,"whole actual query"),rb=dec.hex(rd.response_hex,"whole actual read");
  need(qb.length===64+8*a.complete_expected_public_query.length&&eq(Array.from({length:a.complete_expected_public_query.length},(_,j)=>String(dec.get(qb,64+8*j,"query value"))),a.complete_expected_public_query),"every public query field from whole actual memory "+x.label);
  need(rb.length===64+a.logical_hex.length/2&&rd.response_hex.slice(128)===a.logical_hex,"every original public read byte "+x.label);
  if(x.label==="seed-after-all-graph-actions")need(a.logical_hex===p.complete_reference.seed.logical_hex&&eq(a.shape,p.complete_reference.seed.shape),"complete final seed unchanged");
  publicCaptureReads.push({label:x.label,opcode:x.public_protocol_opcode,query:q.response,read:rd.response,whole_Owner_unchanged:true});
 }
 const d=JSON.parse(input.diagnosisRaw);
 need(eq(identity(input.diagnosisRaw),pin(input.diagnosisLocator))&&eq(pin(d.actual_report),pin(input.reportLocator))&&eq(pin(d.input),pin(input.inputLocator))&&eq(d.source,r.source),"complete original diagnosis and source/report/input binding");
 need(d.all_original_HIA_unchanged===true&&d.requires_full_same_state_protocol_diagnosis===true&&!d.actual_native&&!d.actual_Torch,"diagnosis remains bounded unqualified source data");
 need(eq(d.failed_history,last)&&eq(d.complete_original_entry_attempt,r.complete_original_entry_attempts.at(-1))&&eq(d.state_identity,last.before),"whole original failed history and entry unchanged");
 need(d.complete_original_initial_state_hex===r.complete_original_initial_state_hex&&eq(d.complete_state_delta,r.complete_states[last.before.sha256]),"entire original initial and failed committed-state delta");
 const first=r.complete_tensor_observations.find(x=>x.label==="input:a"),beforeTensor=capture(state(first.state),first.tensor.handle),afterTensor=capture(state(last.before),first.tensor.handle);
 need(eq(beforeTensor,d.complete_initial_input_capture)&&eq(afterTensor,d.complete_final_input_capture),"independent complete pre/post input captures");
 const descriptorDifferences=beforeTensor.complete_descriptor_words.flatMap((v,i)=>v===afterTensor.complete_descriptor_words[i]?[]:[{word:i,offset:i*8,before:v,after:afterTensor.complete_descriptor_words[i]}]);
 need(eq(descriptorDifferences,d.complete_descriptor_differences)&&eq(descriptorDifferences,[{word:11,offset:88,before:"0",after:"1"},{word:21,offset:168,before:"0",after:"2"},{word:26,offset:208,before:"0",after:"1"}]),"exact three changed descriptor words and all other81 equal");
 for(const k of Object.keys(beforeTensor))if(k!=="complete_descriptor_words")need(eq(beforeTensor[k],afterTensor[k]),"entire unchanged capture field "+k);
 const traversalTransitions=[];
 for(const h of r.public_source_histories.slice(3)){
  const pre=String(dec.get(state(h.before),beforeTensor.descriptor_offset+168,"before legacy marker")),post=String(dec.get(state(h.after),beforeTensor.descriptor_offset+168,"after legacy marker"));
  if(pre!==post)traversalTransitions.push({label:h.label,before:pre,after:post,status:h.status});
 }
 need(eq(traversalTransitions,[{label:"backward-first-retained",before:"0",after:"1",status:"0"},{label:"backward-second-freeing",before:"1",after:"2",status:"0"}]),"legacy marker advances in both actual successful backward epochs");
 const idx=JSON.parse(input.sourceIndexRaw);
 need(eq(identity(input.sourceIndexRaw),{bytes:1660,sha256:"5c846cdf687610e9bd9805184ac99420cc34d77e386dad666cb1c157c7823c94"})&&eq(idx.candidate,r.source)&&idx.functions===3424,"exact four-part whole3424 source index");
 const sourcePartBindings=[];
 for(const id of [1,3]){const meta=idx.parts[id],raw=input.sourceParts[id];need(typeof raw==="string"&&raw.length===meta.bytes&&eq(identity(raw),pin(meta)),"entire original source part "+id);sourcePartBindings.push(meta);}
 const functionBindings=[];
 for(const [name,row]of Object.entries(d.complete_original_functions)){
  const part=idx.parts.find(x=>row.offset>=x.start&&row.offset+row.bytes<=x.end_exclusive),raw=part&&input.sourceParts[part.part];
  need(typeof raw==="string"&&eq(identity(row.complete_source),pin(row))&&raw.slice(row.offset-part.start,row.offset-part.start+row.bytes)===row.complete_source,"entire original HIA function bound at exact whole-source offset "+name);
  functionBindings.push({name,offset:row.offset,bytes:row.bytes,sha256:row.sha256,source_part:part.blob});
 }
 need(functionBindings.length===10,"all ten original diagnostic function bodies bound");
 need(!r.public_source_histories.some(x=>x.label==="final-complete-Owner-audit"),"final lifecycle not completed and not qualified");
 return {schema:"heptatorch.current3424.rank2-post-backward-leaf-failure-root-complete-receipt-review.v1",status:"ACTUAL_FAILURE_PRESERVED_AND_COMPLETE_RECEIVED_BYTES_REVIEWED",source:r.source,report:input.reportLocator,execution_input:input.inputLocator,failed_stage:r.failed_stage,expected_final_status:0,actual_final_status:Number(last.status),checks,diagnosis:input.diagnosisLocator,descriptor_differences:descriptorDifferences,legacy_traversal_marker_transitions:traversalTransitions,all_original_function_bindings:functionBindings,complete_source_part_bindings:sourcePartBindings,all_public_capture_reads:publicCaptureReads,all_states:wholeStates,all_public_histories:histories,all_tensor_captures:observations,all_verified_numeric_observations:numeric,public_commands:r.public_source_histories.length,entry_attempts:entry,growth_retries:growth,complete_states:wholeStates.length,source_model_rerun_by_root:false,final_empty_Owner_executed:false,expected_error_changed_by_this_review:false,separate_legacy_freed10_fixture:true,fixture_changed_by_this_review:false,HIA_changed:false,native:false,Torch:false,qualification:"HOLD"};
}