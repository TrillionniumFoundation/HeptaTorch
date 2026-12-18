function readPortablePublic32Evidence(initialDocument,reports,identity,observeOwner,reference) {
 "use strict";
 const need=(x,m)=>{if(!x)throw Error("portable evidence readback: "+m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const fromHex=s=>{need(typeof s==="string"&&/^(?:[0-9a-f]{2})*$/.test(s),"entire canonical hex");return Uint8Array.from(s.match(/../g)||[],x=>parseInt(x,16));};
 const pin=(raw,id)=>{const got=identity(raw);need(got.bytes===id.bytes&&got.sha256===id.sha256,"whole byte identity");return got;};
 function sparse(d){need(d.schema==="heptatorch.complete-zero-run-bytes.v1"&&Number.isSafeInteger(d.complete_length)&&d.complete_length>0&&d.unlisted_bytes_are_exactly_zero===true,"complete sparse bytes schema");const out=new Uint8Array(d.complete_length);let end=-1;for(const r of d.ordered_maximal_nonzero_runs){const bytes=fromHex(r.hex);need(Number.isSafeInteger(r.offset)&&r.offset>end&&bytes.length>0&&r.offset+bytes.length<=out.length&&bytes.every(x=>x!==0),"ordered maximal nonzero runs");out.set(bytes,r.offset);end=r.offset+bytes.length;}pin(out,d.identity);return out;}
 const initial=sparse(initialDocument),q=(raw,at)=>{need(Number.isSafeInteger(at)&&at>=0&&at+8<=raw.length,"full word bounds");let n=0n;for(let i=7;i>=0;i--)n=(n<<8n)|BigInt(raw[at+i]);return n;};
 function delta(d){
  pin(initial,d.base);need(Number.isSafeInteger(d.result_length)&&d.result_length>0&&d.full_bytes_compared===d.result_length,"full delta extent");
  const out=new Uint8Array(d.result_length);out.set(initial.slice(0,out.length));
  need(d.base_normalization==="truncate or extend with zero bytes to result_length before applying every recorded difference","exact base normalization");
  need(same(Array.from(fromHex(d.truncated_base_tail_hex)),Array.from(initial.slice(Math.min(initial.length,d.result_length)))),"complete truncated base tail");
  let end=0;
  for(const r of d.complete_byte_differences){const before=fromHex(r.before_hex),after=fromHex(r.after_hex);need(Number.isSafeInteger(r.offset)&&r.offset>=end&&before.length>0&&before.length===after.length&&r.offset+after.length<=out.length,"ordered full difference ranges");for(let j=0;j<before.length;j++){need(out[r.offset+j]===before[j]&&before[j]!==after[j],"every complete changed byte");out[r.offset+j]=after[j];}end=r.offset+after.length;}
  pin(out,d.result);return out;
 }
 const counts={cases:0,positive:0,refused:0,whole_states:0,source_entry_attempts:0,public32_attempts:0,public_frames:0,Owner_phases:0,numerical_values:0},summaries=[],names=new Set();
 for(const r of reports){
  need(r.schema==="heptatorch.scoped-main3204-typed2877.portable-public32-case.v1"&&r.status==="PASS_COMPLETE_FINITE_SOURCE_MODEL_ONLY","exact source model report");
  need(!names.has(r.case.name),"unique finite case");names.add(r.case.name);
  need(r.qualification.source_model===true&&r.qualification.native===false&&r.qualification.Torch===false&&r.qualification.production==="HOLD","explicit qualification bounds");
  pin(initial,r.initial);need(r.complete_initial_state_reference?.file==="complete-initial-owner.json"&&same(r.complete_initial_state_reference.identity,r.initial),"complete shared initial reference");
  const phases=r.complete_owner_phases.map(p=>{const raw=delta(p.state);need(same(observeOwner(raw,Object.keys(p.owner.seen)),p.owner),"all complete Owner fields independently decoded");counts.whole_states++;counts.Owner_phases++;return{label:p.label,raw,owner:p.owner};});
  need(phases[0].label==="inputs","original input phase");
  const setup=phases[0],handles=r.input_handles;
  const expectedInputs=r.case.same_handle?[r.case.a]:[r.case.a,r.case.b];
  need(handles.length===expectedInputs.length,"exact input handle population");
  for(let i=0;i<handles.length;i++){
   const input=setup.owner.seen[handles[i]],recipe=expectedInputs[i];need(input&&input.dtype===recipe.dtype&&same(input.shape,recipe.shape.map(String))&&same(input.strides,recipe.strides.map(String))&&input.offset_bytes===String(BigInt(recipe.offset)*BigInt(recipe.width))&&input.physical_hex===recipe.physical_hex,"every input shape/stride/offset/physical byte");
   need(input.descriptor[4]===(i===0&&r.case.enable_left_grad?"1":"0"),"exact selected requires flag");
  }
  const call=r.public_call;need(call.entry==="entry"&&call.opcode===32&&call.public_opcode32_dispatched===true&&call.attempts.length>0,"whole original public32 frame");
  need(!r.component_call,"no isolated direct component execution");
  need(!r.coverage.calls.some(x=>x.endsWith(":scoped3204_rankn_forward_v1_run")||x.endsWith(":scoped3204_rankn_forward_v1_run_body")),"public path never calls standalone run or cache wrapper");
  let last=null;
  need(call.status===String(r.case.status??0),"fixed expected source status");
  const setupFrames=(r.case.same_handle?1:2)+(r.case.enable_left_grad?1:0),history=r.complete_public_histories;
  need(history.length>=setupFrames&&same(history[0].before,r.initial)&&same(history[setupFrames-1].after,r.complete_owner_phases[0].state.result),"whole setup trajectory boundaries");
  let attemptIndex=0;
  for(let h=0;h<history.length;h++){
   const row=history[h],request=fromHex(row.request_hex),response=fromHex(row.response_hex);pin(request,row.request);pin(response,row.response);
   need(q(request,0)===3688527548797375560n&&q(request,8)===BigInt(row.request_words.length)&&q(request,16)===BigInt(request.length)&&q(request,24)===0n,"whole request header");
   for(let j=0;j<row.request_words.length;j++){need(row.request_words[j].length===8,"complete original protocol requests");for(let k=0;k<8;k++)need(q(request,32+64*j+8*k)===BigInt(row.request_words[j][k]),"every request word");}
   need(q(response,0)===3688536413609874504n&&q(response,8)===3n&&q(response,24)===BigInt(row.status),"whole public response header");
   if(row.status!=="0")need(response.length===32&&q(response,16)===0n&&same(row.before,row.after),"entire atomic public refusal");
   if(h===setupFrames){need(same(row.request_words,call.request_words)&&same(row.attempts,call.attempts)&&row.request_words.length===1&&row.request_words[0][0]==="32"&&same(row.request_words[0].slice(1,3),[handles[0],handles[1]??handles[0]]),"entire public32 request and attempt binding");need(same(row.before,identity(setup.raw))&&row.status===call.status&&(row.status!=="0"||row.value===call.result),"public32 exact status/handle/whole before state");}else need(row.request_words.every(w=>w[0]!=="32"),"exactly one public32 frame per finite case");
   for(const a of row.attempts){
    const e=r.complete_original_entry_attempts[attemptIndex++];need(e&&e.function==="entry"&&e.request_hex===row.request_hex&&e.response_hex===a.entry_response_hex&&e.returned===a.entry_returned&&same(e.request,row.request),"complete real entry attempt");
    const before=delta(e.cloned_state),after=delta(e.actual_trial_state);pin(before,a.cloned);pin(after,a.complete_trial_state);pin(fromHex(e.response_hex),e.response);
    need(q(fromHex(e.response_hex),24)===BigInt(a.entry_status)&&e.returned===String(fromHex(e.response_hex).length),"actual whole reply extent/status");counts.whole_states+=2;counts.source_entry_attempts++;
    if(h===setupFrames){need(q(before,0)===0n&&q(after,0)===BigInt(a.entry_status)&&q(after,48)===BigInt(a.hint_slots)&&q(after,56)===BigInt(a.hint_pool),"whole public32 state error and every capacity hint");counts.public32_attempts++;if(a!==row.attempts.at(-1))need(a.entry_status==="3"&&a.discarded_trial_retry_from_original_committed===true&&(BigInt(a.hint_slots)>BigInt(a.slots)||BigInt(a.hint_pool)>BigInt(a.pool)),"original complete capacity retry");else last={a,before,after};}
   }
   if(h>0)need(same(row.before,history[h-1].after),"all within-session whole-state joins");
   counts.public_frames++;
  }
  need(attemptIndex===r.complete_original_entry_attempts.length,"no unbound original entry attempts");
  if(call.status==="0"){
   const computed=phases.find(p=>p.label==="computed");need(computed&&same(identity(last.after),identity(computed.raw))&&same(history[setupFrames].after,identity(computed.raw))&&same(history[setupFrames+1].before,identity(computed.raw))&&last.a.committed===true,"whole successful original public32 commit");
   const actual=computed.owner.seen[call.result],expected=reference(r.case.a,r.case.same_handle?r.case.a:r.case.b);
   need(expected.status===0&&same(expected,r.independent_JS_reference)&&actual.logical_hex===expected.logical_hex&&actual.physical_hex===expected.logical_hex&&same(actual.shape,expected.shape)&&same(actual.strides,expected.strides),"all independent value and layout fields");
   for(const h of handles)need(same(setup.owner.seen[h],computed.owner.seen[h]),"all input Owner and physical fields preserved");
   need(q(last.after,80)===0n,"whole original ua2019_entry cache80 clear");
   need(phases.at(-1).label==="all-reclaimed"&&phases.at(-1).owner.live_nodes.length===0&&same(identity(phases.at(-1).raw),r.final)&&same(history.at(-1).after,r.final),"complete original release and reverse ownership");
   counts.positive++;counts.numerical_values+=expected.values.length;
  }else{
   need(call.result==="0"&&last.a.discarded_trial===true&&same(identity(phases.at(-1).raw),identity(setup.raw))&&same(r.final,identity(setup.raw)),"complete uncommitted refusal");
   counts.refused++;
  }
  counts.cases++;summaries.push({name:r.case.name,status:call.status,public32_attempts:call.attempts.length,public_frames:history.length,source_entry_attempts:r.complete_original_entry_attempts.length,Owner_phases:phases.length,whole_byte_identities_verified:true});
 }
 return{schema:"heptatorch.scoped-main3204-typed2877.portable-public32-readback.v1",status:"PASS_COMPLETE_FINITE_SOURCE_EVIDENCE_READBACK_ONLY",counts,cases:summaries,native:false,Torch:false,public_opcode32_integrated_in_fixed2877_source:true,current3204_integrated:false,qualification:"HOLD"};
}