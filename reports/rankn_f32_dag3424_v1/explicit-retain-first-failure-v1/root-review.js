function reviewExplicitRetain3424FailedPrefix(input,identity){
 const ev=s=>new Function("return ("+s+"\n);")(),r=JSON.parse(input.raw),p=JSON.parse(input.inputRaw),checks=[];
 const norm=x=>Array.isArray(x)?x.map(norm):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])])):x,eq=(x,y)=>JSON.stringify(norm(x))===JSON.stringify(norm(y)),need=(v,s)=>{if(!v)throw Error("retained failed evidence: "+s);checks.push(s);};
 const pin=x=>({bytes:x.bytes,sha256:x.sha256});
 need(eq(identity(input.raw),{bytes:1761947,sha256:"bb9de6a9ec79de0e3637c5a50e2d71121d3bd34f6e16092517d05e1a744ec1fa"})&&eq(identity(input.inputRaw),{bytes:2217362,sha256:"b87205c784d2f8a9640b0611d2407baa7a8188a6516001b26bc8e8a13ed84cc9"}),"entire immutable failed report and961544 packet");
 need(r.status==="FAIL_COMPLETE_FINITE_CURRENT3424_EXPLICIT_RETAIN_PUBLIC_SOURCE_MODEL"&&r.mode==="explicit-retain","original explicit-retain FAIL");
 const fixture=p.complete_fixtures.cases[0],c=fixture.case,reference=fixture.reference;
 need(eq(r.case,c)&&c.name==="f32-three-matmul-shared-internal-ancestor-explicit-nonleaf-retain-three-cycles","complete original fixture");
 need(eq(ev(p.complete_fixture_generator)(p.complete_parent_cases,p.complete_reverse_reference,identity),p.complete_fixtures),"whole independent fixtures and three-round references");
 need(eq(r.source,p.source)&&eq(r.source,{bytes:11231760,sha256:"fe13b79194639806fbb6c2cb005ea4ce9ab0db8cbb1577215d4c718963f9d11e"}),"whole HIA source unchanged");
 for(const [k,v]of Object.entries(p.fixed_code_identities))need(eq(identity(p[k]),v),"complete fixed code "+k);
 need(r.scope.actual_received_whole_HIA_source_model&&r.scope.whole_current3424&&!r.scope.actual_python&&!r.scope.actual_native&&!r.scope.actual_Torch&&r.scope.production_qualification==="HOLD","failure source-only HOLD");
 need(r.public_source_histories.length===66&&r.complete_original_entry_attempts.length===67&&Object.keys(r.complete_states).length===24&&r.complete_tensor_observations.length===34,"entire failed prefix census");
 const dec=ev(p.complete_state_decoder)(identity,b=>identity(b).sha256),initial=dec.hex(r.complete_original_initial_state_hex,"whole initial"),capture=ev(p.complete_tensor_capture),cache=new Map(),wholeStates=[];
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
 need(entry===r.complete_original_entry_attempts.length&&r.complete_native_replay_frames.length===r.public_source_histories.length,"all entries and all completed replay frames; final failing request retained separately");
 need(eq(current,r.actual_committed)&&r.phases.length===r.public_source_histories.length,"whole final committed failure state and completed phases");

 const flags={},stateFlags=new Map([[r.original_initial.sha256,{}]]),tokens={},seenLabels=new Set();
 for(let i=0;i<r.public_source_histories.length;i++){
  const h=r.public_source_histories[i],w=h.request_words[0],bytes=dec.hex(h.response_hex,"whole reply");
  need(!seenLabels.has(h.label),"unique public stage "+h.label);seenLabels.add(h.label);
  need(eq(r.phases[i],{label:h.label,before:h.before,after:h.after,history_index:i}),"complete exact phase "+i);
  if(h.status==="0"){
   need(bytes.length>=64&&eq(Array.from({length:6},(_,j)=>String(dec.get(bytes,j*8,"reply header"))),["3688536413609874504","3","1","0",w[0],"0"]),"whole successful response header "+i);
   need(String(dec.get(bytes,48,"value"))===h.value&&dec.get(bytes,56,"payload length")===BigInt(bytes.length-64),"entire response value and payload extent "+i);
  }
  if(h.label.startsWith("create:"))tokens[h.label.slice(7)]=h.value;
  if(h.label.startsWith("forward:"))tokens[h.label.slice(8)]=h.value;
  if(w[0]==="93"&&h.status==="0"){need(h.value==="1"&&c.retain_nonleaf_names.some(n=>tokens[n]===w[1]),"actual retain target");flags[w[1]]=1;}
  const snapshot={...flags};if(stateFlags.has(h.after.sha256))need(eq(stateFlags.get(h.after.sha256),snapshot),"same complete state has same retain flags");else stateFlags.set(h.after.sha256,snapshot);
 }
 const observations=[],numeric=[],byLabel=new Map(),query=ev(p.complete_query_plan);
 for(const x of r.complete_tensor_observations){
  need(!byLabel.has(x.label),"unique capture "+x.label);byLabel.set(x.label,x);
  const expectedFlag=(stateFlags.get(x.state.sha256)||{})[x.tensor.handle]||0;
  const a=capture(state(x.state),x.tensor.handle,expectedFlag);need(eq(a,x.tensor),"entire descriptor/Tensor/Storage/Version/geometry/data "+x.label);
  let expected=null;
  if(x.label.startsWith("forward-result:"))expected=reference.forward[x.label.slice(15)];
  else if(x.label==="seed-before")expected=reference.seed;
  else if(x.label.startsWith("cycle1-gradient:"))expected=fixture.expected_gradient_cycles[0][x.label.slice(16)];
  else if(x.label==="cycle1-duplicate-public-owner:m")expected=fixture.expected_gradient_cycles[0].m;
  if(expected){need(eq(a.shape,expected.shape)&&a.logical_hex===expected.logical_hex,"entire exact finite reference "+x.label);numeric.push({label:x.label,logical_hex:a.logical_hex,shape:a.shape});}
  if(x.label.startsWith("input:")){const v=c.inputs[x.label.slice(6)];need(a.physical_hex===v.physical_hex&&eq(a.shape,v.shape)&&eq(a.strides,v.strides)&&a.offset_bytes===String(v.offset*a.width),"entire original physical input "+x.label);}
  const qh=r.public_source_histories.find(h=>h.label===x.label+":query"),rh=r.public_source_histories.find(h=>h.label===x.label+":read");
  if(qh||rh){
   need(qh&&rh&&eq(qh.before,x.state)&&eq(qh.after,x.state)&&eq(rh.before,x.state)&&eq(rh.after,x.state),"query and read each preserve whole Owner "+x.label);
   const plan=query(a),pad=ws=>[...ws,...Array(8-ws.length).fill(0)].map(String);
   need(eq(qh.request_words,[pad(plan.query_words(a.handle))])&&eq(rh.request_words,[pad(plan.read_words(a.handle))]),"entire query and read requests "+x.label);
   const qb=dec.hex(qh.response_hex,"query"),rb=dec.hex(rh.response_hex,"read");
   need(qb.length===64+plan.query_fields.length*8&&eq(plan.query_fields,Array.from({length:plan.query_fields.length},(_,i)=>String(dec.get(qb,64+8*i,"query field")))),"all public geometry fields "+x.label);
   need(rb.length===64+a.logical_hex.length/2&&rh.response_hex.slice(128)===a.logical_hex,"all public logical bytes "+x.label);
  }
  observations.push({label:x.label,state:x.state,handle:a.handle,retained_enabled:a.retained_enabled,full_tensor:identity(JSON.stringify(a))});
 }

 for(const op of c.operations){const h=r.public_source_histories.find(h=>h.label==="forward:"+op.name);need(h&&eq(h.request_words,[[32,tokens[op.a],tokens[op.b],0,0,0,0,0].map(String)])&&h.value===tokens[op.name],"complete original graph edge "+op.name);}
 for(const name of c.retain_nonleaf_names){
  for(const[prefix,opcode,value]of [["retain-default:",94,"0"],["retain-initial-gradient-empty:",91,"0"],["retain-enable:",93,"1"],["retain-enabled-query:",94,"1"],["retain-enable-again:",93,"1"]]){
   const h=r.public_source_histories.find(h=>h.label===prefix+name);need(h&&h.status==="0"&&h.value===value&&eq(h.request_words,[[opcode,tokens[name],0,0,0,0,0,0].map(String)]),"entire retain control "+prefix+name);if(prefix!=="retain-enable:")need(eq(h.before,h.after),"whole read/idempotent enable "+prefix+name);
  }
  const b=byLabel.get("Saved-first.before:"+name).tensor,a=byLabel.get("Saved-first.after:"+name).tensor;
  need(b.retained_enabled===1&&a.retained_enabled===1&&b.complete_descriptor_words[35]!=="0"&&b.complete_descriptor_words[36]!=="0"&&eq(b.complete_descriptor_words.slice(35,37),a.complete_descriptor_words.slice(35,37))&&b.complete_descriptor_words[41]==="0"&&a.complete_descriptor_words[41]==="0","both original Saved handles retained across first backward "+name);
 }
 need(eq(r.public_source_histories.filter(h=>h.request_words[0][0]==="57").map(h=>[h.label,h.status,h.request_words[0][3]]),[["wrong-seed-atomic-refusal","2","1"],["backward-first-retained","0","1"]]),"only wrong-seed rejection and successful first retained backward");
 for(const name of [...Object.keys(c.inputs),...c.retain_nonleaf_names]){
  const h=r.public_source_histories.find(h=>h.label==="wrong-seed-empty-gradient:"+name),a=byLabel.get("wrong-seed-empty:target:"+name).tensor;
  need(h&&h.status==="0"&&h.value==="0"&&eq(h.before,h.after)&&a.complete_descriptor_words[45]==="0"&&a.complete_descriptor_words[48]==="0"&&a.complete_descriptor_words[49]==="0","entire empty binding after wrong seed "+name);
 }
 for(const name of["a","b","c","m"]){const g=byLabel.get("cycle1-gradient:"+name).tensor,t=byLabel.get("cycle1-binding:target:"+name).tensor;need(t.complete_descriptor_words[45]==="1"&&t.complete_descriptor_words[48]===g.node&&t.complete_descriptor_words[49]===g.complete_descriptor_words[40]&&BigInt(g.complete_descriptor_words[50])>=1n,"actual full private gradient binding "+name);}
 const last=r.public_source_histories.at(-1),before=byLabel.get("cycle1-gradient:m").tensor,after=byLabel.get("cycle1-duplicate-public-owner:m").tensor;
 need(r.failed_stage===last.label&&last.label==="cycle1-duplicate-public-gradient:m"&&last.status==="0"&&r.error.message.endsWith("duplicate getter adds one actual public reference without changing values"),"original assertion failure after successful duplicate getter");
 need(last.value===before.handle&&after.handle===before.handle&&eq(last.before,byLabel.get("cycle1-gradient:m").state)&&eq(last.after,byLabel.get("cycle1-duplicate-public-owner:m").state),"same actual public gradient before and after");
 const publicCount=word=>{const n=BigInt(word),low=n&4294967295n;return n===1n?1n:(n>>32n)===1n&&low>=2n?low:0n;};
 need(before.complete_descriptor_words[25]==="1"&&after.complete_descriptor_words[25]==="4294967298"&&publicCount(after.complete_descriptor_words[25])===publicCount(before.complete_descriptor_words[25])+1n,"packed public count is one then two");
 const b=state(last.before),a=state(last.after),diff=[];need(b.length===a.length&&a.length===699024,"complete state lengths");
 for(let i=0;i<a.length;i++)if(a[i]!==b[i])diff.push({offset:i,before:b[i],after:a[i]});
 need(eq(diff,[{offset:before.descriptor_offset+200,before:1,after:2},{offset:before.descriptor_offset+204,before:0,after:1}]),"entire699024-byte changes only two packed-count bytes");
 const project=t=>({dtype:t.dtype,shape:t.shape,strides:t.strides,offset_bytes:t.offset_bytes,physical_hex:t.physical_hex,logical_hex:t.logical_hex,storage:t.complete_descriptor_words[27],version_handle:t.complete_descriptor_words[28],version:t.complete_Version_row[2]});
 need(eq(project(before),project(after)),"entire gradient projection equal");
 need(!r.public_source_histories.some(h=>h.label==="backward-second-retained"||h.label==="final-complete-Owner-audit"),"later rounds and cleanup remain unexecuted");
 return{schema:"heptatorch.current3424.explicit-retain.failed-packed-count-root-review.v1",status:"ACTUAL_FAILURE_PRESERVED_AND_COMPLETE_RECEIVED_PREFIX_REVIEWED",source:r.source,report:identity(input.raw),execution_input:identity(input.inputRaw),failed_stage:r.failed_stage,checks,all_states:wholeStates,all_public_histories:histories,all_tensor_captures:observations,all_verified_numeric_observations:numeric,public_commands:r.public_source_histories.length,entry_attempts:entry,growth_retries:growth,complete_states:wholeStates.length,duplicate_getter:{status:0,handle:last.value,raw_before:before.complete_descriptor_words[25],raw_after:after.complete_descriptor_words[25],decoded_before:"1",decoded_after:"2",whole_Owner_differences:diff,full_projection_unchanged:true,original_raw_plus_one_assertion_failed:true},source_model_rerun_by_root:false,original_failure_reclassified:false,final_empty_Owner_executed:false,HIA_changed:false,native:false,Torch:false,qualification:"HOLD"};
}