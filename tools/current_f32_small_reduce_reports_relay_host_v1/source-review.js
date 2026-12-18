function reviewOwner69Relay(sources,hostSource,workflowGenerator,identity){
 const checks=[],need=(x,n)=>{if(!x)throw Error(n);checks.push(n);};
 const ns="tools/current_f32_small_reduce_reports_relay_v1",wf=".github/workflows/hia-current-f32-small-reduce-reports-relay.yml";
 const ledger=JSON.parse(sources[ns+"/source-edits.json"]),old=sources["tools/current_f32_small_reduce_failure_recovery_v1/receive.py"],current=sources[ns+"/receive.py"];
 const canonical=v=>JSON.stringify(v,(_,x)=>x&&typeof x==="object"&&!Array.isArray(x)?Object.fromEntries(Object.entries(x).sort(([a],[b])=>a<b?-1:a>b?1:0)):x);
 function defs(raw){const m=[...raw.matchAll(/^(?:def|class) ([A-Za-z_]\w*)[^\n]*\n/gm)];return Object.fromEntries(m.map((x,i)=>[x[1],raw.slice(x.index,i+1<m.length?m[i+1].index:raw.length)]));}
 need(old===ledger.complete_original_receiver,"whole original receiver equals fixed full input");
 const previous=defs(old),now=defs(current),whole=[];let assembled=ledger.program_header;
 for(const name of["need","identity","read_stable"]){const a=previous[name].replace(/\n+$/,"\n"),b=now[name].replace(/\n+$/,"\n");need(a===b&&canonical(identity(a))===canonical(ledger.copied_complete_helpers[name]),"entire copied bootstrap helper "+name);assembled+=a+"\n\n";whole.push({name,identity:identity(a)});}
 assembled+=ledger.new_functions_and_entrypoint;need(assembled===current,"whole new receiving module literal assembly");
 const generated=new Function("return ("+workflowGenerator+");")()(sources,identity);need(generated===sources[wf],"entire workflow regenerated exactly");
 const edits=[],original=ledger.finalizer_whole_original;let after=original;
 for(const e of ledger.finalizer_literal_edits){
  need(after.indexOf(e.before)===e.at&&after.split(e.before).length===2,"one literal full finalizer forward at "+e.at);
  const left=after.slice(Math.max(0,e.at-160),e.at),right=after.slice(e.at+e.before.length,e.at+e.before.length+160);
  const beforeSpan=left+e.before+right,afterSpan=left+e.after+right;need(after.split(beforeSpan).length===2,"unique entire forward span");
  const next=after.slice(0,e.at)+e.after+after.slice(e.at+e.before.length);need(next.split(afterSpan).length===2,"unique inverse span including removed-line anchors");
  edits.push({...e,before_span:beforeSpan,after_span:afterSpan,before_identity:identity(after),after_identity:identity(next)});after=next;
 }
 need(after===ledger.finalizer_whole_after,"whole finalizer forward equality");let positional=after,global=after;
 for(const e of [...edits].reverse()){need(positional.slice(e.at,e.at+e.after.length)===e.after,"entire coordinate inverse precondition");positional=positional.slice(0,e.at)+e.before+positional.slice(e.at+e.after.length);need(global.split(e.after_span).length===2,"entire anchored global inverse uniqueness");global=global.replace(e.after_span,e.before_span);}
 need(positional===original&&global===original,"both whole finalizer inverses recover every original byte");
 const c=JSON.parse(sources[ns+"/source-contract.json"]),d=c.whole_archive_members_derivation,census=JSON.parse(sources[ns+"/complete-original-census.json"]);
 const names=[...["source","received"].flatMap(g=>d.source_and_received_each.map(n=>g+"/"+n)),...d.received_additional.map(n=>"received/"+n),...["before","after"].flatMap(t=>d.official_before_and_after_each.map(n=>"received/official-"+t+"-"+n)),...d.complete_metadata_members.map(n=>"received/complete-members/"+n),...Object.keys(census.entire_disjoint_group_population.reports.files).map(n=>"received/selected/"+n)].sort();
 need(names.length===363&&new Set(names).size===363&&canonical(names)===canonical(c.whole_archive_members),"entire expected archive output census");
 need(c.critical_original_files.length===10&&c.critical_original_files.reduce((n,r)=>n+r.identity.bytes,0)===3164169,"entire critical original file selection");
 const host=new Function("return ("+hostSource+");")()(identity),controls=host.controls(sources);need(controls.rejection_count===16&&controls.positive_controls===3,"all generic host controls rerun");
 return{schema:"heptatorch.owner69.complete-critical-reports-relay.full-source-review.v1",status:"PASS_WHOLE_SOURCE_ASSEMBLY_WORKFLOW_INVERSES_AND_HOST_CONTROLS_ONLY",complete_receiving_module:identity(current),complete_workflow:identity(sources[wf]),complete_host:identity(hostSource),copied_complete_bootstrap_helpers:whole,checks,complete_finalizer_derivation:edits,whole_global_and_coordinate_inverses:true,complete_expected_archive_members:names,host_controls:controls,actual_reports_archive_received:false,Python_executed:false,native_executed:false,original_failure_reclassified:false,public_qualification:"HOLD"};
}