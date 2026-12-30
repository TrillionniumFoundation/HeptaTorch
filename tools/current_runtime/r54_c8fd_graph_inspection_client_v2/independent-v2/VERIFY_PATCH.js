function verifyCurrentInspectionPatch(assets, B) {
  "use strict";
  const need=(v,m)=>{if(!v)throw Error(m);};
  const pin=s=>B.pin(B.utf8(s));
  const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
  const expected={
    candidate:{bytes:199341,sha256:"71dff499c6218fca7ae4c9e7afa3d1e4481c8249e270894fef8ab9791d30686d"},
    original_inverse:{bytes:418678,sha256:"fa62ed8acaa9730dc5a88d5a12a10e19f0522cf109c41a0039bf49656e50460f"},
    v1_inverse:{bytes:419139,sha256:"feb81b24de8c8ffaccd431beca48c4ac6d3bc0e0dd880cdc8392400bbc4ba46b"},
    local_actual:{bytes:13722,sha256:"9f738802855c4ac43e3b02bed54818aab4b84f798ae8bf0a54ddc48f910e2ea3"}
  };
  for(const [k,r] of Object.entries(expected))need(same(pin(assets[k]),r),"whole input "+k);
  const a=JSON.parse(assets.original_inverse),v=JSON.parse(assets.v1_inverse);
  need(a.ordered_whole_source_steps.length===4&&v.edits.length===3,"4 and 3 whole edits");
  function replay(old,target,steps) {
    let current=old; const out=[];
    for(let i=0;i<steps.length;i++){
      const r=steps[i],beforePin=r.input||r.whole_before,afterPin=r.output||r.whole_after;
      need(same(pin(current),beforePin),"whole forward before "+i);
      const offset=current.indexOf(r.before);
      need(offset>=0&&current.indexOf(r.before,offset+1)===-1,"unique forward region "+i);
      if(Object.prototype.hasOwnProperty.call(r,"offset"))need(offset===r.offset,"position "+i);
      current=current.slice(0,offset)+r.after+current.slice(offset+r.before.length);
      need(same(pin(current),afterPin),"whole forward after "+i);
      out.push({ordinal:i+1,offset_utf8:B.utf8(current.slice(0,offset)).length,
                before:pin(r.before),after:pin(r.after),input:beforePin,output:afterPin});
    }
    need(current===target,"complete forward equality");
    for(let i=steps.length-1;i>=0;i--){
      const r=steps[i],beforePin=r.input||r.whole_before,afterPin=r.output||r.whole_after;
      need(same(pin(current),afterPin),"whole reverse input");
      const offset=current.indexOf(r.after);
      need(offset>=0&&current.indexOf(r.after,offset+1)===-1,"unique reverse region");
      current=current.slice(0,offset)+r.before+current.slice(offset+r.after.length);
      need(same(pin(current),beforePin),"whole reverse output");
    }
    need(current===old,"complete reverse equality");
    return out;
  }
  need(same(pin(a.original_utf8),a.original)&&same(pin(a.candidate_utf8),a.candidate),"original inverse endpoints");
  need(a.candidate_utf8===assets.candidate&&v.after.whole_utf8===assets.candidate,"same complete candidate");
  need(same(pin(v.before.whole_utf8),v.before)&&same(pin(v.after.whole_utf8),v.after),"v1 inverse endpoints");
  const originalReplay=replay(a.original_utf8,a.candidate_utf8,a.ordered_whole_source_steps);
  const v1Replay=replay(v.before.whole_utf8,v.after.whole_utf8,v.edits);
  function method(s,name){
    const starts=[...s.matchAll(new RegExp("^    def "+name+"\\(","gm"))];
    need(starts.length===1,"unique method "+name);
    const start=starts[0].index,endCandidates=[s.indexOf("\n    def ",start+1),s.indexOf("\nclass ",start+1)].filter(x=>x>=0);
    return s.slice(start,endCandidates.length?Math.min(...endCandidates):s.length);
  }
  const retained=[];
  for(const name of ["_sync_native_graph_owners","_clear_native_graph_owners"]){
    const before=method(a.original_utf8,name),after=method(assets.candidate,name);
    need(before===after,"complete original owner algorithm "+name);
    retained.push({name,...pin(before)});
  }
  const actual=JSON.parse(assets.local_actual);
  need(actual.checks===20&&actual.results.length===20,"20 complete independent local checks");
  need(actual.NoEffects_events.length===0&&actual.native_executed===false&&actual.HIA_executed===false,"scope");
  need(actual.backend_liveness_is_synthetic===true&&actual.original3043_qualification===null&&actual.full_SOURCE_qualification===null,"qualification limits");
  const cases=actual.results.map(x=>x.case);
  need(new Set(cases).size===20,"unique checks");
  for(const name of ["initial_dirty_requires_sync_then_second_inspection_can_skip",
      "failed_mutation_then_pure_inspection_resynchronizes",
      "outer_old_clean_does_not_hide_caught_nested_event_failure",
      "caught_mutable_conversion_failure_changes_epoch",
      "caught_expected_iterator_failure_changes_epoch",
      "real_direct_probe_native_error_requires_next_sync",
      "successful_direct_probe_inside_inspection_changes_epoch",
      "request_preflight_exception_keeps_boundary_dirty",
      "original_sync_exception_requires_later_full_sync",
      "failure_caught_by_finalizer_during_sync_leaves_dirty"])need(cases.includes(name),"required boundary case "+name);
  return {schema:"r54.inspection.independent-v2-source-and-lifetime-replay.v1",
    status:"PASS_COMPLETE_SOURCE_INVERSES_AND_INDEPENDENT_LOCAL_BOUNDARIES",
    inputs:expected,original:a.original,candidate:a.candidate,
    original_to_v2:originalReplay,v1_to_v2:v1Replay,unchanged_original_owner_algorithms:retained,
    local_checks:cases,NoEffects_events:[],H_job_started:false,native_executed:false,
    arbitrary_native_failure_rollback_assumed:false,original3043_qualification:null,SOURCE_qualification:null};
}