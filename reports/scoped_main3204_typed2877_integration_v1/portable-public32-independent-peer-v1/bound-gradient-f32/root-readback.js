async function reconstructBoundGradientOwnerEvidence(phases,identity,observe,onPhase) {
 const need=(x,m)=>{if(!x)throw Error("independent bound-gradient replay: "+m);},equal=(a,b)=>a.length===b.length&&a.every((x,i)=>x===b[i]),dehex=h=>{need(typeof h==="string"&&h.length%2===0&&!/[^0-9a-f]/.test(h),"complete lowercase hex");return Uint8Array.from(h.match(/../g)||[],x=>parseInt(x,16));},sameId=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function apply(base,log){
  need(sameId(identity(base),log.base),"entire delta base identity");
  const out=new Uint8Array(log.result_length);out.set(base.subarray(0,Math.min(base.length,out.length)));let end=0;
  for(const r of log.complete_byte_differences){const before=dehex(r.before_hex),after=dehex(r.after_hex);need(before.length===after.length&&after.length>0&&r.offset>=end&&r.offset+after.length<=out.length,"ordered complete changed interval");need(equal(out.slice(r.offset,r.offset+before.length),before),"all original bytes of changed interval");need(before.every((v,i)=>v!==after[i]),"every interval byte is changed");out.set(after,r.offset);end=r.offset+after.length;}
  need(sameId(identity(out),log.result),"entire resulting state identity");need(log.full_bytes_compared===out.length,"reported full comparison extent");
  if(out.length<base.length)need(equal(dehex(log.truncated_base_tail_hex),base.slice(out.length)),"complete truncated original tail");else need(log.truncated_base_tail_hex==="","no nonexistent truncated tail");
  return out;
 }
 let state=new Uint8Array(phases[0].original_init.complete_initial_from_all_zero.base.bytes);
 state=apply(state,phases[0].original_init.complete_initial_from_all_zero);
 const rows=[];let publicRequests=0,probes=0;
 for(let pi=0;pi<phases.length;pi++){
  const p=phases[pi],start=state.slice();need(sameId(identity(state),p.complete_phase_input),"whole predecessor phase input");need(p.all_requested_actions_completed&&p.rows.length===p.actions.length,"all explicit actions completed");
  for(let ri=0;ri<p.rows.length;ri++){
   const r=p.rows[ri],before=state.slice();need(!r.error&&!r.observation_error,"no execution/observation failure");
   need(sameId(identity(before),r.complete_before_owner.whole_state),"observed whole before state"); need(JSON.stringify(observe(before,identity))===JSON.stringify(r.complete_before_owner),"all decoded original before Owner fields");
   state=apply(before,r.complete_committed_delta);
   need(sameId(identity(state),r.complete_after_owner.whole_state),"observed whole after state"); need(JSON.stringify(observe(state,identity))===JSON.stringify(r.complete_after_owner),"all decoded original after Owner fields");
   if(r.action.kind==="probe"){probes++;need(r.history===undefined||r.history===null,"no fictitious request for readonly probe");need(r.probe.return_value==="1"&&r.probe.complete_state_unchanged&&equal(before,state),"exact selected readonly probe and complete no writes");}
   else{publicRequests++;const h=r.history;need(h.status==="0"&&sameId(identity(before),h.before)&&sameId(identity(state),h.after),"entire actual successful request transition");need(sameId(identity(dehex(h.request_hex)),h.request)&&sameId(identity(dehex(h.response_hex)),h.response),"entire original request/response bytes");need(h.attempts.length===1&&h.attempts[0].committed===true&&h.attempts[0].entry_status==="0","single successful original trial");const trial=apply(before,r.complete_trial_delta);need(equal(trial,state)&&sameId(identity(trial),h.attempts[0].complete_trial_state),"whole actual committed trial equals result");}
   rows.push({phase:pi,row:ri,label:r.action.label,before:identity(before),after:identity(state),complete_bytes_replayed:state.length});
  }
  const aggregate=apply(start,p.complete_phase_delta);need(equal(aggregate,state)&&sameId(identity(state),p.complete_phase_output),"independent whole phase and per-action delta agreement"); if(onPhase)await onPhase(pi,state,rows.slice(),publicRequests,probes);
 }
 return{all_five_phases_replayed:true,public_requests:publicRequests,readonly_source_probes:probes,total_rows:rows.length,all_original_requests_and_replies_whole_verified:true,all_complete_trial_states_reconstructed:true,complete_final_state:identity(state),rows};
}