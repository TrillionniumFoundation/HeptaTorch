function reviewComplete3434Active122StatesV2(input,identity){
"use strict";
let checks=0;const need=(v,m)=>{checks++;if(!v)throw Error("active122 whole states: "+m);},same=(a,b,m)=>need(JSON.stringify(a)===JSON.stringify(b),m),ev=s=>new Function("return ("+s+"\n);")();
same(identity(input.baseRaw),{bytes:4952203,sha256:"9260a0fab04145f20336fb63ef3242a97223459f3f2ddb0f37cd3cbade504620"},"complete original110 actual report");
same(identity(input.baseRootRaw),{bytes:782131,sha256:"7bb6cd49e36ba0b4ef7f29f7611a6326b94167fabdd265036dd6e354ff0fbb09"},"complete original110 root semantic result");
same(identity(input.inputRaw),{bytes:253715,sha256:"40f32aab32cc91dddc3a0a706f9fc1e3b1b8ef58f10ecd9477cfa8318659b3c9"},"complete frozen actual122 input");
same(identity(input.decoderCode),{bytes:17830,sha256:"b6bd7244ef593a485ad88b9d956fbeba9dacff07193eef994f75d41a6f096626"},"unchanged complete Owner byte decoder");
same(identity(input.differentialReader),{bytes:11448,sha256:"43a08335c3410045f77fe9ea4d63ce8090d54a337c6c5e290ddd1ad85b29fb3e"},"complete frozen differential reader");
const packet=JSON.parse(input.inputRaw),base=JSON.parse(input.baseRaw),root=JSON.parse(input.baseRootRaw),r=JSON.parse(input.actualRaw),idx=JSON.parse(input.actualIndexRaw);
need(root.status==="PASS_COMPLETE_ORDINARY110_SOURCE_TRAJECTORY_STATE_AND_VALUE_REVIEW"&&root.whole_states_reconstructed===58&&root.public_commands===110&&root.source_entry_attempts===111,"previous complete58-state semantic result");
same(identity(packet.complete_tensor_capture),{bytes:4649,sha256:"5f2eb4198fa376f3cf531ea508f76b9b0363cb72d984a6b4cbeb4f139108fa96"},"unchanged original whole tensor observer");
same(identity(input.actualIndexRaw),{bytes:input.actualIndexLocator.bytes,sha256:input.actualIndexLocator.sha256},"whole frozen actual index");same(identity(input.actualRaw),idx.whole,"whole actual122 report");
need(idx.schema==="heptatorch.legacy2023434.active122-actual-report-index.v1"&&idx.join==="part ordinal order without separator"&&idx.failed_stage===null&&idx.error===null,"complete successful original report transport");
let end=0;for(const[ordinal,p]of idx.parts.entries()){
 need(p.part===ordinal&&p.start===end&&p.end===end+p.bytes&&p.complete_readback===true&&/^[0-9a-f]{40}$/.test(p.blob),"original part coordinates "+ordinal);
 same(identity(input.actualRaw.slice(p.start,p.end)),{bytes:p.bytes,sha256:p.sha256},"every complete original report part "+ordinal);end=p.end;
}need(end===input.actualRaw.length,"complete actual report EOF");
same(idx.counts,{public_commands:122,entry_trials:123,complete_states:58,tensor_observations:29},"whole actual population");
const differential=ev(input.differentialReader)({baseRaw:input.baseRaw,actualRaw:input.actualRaw,actualIndexRaw:input.actualIndexRaw,completeTensorCaptureCode:packet.complete_tensor_capture,completeOriginalByteDeltaCode:packet.complete_original_byte_delta},identity);
const event=/^(first|second)-active-binding:[abc]:(query|read)$/,role=/^(first|second)-active-binding:[abc](?::|$)/;
same(r.public_source_histories.filter(x=>!event.test(x.label)),base.public_source_histories,"all110 whole original history objects including every attempted entry");
same(r.complete_original_entry_attempts.filter(x=>!event.test(x.stage)),base.complete_original_entry_attempts,"all111 whole original entry records");
same(Object.keys(r.complete_states).sort(),Object.keys(base.complete_states).sort(),"all58 original state keys");
const stateBindings=[];
for(const[key,row]of Object.entries(r.complete_states)){
 const old=base.complete_states[key];same(row.identity,old.identity,"original state identity "+key);
 same(row.complete_delta_from_initial,old.complete_delta_from_initial,"whole original byte delta "+key);
 same(row.roles.filter(x=>!role.test(x)),old.roles,"all original ordered state roles "+key);
 need(new Set(row.roles).size===row.roles.length,"unique state roles "+key);
 stateBindings.push({identity:row.identity,whole_delta_equal_to_independently_decoded_original:true,new_roles:row.roles.filter(x=>role.test(x))});
}
const dec=ev(input.decoderCode)(identity,b=>identity(b).sha256),capture=ev(packet.complete_tensor_capture),initial=dec.hex(r.complete_original_initial_state_hex,"complete original initial"),cache=new Map(),decoded=[];
same(identity(initial),r.original_initial,"whole original initial bytes");
function state(pin){if(!cache.has(pin.sha256)){const out=dec.decodeRow(initial,r.original_initial,pin.sha256,r.complete_states[pin.sha256]);same(identity(out.bytes),pin,"whole active Owner");cache.set(pin.sha256,out.bytes);decoded.push(out.audit);}return cache.get(pin.sha256);}
const fresh=r.complete_tensor_observations.filter(x=>/^(first|second)-active-binding:[abc]$/.test(x.label)),observed=[],entryAudit=[];
need(fresh.length===6,"six added captures");
for(const c of fresh){
 const raw=state(c.state),t=capture(raw,c.tensor.handle);same(t,c.tensor,"entire84-word descriptor, Tensor, Storage, Version, geometry and data "+c.label);
 const d=t.complete_descriptor_words,node=BigInt(d[48]),B=139264,TAG=1n<<63n;
 need(t.dtype===0&&t.requires_grad==="1"&&d[5]==="0"&&d[45]==="1"&&node>0n&&BigInt(d[49])>0n,"actual owning leaf and nonempty binding");
 const slots=Number(dec.get(raw,B+16,"actual slot capacity")),pool=Number(dec.get(raw,B+24,"actual pool capacity")),dataBase=B+144+552*slots;
 need(dataBase+pool===raw.length&&node<dec.get(raw,8,"live node bound")&&node!==BigInt(t.node),"complete Owner layout and bound gradient node");
 const page=dec.get(raw,4096+8*Number(node>>8n),"gradient descriptor page");need((page&TAG)!==0n,"original logical tagged descriptor page");
 const address=dataBase+Number(page&(TAG-1n))+672*Number(node&255n);need(Number.isSafeInteger(address)&&address>=dataBase&&address+672<=raw.length,"whole gradient descriptor extent");
 const gradient=Array.from({length:84},(_,i)=>dec.get(raw,address+8*i,"complete gradient descriptor").toString());
 need(gradient[40]===d[49]&&gradient[50]==="1"&&gradient[26]==="1"&&gradient[4]==="0","entire actual internally owned gradient binding");
 for(const action of ["query","read"]){
  const label=c.label+":"+action,h=r.public_source_histories.find(x=>x.label===label),es=r.complete_original_entry_attempts.filter(x=>x.stage===label);
  need(es.length===1&&h.attempts.length===1,"one complete original entry "+label);
  const e=es[0],a=h.attempts[0],request=dec.hex(h.request_hex,"whole request"),response=dec.hex(h.response_hex,"whole response");
  same(identity(request),h.request,"request hash");same(identity(response),h.response,"response hash");
  same(e.source,r.source,"exact HIA source");need(e.entry==="entry"&&e.entry_return===String(response.length),"original entry and complete response extent");
  same(e.request,h.request,"entry request identity");same(e.request_hex,h.request_hex,"whole entry request");
  same(e.complete_cloned_state,c.state,"entire cloned Owner");same(e.complete_trial_state,c.state,"entire completed Owner");
  same(e.complete_entry_response,h.response,"entry response identity");same(e.complete_entry_response_hex,h.response_hex,"whole entry response");
  same(a.cloned,c.state,"history clone");same(a.complete_trial_state,c.state,"history complete trial");same(a.entry_response,h.response,"history response");same(a.entry_response_hex,h.response_hex,"history whole response");
  need(a.ordinal===0&&a.entry_status==="0"&&a.entry_returned===String(response.length)&&a.committed===true&&a.hint_slots==="0"&&a.hint_pool==="0"&&a.semantic_error_commit==="0","whole successful attempt outcome");
  need(a.slots===String(slots)&&a.pool===String(pool),"actual attempt Owner capacities");
  need(Number.isSafeInteger(e.source_instructions)&&e.source_instructions>0&&a.entry_source_instructions===e.source_instructions,"actual source instruction receipt");
  need(request.length===96&&dec.get(request,8,"request count")===1n&&dec.get(request,16,"request extent")===96n&&dec.get(request,24,"request payload")===0n,"complete one-command request");
  need(dec.get(response,16,"response count")===1n&&dec.get(response,24,"response status")===0n&&dec.get(response,32,"response opcode")===202n&&dec.get(response,40,"response error")===0n&&dec.get(response,48,"response handle")===BigInt(t.handle)&&dec.get(response,56,"response payload")===BigInt(response.length-64),"every full response header field");
  entryAudit.push({label,request:h.request,response:h.response,Owner:c.state,source_instructions:e.source_instructions,complete_attempt_and_entry_bound:true});
 }
 observed.push({label:c.label,state:c.state,complete_recomputed_tensor:t,gradient_descriptor_address:address,complete_bound_gradient_descriptor:gradient,whole_Owner_observer_reexecuted:true});
}
need(decoded.length===2&&entryAudit.length===12,"both post-backward Owners and all12 entry crosslinks");
return{schema:"heptatorch3434.active122.complete-root-state-review.v2",status:"PASS_COMPLETE_ACTIVE122_STATE_CAPTURE_AND_ENTRY_REVIEW",checks,source:r.source,actual_report:idx.whole,actual_index:input.actualIndexLocator,base_report:identity(input.baseRaw),base_root_review:identity(input.baseRootRaw),complete_differential_review:differential,complete_state_bindings:stateBindings,complete_newly_decoded_active_states:decoded,complete_recomputed_active_captures:observed,complete_added_entry_audit:entryAudit,counts:{preserved_states:58,preserved_commands:110,preserved_entries:111,commands:122,entries:123,captures:29,new_captures:6,new_queries:6,new_reads:6},scope:{all58_complete_state_deltas_equal_previous_independently_decoded_report:true,two_post_backward_Owners_redecoded:true,six_whole_captures_recomputed_from_Owner_bytes:true,all_original_history_and_entry_objects_equal:true,no_new_HIA_execution_by_reader:true,actual_native:false,actual_Torch:false,full_PyTorch_rewrite_complete:false,qualification:"HOLD"}};
}