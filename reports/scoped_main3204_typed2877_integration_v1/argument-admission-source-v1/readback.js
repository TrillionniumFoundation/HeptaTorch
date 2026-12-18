function readArgumentSourceModels(reports, controls, identity) {
 "use strict";
 const need=(ok,why)=>{if(!ok)throw Error("argument finite readback: "+why);};
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const bytes=text=>{need(typeof text==="string"&&text.length%2===0&&/^[0-9a-f]*$/.test(text),"complete canonical hex");return Uint8Array.from(text.match(/../g)||[],x=>parseInt(x,16));};
 const same=(raw,fact)=>{const got=identity(raw);need(got.bytes===fact.bytes&&got.sha256===fact.sha256,"whole byte identity");return got;};
 const u64=(raw,at)=>{need(Number.isSafeInteger(at)&&at>=0&&at+8<=raw.length,"full u64 extent");let value=0n;for(let i=7;i>=0;i--)value=(value<<8n)|BigInt(raw[at+i]);return value;};
 const ascii=(raw,start,count)=>String.fromCharCode(...raw.slice(start,start+count));
 const counts={reports:0,complete_committed_bytes:0,argument_probes:0,new_admissions:0,whole_equal_old_current:0,full_request_frames:0,full_attempt_response_frames:0,full_public_response_frames:0,malformed_controls:0};
 function delta(base, d) {
  same(base,d.base);need(d.full_bytes_compared===base.length,"entire compared state");
  const output=Uint8Array.from(base);let end=0;
  for(const r of d.complete_byte_differences){
   const before=bytes(r.before_hex),after=bytes(r.after_hex);
   need(Number.isSafeInteger(r.offset)&&r.offset>=end&&before.length>0&&before.length===after.length&&r.offset+before.length<=base.length,"ordered full same-extent differences");
   for(let j=0;j<before.length;j++){need(base[r.offset+j]===before[j]&&before[j]!==after[j],"every actual differing before byte");output[r.offset+j]=after[j];}
   end=r.offset+before.length;
  }
  same(output,d.result);return output;
 }
 function wire(rawHex, fact, response=false) {
  const raw=bytes(rawHex);same(raw,fact);need(raw.length>=32,"whole wire header");
  need(ascii(raw,0,8)===(response?"HTORSP03":"HTORCH03"),"complete wire magic");
  if(!response){need(u64(raw,16)===BigInt(raw.length)&&u64(raw,24)===0n,"whole request length/flags");need(32n+64n*u64(raw,8)<=BigInt(raw.length),"complete request records");}
  return raw;
 }
 const fixtures=[
  [0,5,false,null],[4,5,true,null],[0,64,true,null],[4,64,false,null],
  [0,4,false,null],[4,4,false,null],[5,5,true,"triangle"],[6,64,true,"gradient"]
 ];
 need(reports.length===fixtures.length,"eight complete fixed source models");
 const summaries=[],coverage={blocks:new Set(),edges:new Set(),calls:new Set()};
 let malformedBase=null;
 for(let index=0;index<reports.length;index++){
  const r=reports[index],[dtype,rank,grad,derived]=fixtures[index];
  need(r.schema==="heptatorch.scoped-main3204-typed2877.argument-source-model.v1"&&r.status==="SOURCE_MODEL_OBSERVED","original model schema/status");
  need(r.recipe.dtype===dtype&&r.recipe.shape.length===rank&&r.requires_grad===grad&&(r.derived??null)===derived,"whole original fixed model selection");
  need(r.native_executed===false&&r.actual_Torch_executed===false,"source only");
  const state=bytes(r.complete_committed_state_hex);same(state,r.complete_committed_state);
  need(state.length===699024&&u64(state,0)===0n&&u64(state,4088)===0n,"whole expected committed state, no error or activation");
  if(index===1)malformedBase=state;
  counts.reports++;counts.complete_committed_bytes+=state.length;
  let previous=r.initial;
  for(const h of r.whole_creation_history){
   need(equal(h.before,previous),"entire state history joins");
   const request=wire(h.request_hex,h.request);
   need(u64(request,8)===BigInt(h.request_words.length),"all original command records");
   for(let j=0;j<h.request_words.length;j++){need(h.request_words[j].length===8,"eight request words");for(let k=0;k<8;k++)need(u64(request,32+64*j+8*k)===BigInt(h.request_words[j][k]),"full request word "+j+":"+k);}
   counts.full_request_frames++;
   need(h.attempts.length>=1,"actual source attempt sequence");
   for(let n=0;n<h.attempts.length;n++){
    const attempt=h.attempts[n],response=wire(attempt.entry_response_hex,attempt.entry_response,true);
    need(attempt.ordinal===n&&BigInt(attempt.entry_returned)===BigInt(response.length)&&u64(response,24)===BigInt(attempt.entry_status),"complete attempt extent/status");
    need(attempt.semantic_error_commit==="0","no special error commit");
    if(n<h.attempts.length-1)need(attempt.entry_status==="3"&&attempt.discarded_trial_retry_from_original_committed===true,"exact discarded capacity retry");
    else need(attempt.entry_status==="0"&&attempt.committed===true&&equal(attempt.complete_trial_state,h.after),"whole final committed attempt");
    counts.full_attempt_response_frames++;
   }
   const response=wire(h.response_hex,h.response,true);need(u64(response,24)===0n&&h.status==="0"&&h.error==="0"&&h.family==="0","actual original successful prefix");
   need(u64(response,48)===BigInt(h.value)&&equal(h.response,h.attempts.at(-1).entry_response),"whole public source response");
   counts.full_public_response_frames++;previous=h.after;
  }
  need(equal(previous,r.complete_committed_state),"entire final history identity");
  const expected=[[32,1],[32,2],[32,0],[32,3],[31,1],[33,1],[9,1],[18,1],[19,1]];
  need(r.rows.length===expected.length,"nine complete probes");
  let admitted=0,unchanged=0;
  for(let n=0;n<r.rows.length;n++){
   const row=r.rows[n];need(row.opcode===expected[n][0]&&row.position===expected[n][1]&&row.handle===r.handle&&row.node===r.node,"fixed complete probe");
   const old=delta(state,row.old_complete_delta),current=delta(state,row.new_complete_delta);
   same(old,row.old_state);same(current,row.new_state);
   need(u64(old,0)===BigInt(row.old_error)&&u64(current,0)===BigInt(row.new_error),"real whole error words");
   const oldSame=old.every((x,i)=>x===state[i]),newSame=current.every((x,i)=>x===state[i]),wholeSame=old.every((x,i)=>x===current[i])&&row.old_value===row.new_value;
   need(row.old_complete_bytes_unchanged===oldSame&&row.new_complete_bytes_unchanged===newSame&&row.whole_old_new_equal===wholeSame,"complete value/state observation flags");
   const target=index<4&&n<2;
   if(target){need(row.old_value==="0"&&row.old_error==="7"&&row.new_value===r.node&&row.new_error==="0"&&newSame,"only declared exact admission");admitted++;counts.new_admissions++;}
   else {need(wholeSame,"all other probes preserve complete old behavior");unchanged++;counts.whole_equal_old_current++;}
   counts.argument_probes++;
  }
  for(const key of Object.keys(coverage))for(const v of r.coverage.current[key])coverage[key].add(v);
  summaries.push({index,dtype,rank,derived,requires_grad:grad,state:r.complete_committed_state,creation_frames:r.whole_creation_history.length,argument_probes:r.rows.length,new_admissions:admitted,whole_equal_old_current:unchanged});
 }
 need(controls.schema==="heptatorch.scoped-main3204-typed2877.argument-invalid-controls.v1"&&controls.status==="PASS_COMPLETE_FINITE_OLD_CURRENT_EQUAL_REFUSALS_SOURCE_ONLY"&&controls.source_model===true&&controls.native_executed===false,"complete source-only controls");
 same(malformedBase,controls.baseline);need(controls.controls.length===21,"all original21 controls");
 const seen=new Set();
 for(const c of controls.controls){
  need(!seen.has(c.name),"unique named malformed control");seen.add(c.name);
  const before=delta(malformedBase,c.complete_input_delta);same(before,c.before);
  if(c.input_mutation){need(u64(malformedBase,c.input_mutation.offset)===BigInt(c.input_mutation.old_word)&&u64(before,c.input_mutation.offset)===BigInt(c.input_mutation.new_word),"entire exact input word mutation");}
  const old=delta(before,c.old.whole_state_delta),current=delta(before,c.current.whole_state_delta);
  need(c.old.value==="0"&&c.current.value==="0"&&c.old.exception===null&&c.current.exception===null,"real refusal without interpreter exception");
  need(u64(old,0)===BigInt(c.old.error)&&u64(current,0)===BigInt(c.current.error),"whole refusal error words");
  need(old.every((x,i)=>x===current[i])&&c.whole_old_current_equal===true&&c.not_admitted===true,"whole old/current refusal equality");
  counts.malformed_controls++;
 }
 need(counts.argument_probes===72&&counts.new_admissions===8&&counts.whole_equal_old_current===64&&counts.malformed_controls===21,"entire finite scope");
 return{schema:"heptatorch.scoped-main3204-typed2877.argument-finite-readback.v1",status:"PASS_COMPLETE_FINITE_SOURCE_RECORD_READBACK_ONLY",counts,cases:summaries,current_probe_coverage:Object.fromEntries(Object.entries(coverage).map(([k,v])=>[k,[...v].sort()])),native_executed:false,Torch_executed:false,public_matmul_executed:false,prototype_safe_for_production_execution:false,full3204_integration_complete:false};
}