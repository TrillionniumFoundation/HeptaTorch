function review3434Active122ActualV2SameStageOwner(input,identity){
let checks=0;const need=(x,m)=>{checks++;if(!x)throw Error("3434 active122 actual review: "+m);},same=(a,b,m)=>need(JSON.stringify(a)===JSON.stringify(b),m);
same(identity(input.baseRaw),{bytes:4952203,sha256:"9260a0fab04145f20336fb63ef3242a97223459f3f2ddb0f37cd3cbade504620"},"complete fixed original110 actual report");
const idx=JSON.parse(input.actualIndexRaw),base=JSON.parse(input.baseRaw),r=JSON.parse(input.actualRaw);
same(identity(input.actualRaw),idx.whole,"complete actual122 report hash");
same(idx.input,{blob:"a74b32c814a04aee140659d18134e0c713f8aa07",bytes:253715,sha256:"40f32aab32cc91dddc3a0a706f9fc1e3b1b8ef58f10ecd9477cfa8318659b3c9"},"exact new frozen input");
same(r.source,base.source,"same exact3434 source");same(idx.source,r.source,"index source");
need(idx.status===r.status&&r.status==="PASS_COMPLETE_FINITE_CURRENT3434_ACTIVE_BINDING_PUBLIC_SOURCE_MODEL","actual122 completed PASS");
same(r.case,base.case,"original whole case unchanged");same(r.expected_finite_reference,base.expected_finite_reference,"original whole reference unchanged");
same(r.original_initial,base.original_initial,"original initial identity");same(r.complete_original_initial_state_hex,base.complete_original_initial_state_hex,"complete original initial bytes");
const re=/^(first|second)-active-binding:([abc]):(query|read)$/,extra=r.public_source_histories.filter(h=>re.test(h.label)),old=r.public_source_histories.filter(h=>!re.test(h.label));
need(r.public_source_histories.length===122&&r.complete_original_entry_attempts.length===123&&r.complete_tensor_observations.length===29&&extra.length===12&&old.length===110,"actual122/123/29 and original110");
const fields=["label","request_words","request","request_hex","before","after","status","response","response_hex","value","error","family"];
for(let i=0;i<110;i++)for(const f of fields)same(old[i][f],base.public_source_histories[i][f],"unchanged original event "+(i+1)+" "+f);
same(r.complete_tensor_observations.filter(t=>!/^(first|second)-active-binding:[abc]$/.test(t.label)),base.complete_tensor_observations,"all original23 complete capture objects unchanged");
same(r.cycles,base.cycles,"all original backward/gradient/held/refusal result objects unchanged");
same(r.final,base.final,"entire original final Owner identity unchanged");same(r.complete_final_empty_Owner,base.complete_final_empty_Owner,"entire original final empty reader result unchanged");
const byLabel=Object.fromEntries(r.public_source_histories.map(h=>[h.label,h])),caps=Object.fromEntries(r.complete_tensor_observations.map(t=>[t.label,t]));
need(Object.keys(byLabel).length===122&&Object.keys(caps).length===29,"all event and capture labels unique");
function unhex(s){need(typeof s==="string"&&/^(?:[0-9a-f]{2})*$/.test(s),"whole response hex");return Uint8Array.from(s.match(/../g)||[],x=>parseInt(x,16));}
function get(b,p){need(p>=0&&p+8<=b.length,"response u64 bounds");let v=0n;for(let i=7;i>=0;i--)v=v*256n+BigInt(b[p+i]);return v.toString();}
same(identity(input.completeTensorCaptureCode),{bytes:4649,sha256:"5f2eb4198fa376f3cf531ea508f76b9b0363cb72d984a6b4cbeb4f139108fa96"},"complete immutable original capture program");
same(identity(input.completeOriginalByteDeltaCode),{bytes:1295,sha256:"bfcbbb37b9cfddea87b9f79a1fc0bfe8985f1f57e3c0fba878ac16182a7e2bb6"},"complete immutable original byte-delta program");
const capture=new Function("return ("+input.completeTensorCaptureCode+");")(),originalDelta=new Function("return ("+input.completeOriginalByteDeltaCode+");")();
const baseInitial=unhex(base.complete_original_initial_state_hex),baseStates=new Map(),sameStageCaptures=[];
same(identity(baseInitial),base.original_initial,"full original initial state decoded");
const toHex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
function originalPostBackwardState(id){
 if(baseStates.has(id.sha256))return baseStates.get(id.sha256);
 const record=base.complete_states[id.sha256];need(!!record,"complete original post-backward state exists");same(record.identity,id,"original post-backward identity");
 const d=record.complete_delta_from_initial;same(d.base,base.original_initial,"original complete delta base");same(d.result,id,"original complete delta result");
 need(Number.isSafeInteger(d.result_length)&&d.result_length>=0&&d.result_length===id.bytes&&d.full_bytes_compared===id.bytes,"complete delta extent");
 need(d.base_normalization==="truncate or extend with zero bytes to result_length before applying every recorded difference","original exact normalization rule");
 const bytes=new Uint8Array(d.result_length);bytes.set(baseInitial.subarray(0,Math.min(baseInitial.length,bytes.length)));
 same(d.truncated_base_tail_hex,bytes.length<baseInitial.length?toHex(baseInitial.slice(bytes.length)):"","complete truncated base tail");
 let end=0;
 for(const row of d.complete_byte_differences){
  const prior=unhex(row.before_hex),after=unhex(row.after_hex);
  need(Number.isSafeInteger(row.offset)&&row.offset>=end&&prior.length>0&&prior.length===after.length&&row.offset+after.length<=bytes.length,"complete ordered nonoverlapping delta interval");
  same(toHex(bytes.subarray(row.offset,row.offset+prior.length)),row.before_hex,"every original before byte");
  bytes.set(after,row.offset);end=row.offset+after.length;
 }
 same(identity(bytes),id,"whole original post-backward bytes rehashed");
 same(originalDelta(baseInitial,bytes,identity),d,"original complete delta producer re-encodes every byte exactly");
 baseStates.set(id.sha256,bytes);return bytes;
}
const observations=[];
for(const [round,backwardLabel,nextLabel,cycle]of [["first","backward-first-retained","first-get-gradient:a",0],["second","backward-second-freeing","second-get-gradient:a",1]]){
 const at=r.public_source_histories.findIndex(h=>h.label===backwardLabel),after=r.public_source_histories[at].after;
 need(r.public_source_histories[at].status==="0","original successful57 before "+round);
 const expectedLabels=[];for(const name of ["a","b","c"])for(const action of ["query","read"])expectedLabels.push(round+"-active-binding:"+name+":"+action);
 same(r.public_source_histories.slice(at+1,at+7).map(h=>h.label),expectedLabels,"exact six inserted commands "+round);
 need(r.public_source_histories[at+7].label===nextLabel,"resume original sequence "+round);
 for(const name of ["a","b","c"]){
  const label=round+"-active-binding:"+name,c=caps[label],t=c.tensor,first=caps["input:"+name].tensor,grad=r.cycles[cycle].leaf_gradients[name];
  need(c.public_protocol_opcode===202&&c.legacy_inline_work===null,"original202 owning leaf family");
  same(c.state,after,"observation at unchanged active state "+label);
  need(t.dtype===0&&t.requires_grad==="1"&&t.complete_descriptor_words[5]==="0","original owning F32 leaf "+label);
  const d=t.complete_descriptor_words;need(d[45]==="1"&&BigInt(d[48])>0n&&BigInt(d[49])>0n,"actual nonempty own-gradient "+label);
  same(d[48],grad.node,"actual bound gradient node "+label);same(d[49],grad.complete_descriptor_words[40],"actual bound gradient UID "+label);
  for(const f of ["handle","dtype","rank","shape","strides","offset_bytes","physical_hex","logical_hex","complete_tensor_row"])same(t[f],first[f],"original leaf unchanged "+label+" "+f);
  const expectedCapture=capture(originalPostBackwardState(after),t.handle);
  same(t.complete_storage_row,expectedCapture.complete_storage_row,"complete Storage row equals original110 same post-backward state "+label);
  same(t.complete_Version_row,expectedCapture.complete_Version_row,"complete Version row equals original110 same post-backward state "+label);
  same(t,expectedCapture,"all84 descriptor words/all rows/full physical logical bytes equal original110 same-stage capture "+label);
  sameStageCaptures.push({round,name,source_state:after,complete_original110_capture:expectedCapture});
  for(const [action,method]of [["query","2"],["read","3"]]){
   const h=byLabel[label+":"+action];same(h.request_words[0],["202","1",method,t.handle,"0","0","0","0"],"original202 wire "+label+" "+action);
   need(h.status==="0"&&h.attempts.length===1,"one successful actual entry "+label+" "+action);
   same(h.before,after,"same active whole Owner before "+label+" "+action);same(h.after,after,"same active whole Owner after "+label+" "+action);
   same(identity(unhex(h.request_hex)),h.request,"whole request hash");const b=unhex(h.response_hex);same(identity(b),h.response,"whole response hash");
   need(h.response_hex.startsWith("48544f5253503033")&&get(b,8)==="3"&&get(b,24)==="0","complete successful response header");
   if(action==="query"){need(b.length===64+8*t.complete_expected_public_query.length,"whole query payload extent");same(t.complete_expected_public_query.map((_,i)=>get(b,64+8*i)),t.complete_expected_public_query,"every raw query field");}
   else{need(b.length===64+t.logical_hex.length/2,"whole read payload extent");same(h.response_hex.slice(128),t.logical_hex,"whole public read bytes");}
  }
  observations.push({round,name,handle:t.handle,Owner:after,active:d[45],gradient_node:d[48],gradient_uid:d[49],original_input_storage:t.complete_descriptor_words[27],original_input_Version:t.complete_descriptor_words[28],complete_public_query_fields:t.complete_expected_public_query,logical_hex:t.logical_hex,each_query_and_read_whole_Owner_unchanged:true});
 }
}
for(const block of ["ranknlegacy202_leaf_lifecycle.nonempty","ranknlegacy202_leaf_lifecycle.bound","ranknlegacy202_query_lookup.legacy_audit","ranknlegacy202_query_lookup.legacy_restored"])need(r.coverage.blocks.includes(block),"actual source coverage "+block);
for(const k of ["actual_python","actual_native","actual_Torch"])need(r.scope[k]===false,"source-only execution boundary "+k);
return {schema:"heptatorch.legacy2023434.active122.actual-same-stage-review.v2",status:"PASS_COMPLETE_ORIGINAL110_PLUS12_LEGAL_ACTIVE_BINDING_OBSERVATIONS",checks,actual_report:identity(input.actualRaw),actual_index:identity(input.actualIndexRaw),source:r.source,counts:{public_commands:122,entry_trials:123,tensor_observations:29,additional_query_commands:6,additional_read_commands:6,original_events_preserved:110,original_captures_preserved:23},complete_active_binding_observations:observations,complete_original110_post_backward_captures:sameStageCaptures,complete_post_backward_Owner_identities:[...baseStates.keys()],final:r.final,complete_new_blocks:r.coverage.blocks.filter(x=>x.startsWith("ranknlegacy202_")),complete_new_edges:r.coverage.edges.filter(x=>x.startsWith("ranknlegacy202_")),scope:{complete_actual_report_hashed:true,all_original110_wire_response_and_committed_state_identities_equal:true,all_original23_complete_capture_objects_equal:true,all_original_cycles_and_final_empty_Owner_equal:true,new6_complete_bindings_crosslinked_to_actual_gradient_nodes_and_UIDs:true,no_new_HIA_execution_in_this_reader:true,full_state_delta_redecode_in_this_reader:false,original_post_backward_states_redecoded:baseStates.size,all6_same_stage_original_full_captures_equal:true,original_initial_value_geometry_identity_checks_retained:true,actual_native:false,actual_Torch:false,qualification:"Source model actual only; full state decoder and native qualification remain separate",unexecuted_or_not_claimed:["op37/op38 variable-parent table","multi-page disjoint comparisons","new damaged-state/rejection experiments","other rank families","native execution"]}};
}