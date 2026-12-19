function reviewRetainedInt643439FrozenPlan(packet,readRaw,readbacks,identity,composition){
 "use strict";let checks=0;const labels=[],need=(v,m)=>{checks++;if(!v)throw Error("root retained Int64 plan: "+m);labels.push(m);};
 const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
 const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const prep=packet.complete_replay_preparation,sp=prep.complete_source_preparation;
 const get=p=>{const raw=readRaw(p.blob);need(typeof raw==="string"&&same(identity(raw),{bytes:p.bytes,sha256:p.sha256}),"complete fixed input "+p.blob);return raw;};
 const planRaw=get(packet.actual_plan),plan=JSON.parse(planRaw),old=JSON.parse(get(prep.original_plan));
 need(composition.status==="PASS"&&composition.actual_replayed_checks===8405&&same(composition.whole_source,plan.source),"actual root whole3439 composition precedes plan review");
 const generated=new Function("return ("+prep.complete_plan_generator_deriver+");")()(prep.complete_plan_generator_derivation.complete_original,identity,prep.complete_plan_derivation_stages);
 need(same(generated,prep.complete_plan_generator_derivation)&&generated.edits.length===15,"entire15-edit generator derivation both inverses");
 need(packet.complete_small_files.find(x=>x.path.endsWith("/plan.js")).content===generated.complete_current+"\n"||packet.complete_small_files.find(x=>x.path.endsWith("/plan.js")).content===generated.complete_current,"entire published plan generator");
 need(plan.complete_function_count===3439&&plan.units_planned===62&&plan.total_native_defined_functions===3467&&plan.global_exports===3450&&plan.complete_import_declarations_checked===3830,"entire3439 source and62 native-unit population");
 need(same(plan.unchanged_original_builder_limits,old.unchanged_original_builder_limits)&&same(plan.dependency_constrained_regrouping.unchanged_group_thresholds,old.dependency_constrained_regrouping.unchanged_group_thresholds),"all original source builder and packing budgets");
 const a=plan.dependency_constrained_regrouping.assignment,b=old.dependency_constrained_regrouping.assignment;
 need(Object.keys(a).length===3439&&Object.keys(b).length===3439,"complete original and current assignments");
 for(const[n,g]of Object.entries(b))need(a[n]===g,"unchanged core assignment "+n);
 need(same(plan.whole_original_topological_function_order,old.whole_original_topological_function_order)&&plan.prefix===old.prefix,"whole original function ordering and module prefix");
 const seen=new Map(readbacks.map(x=>[x.blob,x])),changed=[],currentUnits=packet.complete_current_unit_roster.units,oldUnits=packet.complete_original_unit_roster.units;
 need(plan.unit_roster.length===62&&old.unit_roster.length===62&&currentUnits.length===62&&oldUnits.length===62,"all four complete unit rosters");
 let totalBytes=0;
 for(let i=0;i<62;i++){const x=plan.unit_roster[i],y=old.unit_roster[i],u=currentUnits[i],v=oldUnits[i],r=seen.get(u.blob);
  need(u.ordinal===i&&v.ordinal===i&&u.name===x.name&&v.name===y.name&&x.name===y.name,"unchanged complete module order "+i);
  need(r&&r.bytes===u.bytes&&r.sha256===u.sha256&&u.bytes===x.source.bytes&&u.sha256===x.source.sha256,"whole root received unit matches plan "+i);
  need(x.source.bytes<=plan.unchanged_original_builder_limits.source_bytes&&x.signatures<=plan.unchanged_original_builder_limits.functions&&x.blocks<=plan.unchanged_original_builder_limits.blocks&&x.instructions<=plan.unchanged_original_builder_limits.instructions,"all source compiler budget limits "+i);
  if(i>0&&i<61)need(x.functions<=65&&x.blocks<=1000&&x.instructions<=3600,"original unchanged core packing thresholds "+i);
  if(!same(x,y))changed.push(i);
  if(i!==14)need(same(x,y)&&u.blob===v.blob&&u.bytes===v.bytes&&u.sha256===v.sha256,"entire unchanged old unit "+i);
  else for(const k of["name","path","functions","signatures","exports","imports","complete_defined_function_order"])need(same(x[k],y[k]),"changed unit retains whole "+k);
  totalBytes+=u.bytes;
 }
 need(same(changed,[14])&&totalBytes===packet.complete_current_unit_roster.total_bytes,"only exact old group13 changed");
 const oldUnit=get(oldUnits[14]),newUnit=get(currentUnits[14]);
 need(oldUnit.split(sp.complete_before).length===2&&newUnit.split(sp.complete_after).length===2,"unique complete argument body in both unit13 sources");
 need(oldUnit.replace(sp.complete_before,sp.complete_after)===newUnit&&newUnit.replace(sp.complete_after,sp.complete_before)===oldUnit,"whole exact unit13 forward and inverse");
 const small=tail=>packet.complete_small_files.find(x=>x.path.endsWith(tail)).content;
 need(small("/owners.hepta")===sp.complete_Owner_source&&small("/rng03.hepta")===prep.complete_rng&&small("/build_portable.py")===prep.complete_original_builder,"entire Owner RNG and builder bytes unchanged");
 const d=packet.complete_partition_derivation;let f=prep.complete_original_partitioner;
 need(same(identity(f),d.original)&&d.edits.length===6,"exact original whole partitioner and6 edits");
 for(const e of d.edits){need(same(identity(f),e.before_source)&&f.split(e.before).length===2&&f.slice(e.at,e.at+e.before.length)===e.before,"exact partitioner forward coordinate");f=f.slice(0,e.at)+e.after+f.slice(e.at+e.before.length);need(same(identity(f),e.after_source),"exact partitioner complete intermediate");}
 need(f===small("/partition_portable.py")&&same(identity(f),d.current),"entire published current partitioner");
 let global=f,coordinate=f;
 for(const e of d.edits.slice().reverse()){need(global.split(e.after).length===2&&coordinate.slice(e.at,e.at+e.after.length)===e.after,"exact unique partitioner inverse");global=global.replace(e.after,e.before);coordinate=coordinate.slice(0,e.at)+e.before+coordinate.slice(e.at+e.after.length);}
 need(global===prep.complete_original_partitioner&&coordinate===global,"both whole partitioner inverses");
 const report=packet.complete_actual_partition_report;
 need(report.check_count===212265&&report.all62_original_units_reproduced===true&&report.all62_current_units_emitted_and_reparsed===true&&report.all3438_other_parent_bodies_preserved===true&&report.all3439_parent_ABIs_and_assignments_preserved===true,"recorded actual complete emission/reparse scope");
 need(report.source_call_sites===38701&&report.predicted_external_source_call_sites===32129&&report.unchanged32768_prediction_margin===639&&report.source_prediction_is_not_actual_ELF===true,"exact source relocation prediction below unchanged limit");
 need(report.complete_import_declarations_checked===3830&&report.Owner_imports===20,"entire unchanged support interface population");
 for(const key of["Python_executed","compiler_executed","linker_executed","native_executed","Torch_executed"])need(report[key]===false,"no source qualification promotion "+key);
 need(plan.native_executed===false&&plan.Torch_executed===false&&plan.actual_ELF_relocation_rows_received===false,"whole plan source-only status");
 return {schema:"heptatorch.retained-int64-3439.root-frozen-plan-review.v1",status:"PASS",checks,complete_check_labels:labels,whole_source:plan.source,whole_plan:identity(planRaw),original_plan:prep.original_plan,all62_complete_units_received:true,complete_native_unit_bytes:totalBytes,unchanged_units:61,changed_unit:currentUnits[14],all3439_group_assignments_unchanged:true,complete_Owner:plan.candidate_Owner_source,generator_derivation_edits:15,partitioner_derivation_edits:6,whole_builder_unchanged:true,author_actual_emission_reparse_checks:212265,root_full_emission_reexecuted:false,root_whole_source_composition_checks:8405,source_prediction:{calls:38701,external_calls:32129,remaining_under32768:639},native_executed:false,Torch_executed:false,qualification:"HOLD"};
}