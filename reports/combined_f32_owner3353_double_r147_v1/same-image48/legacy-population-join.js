function qualifyFrozenPopulation(N,T,C,P,O,terminal,stdout,stderr,bind,compare,pin){
 const need=(v,m)=>{if(!v)throw Error(m);};
 const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
 const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const comparison=compare(N,T,C,P,bind);
 need(comparison.differences.length===0&&comparison.missing_snapshots.length===0,"all original fourteen fields present and equal");
 need(N.status==="PASS_COMPLETE_OBSERVATION_ONLY"&&N.native_executed===true&&!N.observation_failed.length&&!N.functionality_incomplete.length,"complete original native observer PASS");
 need(O.status===N.status&&O.all_inputs_unchanged&&same(O.actual_report,bind.native_report)&&same(O.identity,{source:bind.source,native:bind.native}),"entire native observation envelope");
 need(same(O.source_index,bind.native_source_index)&&O.original_full_Owner_byte_equality_assertions_unchanged&&O.original_observe_body_only_two_ordinary57_error_codes_changed,"frozen complete observer lineage");
 need(same(O.terminal,terminal)&&terminal.started&&terminal.exit_code===0&&terminal.stdout_EOF&&terminal.stderr_EOF,"complete actual native process");
 need(same(pin(stdout),{bytes:terminal.stdout_bytes,sha256:terminal.stdout_sha256})&&same(pin(stderr),{bytes:terminal.stderr_bytes,sha256:terminal.stderr_sha256})&&stderr==="","whole process streams");
 for(const k of ["timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"])need(!terminal[k]||(Array.isArray(terminal[k])&&terminal[k].length===0),"clean process completion "+k);
 let frames=0,endpoints=0;const rows=[];
 for(let i=0;i<P.cases.length;i++){
  const p=P.cases[i],n=N.rows[i],t=T.rows[i];
  need(n.status==="PASS_COMPLETE_OBSERVATION_ONLY"&&n.error===null&&n.native_exit_code===0&&n.forward_chain_completed,"whole native case completion");
  need(n.operations.every(x=>x.executed&&x.status===0),"actual forward execution");
  for(const b of [n.backward,n.second_backward])need(b.executed&&b.status===0&&b.opcode===p.backward_opcode,"both actual backward rounds");
  need(n.after_free.complete_Owner_equal&&same(n.after_free.before,n.after_free.after),"freed error preserves the complete original Owner");
  if(p.backward_opcode===57)need(n.after_free.status===10&&n.after_free.payload===null,"unchanged ordinary57 freed error");
  else need(p.backward_opcode===58&&n.after_free.status===0&&n.after_free.value===10&&same(n.after_free.payload,[10,0,0,p.unary_operation]),"unchanged exact partial58 empty freed response");
  need(n.transactional_after_free.status===10&&n.transactional_after_free.complete_Owner_rollback_verified&&same(n.transactional_after_free.before,n.transactional_after_free.after),"original transactional freed-error rollback");
  need(t.after_free_exception?.type==="RuntimeError"&&t.cycles.length===2,"actual reference lifecycle");
  need(same(n.final_lifetime.counts,[0,1,0,0,0,1,0,0]),"original release leaves only the descriptor page and its hold");
  need(n.complete_Owner_endpoints===2*n.frames,"complete Owner endpoint population");
  frames+=n.frames;endpoints+=n.complete_Owner_endpoints;
  rows.push({name:n.name,backward_opcode:p.backward_opcode,frames:n.frames,complete_Owner_endpoints:n.complete_Owner_endpoints,after_free:n.after_free,transactional_after_free:n.transactional_after_free,final_lifetime_counts:n.final_lifetime.counts});
 }
 need(frames===N.frames&&endpoints===N.complete_Owner_endpoints&&comparison.snapshots===112&&comparison.compared_fields===1568,"entire frozen sixteen-case population");
 return {schema:"heptatorch.original-lowrank-f32-frozen-population-join.r145.v1",status:"PASS_EXACT_FROZEN16_FIELDS_AND_LIFECYCLE",cases:16,fields:comparison.fields,snapshots:comparison.snapshots,compared_fields:comparison.compared_fields,differences:[],missing_snapshots:[],frames,complete_Owner_endpoints:endpoints,rows,binding:bind,scope:"Only the complete original frozen sixteen-case population and its unchanged observer assertions.",full_f32_operator_domain_qualified:false,global_registry_counts_changed:false,default_runtime_promoted:false,full_pytorch_rewrite_complete:false,reference_values_or_tolerance_changed:false};
}
