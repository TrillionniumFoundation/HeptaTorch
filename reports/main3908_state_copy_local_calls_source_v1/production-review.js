function reviewStateCopyLocalCapacity(D,U,T,G,S,Rewrite,JsonEdits) {
 "use strict";
 const checks=[],need=(ok,label)=>{if(!ok)throw Error(label);checks.push({label,passed:true});},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pin=raw=>({blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)}),same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 const R=D.roster,L=D.ledger,core=D.unit_derivation,source=D.source_derivation,C=JSON.parse(D.sources[D.package+"/contract.json"]),lock=JSON.parse(D.sources[D.package+"/source-lock.json"]),PC=JSON.parse(D.parent_sources[D.parent_package+"/contract.json"]),PL=JSON.parse(D.parent_sources[D.parent_package+"/source-lock.json"]);
 need(R.production_files===27&&R.complete_production.length===27&&L.complete_files.length===27,"complete27 production population");
 need(R.baseline===D.parent_publication&&D.parent_publication==="4c5c9eedd21e52b55906c6ba8a701fdfe112e7bf"&&L.source_publication_parent===D.parent_publication,"real immutable parent publication");
 need(R.new_paths_only&&R.parent_29_files_modified===false&&R.native_execution_enabled===false,"separate namespace and no parent or native activation");
 const paths=new Set(),kinds={},textEdits=[],jsonEdits=[],unchanged=[],newPaths=[];
 for(let i=0;i<R.complete_production.length;i++){
  const row=R.complete_production[i],entry=L.complete_files[i],raw=D.sources[row.path],parent=row.complete_parent_source;
  need(!paths.has(row.path)&&row.before===null&&row.mode==="100644","new unique production path "+row.path);paths.add(row.path);
  need(typeof raw==="string"&&same(pin(raw),row.after)&&entry.path===row.path&&same(entry.after,row.after),"whole candidate bytes "+row.path);
  need(eq(parent,entry.parent_source),"complete source provenance "+row.path);
  const e=entry.record;kinds[e.kind]=(kinds[e.kind]||0)+1;
  if(parent){
   const before=D.parent_sources[parent.path];need(typeof before==="string"&&same(pin(before),parent),"whole parent bytes "+parent.path);
   if(e.kind==="complete-unit-derivation"){need(core.before===before&&core.after===raw&&core.whole_inverse===true,"complete unit derivation relationship");continue;}
   if(e.kind==="unchanged-whole-parent-source"){need(e.raw===before&&before===raw&&e.whole_inverse===true,"whole unchanged parent source "+row.path);unchanged.push(row.path);continue;}
   need(e.before===before&&e.after===raw,"full before and after texts "+row.path);
   if(e.kind==="complete-exact-text-edits"){
    let forward=before;const stages=[];
    for(const edit of e.complete_edits){
     const old=forward,positions=[];let at=0;
     while((at=forward.indexOf(edit.before,at))>=0){positions.push(at);at+=edit.before.length;}
     need(eq(positions,edit.positions)&&positions.length===(edit.count??1),"all exact text edit positions "+row.path+"/"+edit.label);
     for(let k=positions.length-1;k>=0;k--)forward=forward.slice(0,positions[k])+edit.after+forward.slice(positions[k]+edit.before.length);
     let reverse=forward;
     for(let k=positions.length-1;k>=0;k--){const q=positions[k]+k*(edit.after.length-edit.before.length);need(reverse.slice(q,q+edit.after.length)===edit.after,"exact text inverse anchor "+row.path+"/"+edit.label+"/"+k);reverse=reverse.slice(0,q)+edit.before+reverse.slice(q+edit.after.length);}
     need(reverse===old&&edit.complete_forward&&edit.complete_reverse,"whole intermediate text inverse "+row.path+"/"+edit.label);stages.push(old);
    }
    need(forward===raw&&e.whole_inverse,"complete text forward "+row.path);textEdits.push({path:row.path,edits:e.complete_edits.length});
   }else if(e.kind==="complete-JSON-field-edits"){
    const generated=JsonEdits(before,raw);need(eq(generated.complete_field_edits,e.complete_field_edits)&&generated.whole_forward&&generated.whole_inverse&&e.explicit_complete_key_order_preserved,"complete field/value/order forward and reverse "+row.path);jsonEdits.push({path:row.path,edits:e.complete_field_edits.length});
   }else need(e.kind==="new-namespace-document"&&e.production_code===false&&row.path.endsWith("/README.md"),"only prose may be a complete document replacement");
  }else{need(e.kind==="new-source"&&e.before===null&&e.after===raw,"complete new production source "+row.path);newPaths.push(row.path);}
 }
 need(R.production_bytes===R.complete_production.reduce((n,r)=>n+r.after.bytes,0)&&R.production_bytes===495550,"all27 complete production byte total");
 const unit=D.sources[D.package+"/unit60.hepta"],before=D.parent_sources[D.parent_package+"/unit60.hepta"],a=S.parse(unit),b=S.parse(before),generated=Rewrite.compose(before);
 need(JSON.stringify(generated,null,2)+"\n"===JSON.stringify(core,null,2)+"\n","whole independent unit generator result");
 need(a.functions===59||a.rows.filter(r=>!r.external).length===59,"59 whole implementation bodies");
 need(a.calls===447&&a.external_calls===139&&a.blocks===462&&a.instructions===1994&&a.rows.length===133,"complete successor unit census");
 need(b.calls-a.calls===-2&&b.external_calls-a.external_calls===211,"two added real calls and211 fewer external sites");
 need(core.call_target_sites===213&&core.external_call_reduction===211&&core.added_real_call_instructions===2,"complete call replacement totals");
 need(core.complete_original_functions.length===57&&C.capacity_successor.changed_existing_function_bodies===49,"all57 original typed bodies accounted");
 for(const name of ["state_copy60200_getw","state_copy60200_getr"]){const br=b.rows.find(r=>r.name===name&&!r.external),ar=a.rows.find(r=>r.name===name&&!r.external);need(S.body(before,br)===S.body(unit,ar),"original reused shim whole body unchanged "+name);}
 const beforeNames=new Set(b.rows.filter(r=>!r.external).map(r=>r.name)),afterNames=new Set(a.rows.filter(r=>!r.external).map(r=>r.name));
 need([...afterNames].filter(n=>!beforeNames.has(n)).join(",")==="state_copy60200_putw,state_copy60200_reply_error","exactly two new local definitions");
 for(const name of beforeNames){const br=b.rows.find(r=>r.name===name&&!r.external),ar=a.rows.find(r=>r.name===name&&!r.external);need(ar&&eq(br.ABI,ar.ABI),"whole original typed ABI preserved "+name);}

 const Gp=source.complete_graph,units=Gp.complete_units;
 need(source.status==="PASS_SOURCE_ONLY"&&source.native_executed===false&&source.performance_measurement===null,"complete source derivation remains SOURCE");
 need(eq(source.candidate_source,C.candidate_source)&&source.candidate_functions===3919&&source.parent_functions===3917&&source.original_functions===3908,"entire aggregate identity and source populations");
 need(units.length===64&&Gp.complete_core_definitions.length===3919&&new Set(Gp.complete_core_definitions.map(r=>r.name)).size===3919,"all64 units and3919 unique definitions");
 need(units.reduce((n,r)=>n+r.calls,0)===43649&&units.reduce((n,r)=>n+r.external_calls,0)===32545&&Gp.all_calls===43649&&Gp.external_calls===32545&&Gp.strict_limit===32768,"whole global call census and strict original limit");
 const u60=units.find(r=>r.name===a.name);need(u60&&eq(u60.identity,a.identity)&&u60.functions===59&&u60.external_calls===139,"new unit included in whole graph");
 need(source.qualification_probe_calls.all_calls===43657&&source.qualification_probe_calls.external_calls===32552&&source.qualification_probe_calls.strict_limit===32768,"unchanged probe population with new exact call census");
 need(source.complete_original_provider_proofs.length===4,"all four actual providers retained");
 for(const p of source.complete_original_provider_proofs){const ar=a.rows.find(r=>r.name===p.forwarder&&!r.external);need(ar&&eq(ar.ABI,p.complete_provider.ABI)&&p.cannot_reenter_changed_unit===true&&p.additional_active_local_frame_upper_bound===1&&!p.provider_module_transitive_dependencies.includes(a.name),"whole target ABI and source stack bound "+p.target);}
 need(source.stack_source_bound.extra_active_local_frames_max===1&&source.stack_source_bound.exact_machine_bytes===null&&source.stack_source_bound.actual_original_stack_inspector_required,"actual stack bytes not inferred");
 for(const field of ["opcode","wire_version","semantics","refusal_statuses","parent_source_directory","parent_plan","parent_manifest","parent_source","parent_source_parts","kernels","router","probe","owners_probe","strict_external_call_limit","packing_limits","original_source_object_stack_limits","native_address_limit","explicit_existing_image16_profile","tools","dependencies","source_provenance","regression_population"])
  need(eq(C[field],PC[field]),"complete original contract field preserved "+field);
 need(C.native_execution_enabled===false&&C.actual_source_qualification===null&&C.actual_native_image===null&&C.native_qualification==="HOLD"&&C.scope.native_not_yet_run&&C.scope.Torch_not_yet_run,"no image or actual qualification inherited");
 need(C.schema==="heptatorch.main3908.state-copy60200.local-forwarders.v1"&&C.state_copy_parent.candidate_source.sha256===PC.candidate_source.sha256&&C.state_copy_parent.candidate_unit.sha256===PC.candidate_unit.sha256,"distinct candidate source and exact whole parent");
 need(eq(C.source_population,{original_core_functions:3908,candidate_core_functions:3919,objects:64,complete_unchanged_units:63,changed_unit:a.name,all_calls:43649,external_calls:32545,qualification_only_all_calls:43657,qualification_only_external_calls:32552}),"exact new contract source census");
 need(C.capacity_successor.limits_relaxed===false&&C.capacity_successor.strict_remaining_core_call_entries===222&&C.capacity_successor.strict_remaining_probe_call_entries===215&&C.capacity_successor.exact_machine_stack_bytes===null,"strict remaining capacity without relaxation or stack inference");
 need(C.packing_limits.functions===65&&C.packing_limits.blocks===1000&&C.packing_limits.instructions===3600&&C.original_source_object_stack_limits.functions===256&&C.original_source_object_stack_limits.instructions===8192,"packing and real compiler bounds unchanged");
 const byPath=new Map(R.complete_production.map(r=>[r.path,r])),lockMap=new Map(lock.complete_inputs.map(r=>[r.path,r])),parentMap=new Map(PL.complete_inputs.map(r=>[r.path,r])),relocations=new Map(R.complete_production.filter(r=>r.complete_parent_source).map(r=>[r.complete_parent_source.path,r]));
 need(lock.complete_inputs.length===117&&lock.files===117&&lockMap.size===117&&PL.complete_inputs.length===112,"whole117-source lock and112 parent inputs");
 for(const row of PL.complete_inputs){const newRow=relocations.get(row.path),path=newRow?newRow.path:row.path,wanted=newRow?newRow.after:row;need(lockMap.has(path)&&same(lockMap.get(path),wanted),"every complete parent lock row or exact successor "+row.path);}
 const expectedExtra=[...newPaths,C.state_copy_parent.contract.path,C.state_copy_parent.unit_source.path];
 need(expectedExtra.length===5,"three new transformer/control sources plus two complete parent inputs");
 for(const path of expectedExtra){const wanted=byPath.get(path)?.after??(path===C.state_copy_parent.contract.path?C.state_copy_parent.contract:C.state_copy_parent.unit_source);need(lockMap.has(path)&&same(lockMap.get(path),wanted),"new complete lock row "+path);}
 for(const [name,p] of Object.entries(C.local_inputs)){need(byPath.has(D.package+"/"+name)&&same(byPath.get(D.package+"/"+name).after,p),"complete local contract/source binding "+name);}
 need(C.required_local_inputs.length===21&&eq(C.required_local_inputs,Object.keys(C.local_inputs)),"all21 declared local source inputs and order");
 for(const [name,p] of Object.entries(C.reference_inputs))need(byPath.has(p.path)&&same(byPath.get(p.path).after,p),"complete actual reference source binding "+name);
 need(same(lock.contract,byPath.get(D.package+"/contract.json").after),"whole lock contract pin");

 const common=D.sources[D.package+"/common.py"],F=D.sources[D.package+"/forward.py"],compose=D.sources[D.package+"/compose.py"],control=D.sources[D.package+"/capacity_controls.py"],build=D.sources[D.package+"/build.py"],check=D.sources[D.package+"/check_source.py"];
 for(const path of R.complete_production.filter(r=>r.path.endsWith(".py")).map(r=>r.path)){
  const raw=D.sources[path];if(raw.includes("_common ="))need(raw.includes('!= "'+pin(common).sha256+'":'),"actual imported common whole SHA "+path);
 }
 for(const text of ["old[\"imports\"] == current[\"imports\"]","len(changes) == 49","sum(totals.values()) == 213","\"getr\": 49, \"getw\": 70, \"putw\": 74, \"reply_error\": 20","calls[0][1] == b\",\".join(names)","raw.endswith(b\"  ret(\" + calls[0][0]","inverse == before","wanted_after[\"functions\"] <= 65","wanted_after[\"instructions\"] <= 3600"])
  need(F.includes(text),"real CPython exact forwarding predicate "+text);
 for(const text of ["changed == parent_unit","changed == expected_unit","B.check_sources(new_manifest, output, inputs.bind)","P.check_global(B, records, C, spec[\"packing_limits\"], 32768)","P.check_inverse(joint, ledger, C)","complete-local-forwarder-unit-derivation.json","complete-local-forwarder-aggregate-derivation.json"])
  need(compose.includes(text),"complete original and new CPython source gate "+text);
 for(const text of ["same-types-wrong-argument-order","same-type-wrong-return-value","readbuf-is-not-mutbuf","excluded-getw-shim-must-still-forward-result","already-transformed-unit-cannot-be-applied-again"])
  need(control.includes(text),"specific real transformer refusal wired "+text);
 need(control.includes("F.rewrite_unit(C, B, source, new)")&&control.includes('caught["type"] == "ValueError"')&&control.includes("reason in caught[\"message\"]")&&control.includes("len(outcomes) == 6"),"actual function positive/five precise refusals; pending CPython");
 for(const text of ["heptatorch.state-copy60200.local-forwarders.actual-source-qualification.v1","relocations == 32552 < 32768","== 32545 < 32768","maximum_path_bytes\"] <= 8384512","required_stack_bytes\"] <= 8388608","reserved_helper_and_startup_bytes\"] == 4096","actual_cold_processes=130","original_production_owners_unchanged=True"])
  need(build.includes(text),"fresh actual build/ELF/stack/Owner requirement "+text);
 need(check.indexOf("ast.parse(raw")<check.indexOf("controls = inputs.module")&&check.includes("capacity_controls = extra.verify(C, inputs, spec)")&&check.includes('C.write(out / "complete-local-forwarder-controls.json", capacity_controls)'),"actual CPython AST before import and full new report output");
 const wf=D.sources[D.workflow],pwf=D.parent_sources[D.parent_workflow];
 const stepNames=s=>[...s.matchAll(/^      - name: (.*)$/gm)].map(m=>m[1]);
 need(eq(stepNames(wf),stepNames(pwf))&&stepNames(wf).length===3,"all three original SOURCE steps and exact order");
 const uses=s=>[...s.matchAll(/^\s+uses: (.*)$/gm)].map(m=>m[1]);
 need(eq(uses(wf),uses(pwf))&&uses(wf).join("\n")==="actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803\nactions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02","immutable checkout/upload actions");
 for(const token of ["contents: read","persist-credentials: false","cancel-in-progress: false","runs-on: ubuntu-24.04","timeout-minutes: 15","python3.12 -I -S -B","timeout=600","if: always()","include-hidden-files: true","retention-days: 30"])
  need(wf.includes(token)&&pwf.includes(token),"original source workflow bound "+token);
 need(wf.includes('expected_lock = "'+pin(D.sources[D.package+"/source-lock.json"]).sha256+'"')&&wf.includes('expected_contract = "'+pin(D.sources[D.package+"/contract.json"]).sha256+'"')&&wf.includes('== lock["files"] == 117'),"all workflow whole-contract/source-lock pins");
 need(!wf.includes("native_gate.py")&&wf.includes('compile(tree, str(path), "exec"')&&wf.includes('script = package / "check_source.py"'),"source workflow does not invoke native; actual Python compile is first");
 need(D.SSA.status==="PASS_SOURCE_ONLY","existing SSA verifier succeeded only as SOURCE");
 need(D.SSA.functions.length===2&&D.SSA.checks.length===56&&D.SSA.CPython_or_native_executed===false,"two complete new forwarder SSA bodies and56 checks");
 return{schema:"heptatorch.state-copy60200.local-forwarders.production-source-review.v1",status:"PASS_SOURCE_ONLY_ACTUAL_PENDING",parent_publication:D.parent_publication,complete_production_roster:pin(JSON.stringify(R,null,2)+"\n"),complete_checks:checks,checks:checks.length,production_files:27,production_bytes:R.production_bytes,complete_record_kinds:kinds,complete_text_edit_counts:textEdits,complete_JSON_field_edit_counts:jsonEdits,complete_unchanged_source_paths:unchanged,complete_new_source_paths:newPaths,complete_unit_before_after:{before:pin(before),after:pin(unit)},complete_source_identity:source.candidate_source,source_counts:{functions:3919,objects:64,all_calls:43649,external_calls:32545,probe_all_calls:43657,probe_external_calls:32552},extra_active_local_stack_frames_upper_bound:1,exact_machine_stack_bytes:null,old_regression_population:C.regression_population,complete_workflow_steps:stepNames(wf),CPython_source_controls:"PENDING_ACTUAL_1_POSITIVE_5_SPECIFIC_REFUSALS",actual_native:false,actual_Torch:false,actual_performance:false,parent29_unchanged:true};
}
