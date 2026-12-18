function readPortablePublic32FallbackEvidence(reports,identity,reference){
const need=(x,m)=>{if(!x)throw Error("fallback readback: "+m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),equalBytes=(a,b)=>a.length===b.length&&a.every((v,i)=>v===b[i]);
const counts={cases:0,positive:0,refused:0,whole_states:0,public_frames:0,source_entry_attempts:0,selector_rejections:0,historical_setup_frames:0,numerical_values:0},cases=[];
for(const r of reports){
need(r.schema==="heptatorch.scoped-main3204-typed2877.public32-fallback-case.v1"&&r.status==="PASS_WHOLE_ORIGINAL_AND_CURRENT_FINITE_SOURCE_EQUIVALENCE_ONLY"&&r.expected_status_matches===true,"exact successful report");
need(r.qualification.source_model===true&&r.qualification.native===false&&r.qualification.current3204===false&&r.qualification.Torch===false&&r.qualification.production==="HOLD","qualification");
 const fromHex=s=>{need(typeof s==="string"&&/^(?:[0-9a-f]{2})*$/.test(s),"entire canonical hex");return Uint8Array.from(s.match(/../g)||[],x=>parseInt(x,16));};
 const pin=(raw,id)=>{const got=identity(raw);need(got.bytes===id.bytes&&got.sha256===id.sha256,"whole byte identity");return got;};
 function sparse(d){need(d.schema==="heptatorch.complete-zero-run-bytes.v1"&&Number.isSafeInteger(d.complete_length)&&d.complete_length>0&&d.unlisted_bytes_are_exactly_zero===true,"complete sparse bytes schema");const out=new Uint8Array(d.complete_length);let end=-1;for(const r of d.ordered_maximal_nonzero_runs){const bytes=fromHex(r.hex);need(Number.isSafeInteger(r.offset)&&r.offset>end&&bytes.length>0&&r.offset+bytes.length<=out.length&&bytes.every(x=>x!==0),"ordered maximal nonzero runs");out.set(bytes,r.offset);end=r.offset+bytes.length;}pin(out,d.identity);return out;}
 const initial=sparse(r.complete_initial),q=(raw,at)=>{need(Number.isSafeInteger(at)&&at>=0&&at+8<=raw.length,"full word bounds");let n=0n;for(let i=7;i>=0;i--)n=(n<<8n)|BigInt(raw[at+i]);return n;};
 function delta(d){
  pin(initial,d.base);need(Number.isSafeInteger(d.result_length)&&d.result_length>0&&d.full_bytes_compared===d.result_length,"full delta extent");
  const out=new Uint8Array(d.result_length);out.set(initial.slice(0,out.length));
  need(d.base_normalization==="truncate or extend with zero bytes to result_length before applying every recorded difference","exact base normalization");
  need(same(Array.from(fromHex(d.truncated_base_tail_hex)),Array.from(initial.slice(Math.min(initial.length,d.result_length)))),"complete truncated base tail");
  let end=0;
  for(const r of d.complete_byte_differences){const before=fromHex(r.before_hex),after=fromHex(r.after_hex);need(Number.isSafeInteger(r.offset)&&r.offset>=end&&before.length>0&&before.length===after.length&&r.offset+after.length<=out.length,"ordered full difference ranges");for(let j=0;j<before.length;j++){need(out[r.offset+j]===before[j]&&before[j]!==after[j],"every complete changed byte");out[r.offset+j]=after[j];}end=r.offset+after.length;}
  pin(out,d.result);return out;
 }

const setup=delta(r.setup_state),computed=delta(r.computed_state),trial=delta(r.computed_trial),final=delta(r.complete_final_state);counts.whole_states+=4;
need(r.selector.returned==="0"&&r.selector.function==="scoped3204_rankn_public_v1_pair_handles"&&same(r.selector.arguments,r.handles)&&same(r.selector.before,identity(setup))&&same(r.selector.after,identity(setup))&&r.selector.every_state_byte_unchanged===true,"entire rejected selector state");counts.selector_rejections++;
const decoded={},actions={},actionIndices={};
for(const label of ["original","current"]){
 const history=r.complete_public_histories[label],attempts=r.complete_actual_entry_attempts[label],states=[];let index=0,action=-1;
 need(history.length>0&&same(history[0].before,identity(initial)),"complete initialization");
 for(let h=0;h<history.length;h++){
  const row=history[h],request=fromHex(row.request_hex),response=fromHex(row.response_hex);pin(request,row.request);pin(response,row.response);
  need(q(request,0)===3688527548797375560n&&q(request,8)===BigInt(row.request_words.length)&&q(request,16)===BigInt(request.length)&&q(request,24)===0n,"entire request header");
  for(let j=0;j<row.request_words.length;j++){need(row.request_words[j].length===8,"eight request words");for(let k=0;k<8;k++)need(q(request,32+64*j+8*k)===BigInt(row.request_words[j][k]),"every request word");}
  need(q(response,0)===3688536413609874504n&&q(response,8)===3n&&q(response,24)===BigInt(row.status),"whole reply header");
  if(row.status!=="0")need(response.length===32&&q(response,16)===0n&&same(row.before,row.after),"whole atomic refusal");
  if(h>0)need(same(history[h-1].after,row.before),"all committed joins");
  const isAction=row.request_words.some(w=>w[0]==="32");
  if(isAction){need(action<0&&row.request_words.length===1&&same(row.request_words[0].slice(1,3),r.handles),"one exact public32");action=h;need(same(row.before,identity(setup))&&same(row.after,identity(computed)),"whole action boundaries");}
  for(const a of row.attempts){
   const e=attempts[index++];need(e&&e.function==="entry"&&e.request_hex===row.request_hex&&same(e.request,row.request)&&e.response_hex===a.entry_response_hex&&e.returned===a.entry_returned,"entire actual entry binding");
   const before=delta(e.cloned_state),after=delta(e.actual_trial_state),reply=fromHex(e.response_hex);pin(before,a.cloned);pin(after,a.complete_trial_state);pin(reply,e.response);
   need(e.returned===String(reply.length)&&q(reply,24)===BigInt(a.entry_status),"whole actual extent/status");states.push({before,after,request_hex:e.request_hex,response_hex:e.response_hex});counts.whole_states+=2;counts.source_entry_attempts++;
   if(isAction&&a===row.attempts.at(-1)){need(equalBytes(after,trial)&&q(after,80)===0n,"whole action trial/cache80");if(row.status==="0")need(a.committed===true&&equalBytes(after,computed),"whole success commit");else need(a.discarded_trial===true&&equalBytes(computed,setup),"whole trial discard");}
  }
  counts.public_frames++;
 }
 need(index===attempts.length&&action>=0&&same(history.at(-1).after,identity(final)),"complete trajectory endpoints");
 decoded[label]=states;actions[label]=history[action];actionIndices[label]=action;
 if(r.historical_input){need(action===6&&r.historical_input.all_six_original_setup_frames_actually_replayed_in_both_definitions===true&&same(history[5].after,r.historical_input.complete_committed_state)&&same(r.historical_input.initial,identity(initial)),"all six fixed historical setup frames");counts.historical_setup_frames+=6;}
}

need(decoded.original.length===decoded.current.length&&actionIndices.original===actionIndices.current,"same trajectory population");
for(let i=0;i<decoded.original.length;i++){const a=decoded.original[i],b=decoded.current[i];need(equalBytes(a.before,b.before)&&equalBytes(a.after,b.after)&&a.request_hex===b.request_hex&&a.response_hex===b.response_hex,"every old/new clone, trial, request and response byte");}
need(same(actions.original,r.original_public32)&&same(actions.current,r.current_public32)&&actions.original.status===actions.current.status&&actions.original.value===actions.current.value&&actions.original.response_hex===actions.current.response_hex,"bound old/new action");
need(same(r.original_final,identity(final))&&same(r.current_final,identity(final))&&r.whole_committed_trial_response_bytes_equal===true,"whole final bytes");
const status=actions.current.status;need(status===String(r.case.expected_status),"fixed fallback status");
if(status==="0"){const expected=reference(r.case.a,r.case.same_handle?r.case.a:r.case.b);need(expected.status===0&&same(expected,r.independent_JS_reference),"independent exact old result");for(const label of ["original","current"]){const read=r.complete_public_histories[label].at(-1);need(read.request_words[0][0]==="147"&&read.request_words[0][2]==="3"&&read.response_hex.slice(128)===expected.logical_hex,"whole public read result");}counts.positive++;counts.numerical_values+=expected.values.length;}else counts.refused++;
counts.cases++;cases.push({name:r.case.name,status,selector_returned:"0",original_frames:r.complete_public_histories.original.length,current_frames:r.complete_public_histories.current.length,whole_old_new_trajectory_bytes_equal:true});
}
return{schema:"heptatorch.public32-fallback-readback.v1",status:"PASS_COMPLETE_FINITE_OLD_NEW_SOURCE_BYTES_ONLY",counts,cases,native:false,current3204:false,Torch:false,production:"HOLD"};
}