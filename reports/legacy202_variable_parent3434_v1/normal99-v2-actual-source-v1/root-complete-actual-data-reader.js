function reviewCompleteNormalCatStack99(a,old,p,identity,onProgress) {
 "use strict";
 let checks=0;const need=(v,m)=>{checks++;if(!v)throw Error("normal99 complete data review: "+m);},eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y),ev=s=>new Function("return ("+s+"\n);")(),hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join(""),unhex=s=>{need(typeof s==="string"&&s.length%2===0&&/^[0-9a-f]*$/.test(s),"canonical entire hex");return Uint8Array.from(s.match(/../g)||[],x=>parseInt(x,16));};
 const q=(b,o)=>{need(Number.isSafeInteger(o)&&o>=0&&o+8<=b.length,"whole u64");let n=0n;for(let k=7;k>=0;k--)n=n*256n+BigInt(b[o+k]);return n;};
 const delta=ev(p.complete_original_byte_delta),capture=ev(p.complete_tensor_capture),observe=ev(p.complete_boundary_reader),empty=ev(p.complete_original_final_empty_Owner_reader),plan=ev(p.complete_plan_builder)(p.complete_fixture,identity);
 need(a.status==="PASS_NORMAL_PUBLIC_CAT_STACK_VARIABLE_PARENT_SOURCE_CASE"&&a.failed_stage===null&&a.error===null,"actual PASS and no failure");
 need(eq(a.source,p.complete_fixture.source)&&eq(a.complete_fixture,p.complete_fixture)&&eq(a.complete_original_public_plan,p.complete_public_plan)&&eq(plan,p.complete_public_plan),"whole exact original source/fixture/regenerated99 plan");
 need(eq(a.execution_code_identities,p.fixed_code_identities),"all actual execution code pins");
 for(const [k,pin]of Object.entries(p.fixed_code_identities))need(eq(identity(p[k]),pin),"whole original implementation "+k);
 need(eq(a.counts,{public_commands:99,entry_attempts:100,complete_states:29,public_query_read_pairs:32,boundaries:9,returned_public_references:10}),"actual fixed populations");
 need(eq(a.complete_initial_state,old.complete_initial_state)&&eq(a.public_source_histories.slice(0,25),old.public_source_histories)&&eq(a.complete_original_entry_attempts.slice(0,26),old.complete_original_entry_attempts)&&eq(a.phases.slice(0,25),old.phases),"whole original failed V1 prefix unchanged:25 histories/26 entries/initial/25 phases");
 const initial=unhex(a.complete_initial_state.hex);need(eq(identity(initial),a.complete_initial_state.identity),"complete original initial Owner");
 const states=new Map(),stateProof=[];
 for(const [sha,row]of Object.entries(a.complete_states)){
  const d=row.complete_delta_from_initial;need(sha===row.identity.sha256&&eq(d.base,a.complete_initial_state.identity)&&eq(d.result,row.identity)&&d.result_length===row.identity.bytes,"whole state binding");
  need(Number.isSafeInteger(d.result_length)&&d.result_length>0&&d.result_length<=1000000,"fixed fixture state extent");
  const raw=new Uint8Array(d.result_length);raw.set(initial.slice(0,d.result_length));let end=0;
  for(const change of d.complete_byte_differences){const before=unhex(change.before_hex),after=unhex(change.after_hex);need(before.length===after.length&&after.length>0&&change.offset>=end&&change.offset+after.length<=raw.length,"complete nonoverlapping delta");need(hex(raw.slice(change.offset,change.offset+before.length))===change.before_hex,"all original before bytes");raw.set(after,change.offset);end=change.offset+after.length;}
  need(eq(identity(raw),row.identity)&&eq(delta(initial,raw,identity),d),"whole reconstructed state and canonical original delta "+sha);states.set(sha,raw);stateProof.push({identity:row.identity,complete_delta_rows:d.complete_byte_differences.length,complete_original_delta_reproduced:true});
  if(onProgress&&states.size%10===0)onProgress({states:states.size});
 }
 need(states.size===29,"all29 complete states");const get=pin=>{need(pin&&states.has(pin.sha256)&&states.get(pin.sha256).length===pin.bytes,"all state reference endpoints resolve");return states.get(pin.sha256);};
 const tokens={},live=new Set(),baselines={},tableBaselines={},gradientBaselines={},workBaselines={},phases=[],responseProof=[],captureProof=[],boundaryProof=[],tableProof=[];let entryAt=0;const allTableCalls=[];
 for(let n=0;n<99;n++){
  const e=plan.events[n],h=a.public_source_histories[n],ph=a.phases[n],fr=a.native_frames[n];need(e.index===n&&h.label===e.label&&ph.label===e.label&&ph.event_index===n&&ph.history_index===n,"ordered complete event identity");
  const wire=plan.encode_public_frame(e,tokens);need(h.request_hex===hex(wire)&&eq(h.request,identity(wire))&&eq(h.request_words,[Array.from({length:8},(_,k)=>String(q(wire,32+8*k)))]),"all original wire request words/payload/identity");
  need(eq(ph.before,h.before)&&eq(ph.after,h.after)&&eq(h.before,n?a.public_source_histories[n-1].after:a.complete_initial_state.identity),"complete public state chain");
  get(h.before);const raw=get(h.after);need(h.status===e.expected_status&&h.status==="0"&&h.error==="0","entire normal command status");
  if(e.whole_owner_unchanged)need(eq(h.before,h.after),"all Owner bytes stable for declared read-only command");
  const response=unhex(h.response_hex);need(eq(identity(response),h.response)&&response.length>=64&&hex(response.slice(0,8))==="48544f5253503033","entire response bytes and magic");
  const words=Array.from({length:7},(_,k)=>String(q(response,8+8*k)));need(eq(words.slice(0,5),["3","1","0",String(q(wire,32)),"0"])&&words[5]===h.value&&BigInt(words[6])===BigInt(response.length-64),"all response header fields and extent");
  if(e.expected_payload_hex!==undefined)need(hex(response.slice(64))===e.expected_payload_hex,"all expected payload bytes");
  need(eq(fr,{label:e.label,event_index:n,request_hex:h.request_hex,expected_response_hex:h.response_hex,planned_expected_status:e.expected_status,expected_status:h.status,expected_committed_state:h.after}),"all native comparison frame fields bind actual source");
  need(ph.entry_attempt_start===entryAt&&ph.entry_attempt_end===entryAt+h.attempts.length,"complete entry ranges without gaps");
  for(let j=0;j<h.attempts.length;j++){
   const t=h.attempts[j],entry=a.complete_original_entry_attempts[entryAt];need(t.ordinal===j&&entry.event_index===n&&entry.stage===e.label&&entry.entry==="entry"&&eq(entry.source,a.source),"exact original entry identity/ordinal/source");
   need(entry.request_hex===h.request_hex&&eq(entry.request,h.request)&&eq(entry.complete_cloned_state,t.cloned)&&eq(entry.complete_trial_state,t.complete_trial_state),"entire entry request and both states");
   get(t.cloned);get(t.complete_trial_state);
   need(entry.entry_return===t.entry_returned&&entry.entry_status===t.entry_status&&eq(entry.complete_entry_response,t.entry_response)&&entry.complete_entry_response_hex===t.entry_response_hex&&entry.source_instructions===t.entry_source_instructions&&entry.complete_response_extent_known===true,"all original entry response/status/steps/extent");
   const rb=unhex(entry.complete_entry_response_hex);need(eq(identity(rb),entry.complete_entry_response)&&BigInt(rb.length)===BigInt(entry.entry_return),"complete original response bytes");
   allTableCalls.push(...entry.complete_original_table_count_calls);entryAt++;
  }
  need(eq(h.attempts.at(-1).complete_trial_state,h.after)&&h.attempts.at(-1).committed===true&&h.attempts.at(-1).entry_response_hex===h.response_hex,"whole successful commit and returned response");
  if(e.bind_result){const token=BigInt(h.value);need(token>0n&&token>>32n>0n&&(token>>24n&255n)===1n&&!Object.values(tokens).includes(h.value),"distinct complete-generation actual public Tensor");
   tokens[e.bind_result]=h.value;live.add(e.bind_result);baselines[e.bind_result]=capture(raw,h.value);
   if(e.private_binding_owner){gradientBaselines[e.bind_result]=baselines[e.bind_result];const od=capture(raw,tokens[e.private_binding_owner]).complete_descriptor_words,gd=baselines[e.bind_result].complete_descriptor_words;need(od[45]==="1"&&od[48]===baselines[e.bind_result].node&&od[49]===gd[40]&&gd[50]==="1"&&gd[26]==="1","entire existing private gradient binding published");}
  }else {const m=/^\$\{([^}]+)\}$/.exec(e.expected_value);need(h.value===(m?tokens[m[1]]:e.expected_value),"all declared success values");}
  if(e.gradient_binding_after==="absent"){const role=e.label.split(":").at(-1),d=capture(raw,tokens[role]).complete_descriptor_words,g=capture(raw,tokens[e.label.split(":")[1]+"_grad_"+role]).complete_descriptor_words;need(d[45]==="0"&&d[48]==="0"&&d[49]==="0"&&g[26]==="0"&&g[50]==="0","all original92 cleared binding/private fields");}
  if(e.released_role){need(live.has(e.released_role),"exactly one release per live public reference");live.delete(e.released_role);}
  if(e.words[0]==="202"&&["2","3"].includes(e.words[2])){const entry=a.complete_original_entry_attempts[entryAt-1],nodes=["cat","stack"].filter(k=>live.has(k)).map(k=>baselines[k].node),calls=entry.complete_original_table_count_calls;need(calls.length===nodes.length&&calls.every((c,k)=>c.node===nodes[k]&&c.returned==="3"),"exact actual original table node/result population");
   const row={event_index:n,label:e.label,live_original_join_nodes:nodes,complete_actual_table_count_calls:calls,successful_entry_attempt:entryAt-1,complete_Owner_unchanged:eq(h.before,h.after)};need(eq(row,a.complete_per_query_original_table_count_evidence[tableProof.length]),"complete per-query original table count receipt");tableProof.push(row);}
  const boundary=plan.capture_boundaries.find(x=>x.after_event===n);
  if(boundary){const b=observe({raw,boundary,tokens,live_roles:[...live],baselines,table_baselines:tableBaselines,gradient_baselines:gradientBaselines,work_baselines:workBaselines,plan,identity,captureTensor:capture,observeEmptyOwner:empty});need(eq(b,a.complete_boundary_observations[boundaryProof.length]),"whole read-only original boundary reproduced "+boundary.label);
   for(const [k,v]of Object.entries(b.table_records))if(!tableBaselines[k])tableBaselines[k]=v;
   for(const [k,v]of Object.entries(b.complete_original_work_lifecycle))if(!workBaselines[k])workBaselines[k]=v.original_baseline;
   boundaryProof.push({label:b.label,after_event:n,complete_state:b.complete_state,complete_observation:identity(JSON.stringify(b)),whole_original_observer_reproduced:true});
  }
  phases.push({event:n,label:e.label,before:h.before,after:h.after,entries:h.attempts.length});responseProof.push({event:n,request:h.request,response:h.response,value:h.value});
 }
 need(entryAt===100&&eq(allTableCalls,a.complete_table_count_calls)&&allTableCalls.length===36,"all100 entries and36 table calls received exactly");
 need(eq(tokens,a.all_returned_public_handles)&&live.size===0&&eq(a.remaining_public_reference_roles,[]),"all10 actual public references released");
 need(eq(tableBaselines,a.complete_original_table_baselines)&&eq(gradientBaselines,a.complete_original_gradient_publication_baselines)&&eq(workBaselines,a.complete_original_work_baselines),"complete original table/gradient/work baseline receipts reproduced");
 const f32Hex=values=>{const buffer=new ArrayBuffer(values.length*4),v=new DataView(buffer);values.forEach((x,i)=>v.setFloat32(i*4,x,true));return hex(new Uint8Array(buffer));},math={};
 for(const kind of ["cat","stack"]){const s=p.complete_fixture.seeds[kind].values,ga=[s[0]+s[4],s[1]+s[5]],gb=[s[2],s[3]];math[kind]={a:ga,b:gb};for(const role of ["a","b"])need(eq(plan.reference.gradients[kind][role].values,math[kind][role])&&plan.reference.gradients[kind][role].logical_hex===f32Hex(math[kind][role]),"independent repeated-parent exact gradient math "+kind+":"+role);}
 for(const o of a.complete_tensor_observations){const e=plan.events[o.query_event],r=plan.events[o.read_event],h=a.public_source_histories[o.query_event],hr=a.public_source_histories[o.read_event],raw=get(o.state),token=h.value,t=capture(raw,token),qh=unhex(h.response_hex);
  need(o.read_event===o.query_event+1&&e.label===o.query_label&&r.label===o.read_label&&eq(o.state,h.after)&&eq(o.state,hr.after),"complete consecutive query/read state identity");
  need(eq(t,o.tensor)&&eq(o.complete_expected_tensor,e.expected_tensor)&&eq(e.expected_tensor,r.expected_tensor),"all84 descriptor words and complete Tensor/Storage/Version/data capture");
  need(t.dtype===e.expected_tensor.dtype&&eq(t.shape,e.expected_tensor.shape)&&t.requires_grad===String(e.expected_tensor.requires_grad)&&t.logical_hex===e.expected_tensor.logical_hex,"all independently expected shape/dtype/gradient/data values");
  const fields=Array.from({length:(qh.length-64)/8},(_,k)=>String(q(qh,64+8*k)));need(eq(fields,t.complete_expected_public_query)&&eq(fields,o.query_fields),"all query payload words");
  need(o.query_response_hex===h.response_hex&&eq(o.query_response,h.response)&&o.read_response_hex===hr.response_hex&&eq(o.read_response,hr.response)&&o.public_opcode===e.words[0]&&hr.response_hex.slice(128)===t.logical_hex,"all original response identities/logical bytes");
  captureProof.push({query_event:o.query_event,read_event:o.read_event,whole_state:o.state,handle:token,node:t.node,logical_hex:t.logical_hex,storage_offset:t.offset_bytes,complete_tensor_capture_reproduced:true});
 }
 need(captureProof.length===32&&boundaryProof.length===9&&tableProof.length===24,"complete capture/boundary/query populations");
 const final=get(a.final_committed_state),last=get(a.last_entry_trial),finalEmpty=empty(final,[]);need(eq(a.final_committed_state,a.phases.at(-1).after)&&eq(a.final_committed_state,a.last_entry_trial)&&eq(finalEmpty,a.complete_final_empty_Owner)&&q(final,0)===0n&&eq(identity(last),a.last_entry_trial),"whole final unchanged original emptyOwner predicate with permanent page exception");
 return {schema:"heptatorch.normal99.root-complete-actual-data-review.v1",status:"PASS_COMPLETE_ACTUAL_DATA_REVIEW",checks,source:a.source,counts:a.counts,original_failed_v1_prefix_equal:{public_commands:25,original_entries:26,phases:25,initial_Owner:true},whole_state_reconstructions:stateProof,whole_public_phases:phases,whole_request_response_identities:responseProof,whole_tensor_observations:captureProof,whole_boundary_observations:boundaryProof,actual_table_count_evidence:tableProof,independent_math:math,complete_original_final_empty_Owner:finalEmpty,scope:{only_frozen_actual_source_data_read:true,HIA_VM_reexecuted:false,native_executed:false,Torch_executed:false,independent_actual_primitive_values_and_state_integrity:true,original_boundary_reader_reproduced:true,full_PyTorch_qualification:false}};
}