async function reviewReachableInputs53(read, identity) {
  const D_PIN = {"path":"continuation/public_backward_inputs_v1/reachable-blocks-v1/complete-derivation.json","blob_sha":"e59dd32f19a29670d172602e01726918e3aac516","bytes":844754,"sha256":"279afcd5efaca532c211042134aaff558c14eddcb65b35ff3f9c4b66e02dd4bf"};
  const cache = new Map(), facts = [], checks = [];
  function need(ok, text) { if (!ok) throw Error(text); checks.push(text); }
  function same(a,b) {
    if (typeof a !== typeof b || (a === null) !== (b === null) || Array.isArray(a) !== Array.isArray(b)) return false;
    if (Array.isArray(a)) return a.length===b.length && a.every((x,i)=>same(x,b[i]));
    if (a && typeof a==="object") { const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return same(ak,bk)&&ak.every(k=>same(a[k],b[k])); }
    return a===b;
  }
  const id = p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const key = p=>p.path+"|"+p.blob_sha;
  async function many(pins) {
    const distinct=[]; const seen=new Set();
    for(const p of pins) if(!cache.has(key(p))&&!seen.has(key(p))){seen.add(key(p));distinct.push(p);}
    for(let i=0;i<distinct.length;i+=4){
      const batch=distinct.slice(i,i+4);
      const received=await Promise.allSettled(batch.map(p=>read(p)));
      for(let j=0;j<batch.length;j++){
        const p=batch[j],r=received[j]; need(r.status==="fulfilled","whole read completed: "+p.path);
        need(typeof r.value==="string"&&same(identity(r.value),id(p)),"whole three identities: "+p.path);
        cache.set(key(p),r.value);facts.push(p);
      }
    }
    return pins.map(p=>cache.get(key(p)));
  }
  async function get(pin){return (await many([pin]))[0];}
  function replace(raw,e,reverse=false){
    const a=reverse?e.new:e.old,b=reverse?e.old:e.new;
    need(typeof a==="string"&&typeof b==="string"&&a&&b&&a!==b&&Number.isSafeInteger(e.count)&&e.count>0,"strict nonempty literal");
    need(raw.split(a).length-1===e.count,"exact literal population");
    return raw.split(a).join(b);
  }
  function section(raw,name){
    const start=raw.indexOf("def "+name+"(");
    need(start>=0&&(start===0||raw[start-1]==="\n"),"whole Python function present "+name);
    const tail=raw.slice(start+1),m=tail.match(/\n(?:def |class |if __name__)/);
    return raw.slice(start,m?start+1+m.index+1:raw.length);
  }
  function cfg(raw){
    need(raw.endsWith("\nend\n"),"whole CFG end");
    const lines=raw.slice(0,-1).split("\n"),head=lines.shift();
    need(lines.pop()==="end","whole CFG terminator");
    const hm=head.match(/^fn (\w+)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\((\w+)\)$/);
    need(!!hm,"whole CFG header");
    const blocks=[],map={};
    for(const line of lines){
      const m=line.match(/^block (\w+)\(([^)]*)\)$/);
      if(m){need(!Object.hasOwn(map,m[1]),"unique CFG block "+hm[1]+"."+m[1]);const b={name:m[1],lines:[line]};blocks.push(b);map[b.name]=b;}
      else{need(blocks.length>0&&line.startsWith("  "),"complete CFG instruction coverage");blocks.at(-1).lines.push(line);}
    }
    need(Object.hasOwn(map,hm[5]),"declared CFG entry");
    for(const b of blocks){
      const last=b.lines.at(-1),branch=last.match(/^  branch \w+ (\w+)\([^)]*\) (\w+)\([^)]*\)$/),jump=last.match(/^  jump (\w+)\([^)]*\)$/),ret=last.match(/^  ret\([^)]*\)$/);
      need([branch,jump,ret].filter(Boolean).length===1,"one CFG terminal "+hm[1]+"."+b.name);
      b.edges=branch?[branch[1],branch[2]]:jump?[jump[1]]:[];
      need(b.edges.every(x=>Object.hasOwn(map,x)),"all CFG edges resolve");
      b.body=b.lines.join("\n")+"\n";delete b.lines;
    }
    const visited=new Set(),queue=[hm[5]];
    while(queue.length){const n=queue.shift();if(visited.has(n))continue;visited.add(n);queue.push(...map[n].edges);}
    return {name:hm[1],header:head,entry:hm[5],blocks,unreachable:blocks.filter(x=>!visited.has(x.name)).map(x=>x.name)};
  }
  const D=JSON.parse(await get(D_PIN));
  need(D.schema==="heptatorch.public-backward-inputs.reachable-blocks.complete-derivation.v1","fixed complete derivation schema");
  const routes=[...D.program_routes,...D.json_routes];
  await many(routes.flatMap(r=>[r.before,r.after]));
  for(const route of D.program_routes){
    const before=await get(route.before),after=await get(route.after);
    let value=before;for(const edit of route.edits)value=replace(value,edit);
    need(value===after,"whole forward program "+route.role);
    for(const edit of route.edits.slice().reverse())value=replace(value,edit,true);
    need(value===before,"whole inverse program "+route.role);
  }
  for(const route of D.json_routes){
    const before=JSON.parse(await get(route.before)),after=JSON.parse(await get(route.after));
    let value=JSON.parse(JSON.stringify(before));
    need(new Set(route.changes.map(x=>x.key)).size===route.changes.length,"unique exact JSON fields "+route.role);
    for(const item of route.changes){
      need(Object.hasOwn(value,item.key)===item.before_present&&(!item.before_present||same(value[item.key],item.before)),"entire JSON before value "+route.role+"."+item.key);
      if(item.after_present)value[item.key]=item.after;else delete value[item.key];
    }
    need(same(value,after),"whole JSON forward "+route.role);
    for(const item of route.changes.slice().reverse()){if(item.before_present)value[item.key]=item.before;else delete value[item.key];}
    need(same(value,before),"whole JSON inverse "+route.role);
  }
  const jr=role=>D.json_routes.find(x=>x.role===role);
  const I=JSON.parse(await get(D.core_input)),oldI=JSON.parse(await get(D.old_core_input));
  const J=JSON.parse(await get(D.cold_input)),oldJ=JSON.parse(await get(D.old_cold_input));
  const W=JSON.parse(await get(D.workflow_input)),oldW=JSON.parse(await get(D.old_workflow_input));
  const packet=JSON.parse(await get(jr("function_packet").after)),oldPacket=JSON.parse(await get(jr("function_packet").before));
  const delta=JSON.parse(await get(D.function_delta));
  need(same(I.reachability_repair.function_delta,D.function_delta)&&same(delta.original_packet,jr("function_packet").before),"whole exact original function lineage");
  const oldUnit=await get(D.original_failed_module),newUnit=await get(D.candidate_module);
  need(same(identity(oldUnit),id(delta.original_unit))&&same(identity(newUnit),id(delta.candidate_unit)),"whole declared module endpoints");
  let forward=oldUnit;for(const r of delta.changes){
    need(forward.split(r.before_body).length===2&&same(identity(r.before_body),r.before_identity)&&same(identity(r.body),r.after_identity),"whole exact changed function "+r.name);
    need(replace(r.before_body,r.edit)===r.body&&replace(r.body,r.edit,true)===r.before_body,"whole function inverse "+r.name);
    forward=forward.replace(r.before_body,r.body);
  }
  need(forward===newUnit,"whole module forward");
  for(const r of delta.changes.slice().reverse())forward=forward.replace(r.body,r.before_body);
  need(forward===oldUnit&&oldUnit.length-newUnit.length===112,"whole module inverse and exact112 deletion");
  need(oldUnit.slice(0,oldUnit.indexOf("\nblock ")).split("\n").slice(0,-1).join("\n")===newUnit.slice(0,newUnit.indexOf("\nblock ")).split("\n").slice(0,-1).join("\n"),"unchanged module header imports exports");
  const originalGraphs=[],candidateGraphs=[];
  need(packet.new_functions.length===19&&oldPacket.new_functions.length===19,"all19 complete new function population");
  for(let i=0;i<19;i++){
    const before=oldPacket.new_functions[i],after=packet.new_functions[i],a=cfg(before.body),b=cfg(after.body);
    need(a.name===b.name&&a.header===b.header&&a.entry===b.entry,"whole function ABI and entry "+a.name);
    need(b.unreachable.length===0,"all candidate blocks reachable "+b.name);
    const changed=delta.changes.find(r=>r.name===a.name);
    if(changed){
      need(same(a.unreachable,["done"])&&a.blocks.length===b.blocks.length+1,"only original done unreachable "+a.name);
      for(const block of b.blocks){const previous=a.blocks.find(x=>x.name===block.name);need(previous&&same(previous,block),"all retained block bytes and edges "+a.name+"."+block.name);}
      need(after.body.replace(changed.edit.new,changed.edit.old)===before.body,"negative reinsertion equals original whole bad function");
      need(cfg(before.body).unreachable.length===1,"original negative refused by reachability "+a.name);
    }else need(before.body===after.body&&same(a,b),"every other new whole function unchanged "+a.name);
    originalGraphs.push({name:a.name,blocks:a.blocks.length,unreachable:a.unreachable});
    candidateGraphs.push({name:b.name,blocks:b.blocks.length,unreachable:b.unreachable});
  }
  need(same(originalGraphs.filter(x=>x.unreachable.length).map(x=>x.name),["backward_inputs_check_node_v1","backward_inputs_release_saved_v1"]),"exact original two function defects");
  const parts=JSON.parse(await get(D.original_aggregate_parts));await many(parts.parts.map(p=>p.pin));
  const basis=(await Promise.all(parts.parts.map(p=>get(p.pin)))).join("");
  need(same(identity(basis),D.aggregate.basis),"whole original6fa recovered from exact21 ordered parts");
  let prior=basis;for(const r of oldPacket.changed_functions){need(prior.split(r.before_body).length===2,"unique original aggregate change");prior=prior.replace(r.before_body,r.body);}prior+=oldPacket.new_functions.map(x=>x.body).join("");
  need(same(identity(prior),D.aggregate.original),"whole original failed d570 aggregate");
  let current=prior;for(const r of delta.changes){need(current.split(r.before_body).length===2,"unique original new function body");current=current.replace(r.before_body,r.body);}
  need(same(identity(current),D.aggregate.candidate)&&same(D.aggregate.candidate,I.expected_runtime),"whole candidate aggregate three identities");
  let inverse=current;for(const r of delta.changes.slice().reverse())inverse=inverse.replace(r.body,r.before_body);need(inverse===prior,"whole complete aggregate inverse");
  const counts=s=>({functions:[...s.matchAll(/^fn .+ entry\(/gm)].length,blocks:[...s.matchAll(/^block /gm)].length,instructions:s.split(" = ").length-1});
  need(same(counts(prior),D.aggregate.before_counts)&&same(counts(current),I.runtime_counts)&&same(I.runtime_counts,{functions:4230,blocks:43413,instructions:199405}),"complete aggregate counts with two dead assignments removed");
  const typed=Function(await get(D.typed_checker))(),headers={};
  for(const m of basis.matchAll(/^fn (\w+)\([^\n]+$/gm))headers[m[1]]=m[0];
  need(same(typed(oldPacket.new_functions.concat(oldPacket.changed_functions),headers),oldPacket.complete_typed_SSA),"original full21 typed observations preserved");
  need(same(typed(packet.new_functions.concat(packet.changed_functions),headers),packet.complete_typed_SSA),"candidate full21 typed observations actually recomputed");
  need(same(packet.complete_module_dependencies,oldPacket.complete_module_dependencies)&&same(packet.complete_topological_layers,oldPacket.complete_topological_layers)&&same(packet.complete_function_ownership,oldPacket.complete_function_ownership)&&same(packet.source_external_calls,oldPacket.source_external_calls),"complete DAG ownership and all22396 calls unchanged");
  const manifest=JSON.parse(await get(jr("manifest").after)),oldManifest=JSON.parse(await get(jr("manifest").before));
  const expectedManifest=JSON.parse(JSON.stringify(oldManifest));expectedManifest.runtime={path:"runtime.hepta",sha256:I.expected_runtime.sha256,...I.runtime_counts};expectedManifest.units.find(x=>x.name==="public_backward_inputs_v1").sha256=D.candidate_module.sha256;
  need(same(expectedManifest,manifest)&&manifest.units.length===53,"only complete new module and aggregate manifest facts changed");
  need(same(I.expected_client14,oldI.expected_client14)&&same(I.future_original46_objects,oldI.future_original46_objects)&&same(I.new_case_program,oldI.new_case_program)&&same(I.original_None_case_program,oldI.original_None_case_program),"entire client14 plans35/48 and28/46 and original46 objects unchanged");
  for(const [label,v,list,fc,pc,bc] of [["core",I,I.fixed_dependencies,"file_count","python_count","complete_file_bytes"],["cold",J,J.files,"file_count","python_count","full_file_bytes"],["workflow",W,W.files,"file_count","python_count","full_file_bytes"]]){
    need(same(list.map(x=>x.path),[...new Set(list.map(x=>x.path))].sort()),"whole ordered unique registry "+label);
    need(list.length===v[fc]&&list.filter(x=>x.path.endsWith(".py")).length===v[pc]&&list.reduce((n,x)=>n+x.bytes,0)===v[bc],"whole registry census "+label);
  }
  need(I.file_count===149&&I.python_count===78&&J.file_count===154&&J.python_count===82&&W.file_count===170&&W.python_count===94,"exact changed closure populations");
  await many(W.files);
  const wmap=new Map(W.files.map(p=>[p.path,p])),jmap=new Map(J.files.map(p=>[p.path,p]));
  for(const p of I.fixed_dependencies)need(same(wmap.get(p.path),p)&&same(jmap.get(p.path),p),"complete source dependency in both consumers "+p.path);
  for(const p of J.files)need(same(wmap.get(p.path),p),"complete cold dependency "+p.path);
  need(same(J.source_input,D.core_input)&&same(W.core_input,D.core_input)&&same(W.cold_input,D.cold_input)&&same(W.core_program,I.programs.apply)&&same(J.programs.apply,I.programs.apply),"exact producer and both downstream inputs");
  for(const role of ["cold","source_phase","outer","supervisor","phase_reader"])need(same(J.programs[role],W.programs[role]),"same program binding "+role);
  need(same(W.deadlines_seconds,oldW.deadlines_seconds)&&same(W.budgets,oldW.budgets)&&same(W.execution,oldW.execution),"all original deadlines caps architecture and execution envelope unchanged");
  need(same(W.console,oldW.console)&&W.console.roles.length===45&&W.console.one_shared_budget_bytes===2*1024*1024,"entire original45 role single2MiB console contract unchanged");
  need(same(W.retained_files,oldW.retained_files)&&same(W.recovery_program_files,oldW.recovery_program_files)&&same(W.recovery_programs,oldW.recovery_programs)&&same(W.recovery_input,oldW.recovery_input),"all original recovery and retained68 immutable inputs");
  for(const k of ["builder_seconds","tool_seconds","cold_count","processes_each","products_each","output_tree_bytes","complete_report_bytes","process_receipt_bytes","external_source_call_sites","unchanged_object_count","changed_owner_units","original_contract"])need(same(J[k],oldJ[k]),"unchanged exact cold bound "+k);
  need(same(W.source_gate.runtime,I.expected_runtime)&&same(W.source_gate.runtime_counts,I.runtime_counts)&&W.source_gate.complete_core_physical_fact_domain===404,"new complete actual physical source domain and runtime");
  for(const [role,excluded] of [["apply",["read_all","calculate","verify_candidate"]],["controls",["complete_hia_controls"]],["phase",["expected_core_paths","verify_source_value","read_source","main"]],["Q",["source_state","build_specs"]],["runner",["bootstrap","main"]],["syntax",[]],["emit",[]]]){
    const r=D.program_routes.find(x=>x.role===role),a=await get(r.before),b=await get(r.after);
    for(const m of a.matchAll(/^def (\w+)\(/gm))if(!excluded.includes(m[1]))need(section(a,m[1])===section(b,m[1]),"whole protected Python function "+role+"."+m[1]);
  }
  const apply=await get(I.programs.apply),controls=await get(I.programs.controls),phase=await get(W.programs.source_phase);
  need(apply.includes("reachability_projection = controls.repair_provenance(")&&apply.includes('complete_reachability_projection=ancestry["complete_reachability_projection"]'),"repair lineage runs on actual final source and is retained in full report");
  need(controls.includes("reachability = reachability_controls(A, packet, parsed_after, old_packet, delta, signatures)")&&controls.includes('need(len(observed) == 19 and len(rejected) == 2'),"actual SOURCE positive19 negative2 invocation and full population");
  need(phase.includes('len(reachability["complete19_current_graphs"]) == 19')&&phase.includes('len(reachability["complete_two_original_rejections"]) == 2'),"stopped phase requires actual added SOURCE observations");
  const wf=await get(D.workflow),marker="          sparse-checkout: |\n",at=wf.indexOf(marker)+marker.length,end=wf.indexOf("      - name: Check out fixed versioned",at);
  const checkout=wf.slice(at,end).trimEnd().split("\n").map(x=>x.trim().slice(1));
  need(same(checkout,D.checkout)&&same(checkout,[...W.files.map(x=>x.path),D.workflow_input.path,D.workflow.path].sort())&&checkout.length===172,"all172 exact current checkout files");
  need(wf.split(D.workflow_input.sha256).length-1===3&&wf.split(W.programs.syntax_preflight.sha256).length-1===1,"all workflow full input and pre-import syntax hashes");
  need(wf.includes("    branches: [hia/continuation-20261215]")&&wf.includes("  workflow_dispatch:")&&wf.includes("    runs-on: ubuntu-24.04")&&wf.includes("    timeout-minutes: 110")&&wf.includes("        timeout-minutes: 100"),"unchanged explicit push branch x86 job and stage envelope");
  const B=JSON.parse(await get(D.actual_failure_evidence[0])),last=B.processes.at(-1);
  await many(D.actual_failure_evidence.slice(1));
  need(B.processes.length===52&&B.processes.slice(0,51).every(p=>p.exit_code===0)&&last.name==="public_backward_inputs_v1"&&last.exit_code===2&&last.input_bytes===68159&&last.input_sha256===D.original_failed_module.sha256,"complete actual original compiler refusal preserved after51 successful units");
  need(last.stdout_bytes===0&&last.stderr_bytes===0&&last.stdout_EOF===true&&last.stderr_EOF===true,"actual compiler streams both genuinely empty; no missing stream reconstructed");
  const peer=JSON.parse(await get(D.peer));await get(D.peer_checker);
  need(peer.conclusion.no_blocker_found_within_scope===true&&peer.conclusion.actual_compilation_status.includes("PENDING"),"independent static peer scope retained without native transfer");
  return {schema:"heptatorch.public-backward-inputs.reachable-blocks.hosted-review.v1",
    status:"PASS_COMPLETE_HOSTED_SOURCE_AND_COLD_INTERFACE_REVIEW_ONLY",
    complete_checks:checks,check_count:checks.length,complete_whole_inputs:facts,
    whole_input_count:facts.length,whole_input_bytes:facts.reduce((n,x)=>n+x.bytes,0),
    original_graphs:originalGraphs,candidate_graphs:candidateGraphs,
    original_runtime:D.aggregate.original,candidate_runtime:I.expected_runtime,runtime_counts:I.runtime_counts,
    source_units:53,external_call_sites:22396,core_dependencies:149,cold_dependencies:154,workflow_dependencies:170,
    current_checkout_count:172,retained_checkout_count:68,old_actual_failure_retained:true,
    actual_CPython:false,actual_HIA_compilation:false,actual_HIA_execution:false,actual_Torch:false,
    native_numeric_qualification:false,full_PyTorch_qualification:false};
}
return reviewReachableInputs53;
