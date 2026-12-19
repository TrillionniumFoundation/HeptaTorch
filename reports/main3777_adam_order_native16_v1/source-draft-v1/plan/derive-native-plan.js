function buildAdamSuccessorNativePlan(input,U){
  const rows=[];function need(ok,label){rows.push({label,pass:!!ok});if(!ok)throw Error(label)}
  const id=U.identity,clone=v=>JSON.parse(JSON.stringify(v));
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  function sorted(v){return Array.isArray(v)?v.map(sorted):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,sorted(v[k])])):v}
  const semantic=(a,b)=>same(sorted(a),sorted(b)),pretty=v=>JSON.stringify(sorted(v),null,2)+"\n";
  const parent=JSON.parse(input.complete_parent_plan),contract=JSON.parse(input.complete_source_contract),literal=JSON.parse(input.complete_literal_manifest);
  need(id(input.complete_parent_plan).bytes===1093944&&id(input.complete_parent_plan).sha256==="abb89dffc7bfcbdb64a444b1b93706b8a133ad9ab7b31ed1f82f5b9a7bf88888","whole immutable original3777 plan");
  need(JSON.stringify(parent)+"\n"===input.complete_parent_plan,"whole original plan serializer is invertible");
  need(contract.source.bytes===12195074&&contract.source.sha256==="c55d5622e9b5c7ff249b8f254175187d34876fec56748a888859d60cc11e2d53","exact successor source");
  need(semantic(parent.source,contract.parent_source)&&parent.complete_function_count===3777&&parent.units_planned===63,"exact parent and63 complete units");
  need(semantic(id(input.complete_literal_manifest),{bytes:contract.complete_expected_manifest.bytes,sha256:contract.complete_expected_manifest.sha256}),"whole independently published successor literal manifest");
  need(semantic(id(input.complete_old_unit38),contract.original_unit_group38.source)&&semantic(id(input.complete_new_unit38),contract.current_unit_group38.source),"both entire old/new group38 units");
  need(semantic(parent.unit_roster[39],contract.original_unit_group38),"all original unit38 cost, ABI and definition-order fields");
  let unit=input.complete_old_unit38,unitEdits=[];
  for(const name of contract.changed_functions){
    const before=input.complete_patch_files["original/"+name+".hepta"],after=input.complete_patch_files["changed/"+name+".hepta"];
    need(typeof before==="string"&&typeof after==="string"&&unit.split(before).length===2,"whole unique original body "+name);
    const at=unit.indexOf(before),oldid=id(unit);unit=unit.slice(0,at)+after+unit.slice(at+before.length);
    unitEdits.push({name,at,before,after,before_source:oldid,after_source:id(unit)});
  }
  need(unit===input.complete_new_unit38,"complete two-body unit construction");
  let global=unit,coordinate=unit;
  for(const e of [...unitEdits].reverse()){need(global.split(e.after).length===2&&coordinate.slice(e.at,e.at+e.after.length)===e.after,"complete unit inverse context "+e.name);global=global.replace(e.after,e.before);coordinate=coordinate.slice(0,e.at)+e.before+coordinate.slice(e.at+e.after.length);}
  need(global===coordinate&&global===input.complete_old_unit38,"complete global and coordinate unit inverses");
  const changed=contract.current_unit_group38,previous=contract.original_unit_group38;
  need(changed.name===previous.name&&changed.path===previous.path&&changed.source.bytes-previous.source.bytes===168,"one fixed path and168 source bytes");
  for(const key of Object.keys(previous))if(!["source","instructions"].includes(key))need(semantic(changed[key],previous[key]),"unchanged unit38 field "+key);
  need(changed.instructions===previous.instructions+2&&changed.instructions===3090,"two extra typed scalar instructions");
  need(changed.functions===65&&changed.blocks===702&&changed.signatures===203,"complete original group38 bounds");
  for(const name of ["negf","addf","subf"])need(name in previous.imports&&semantic(previous.imports[name],changed.imports[name]),"all original imported scalar ABI retained "+name);
  const definitions=[...input.complete_new_unit38.matchAll(/^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([^\n]*\)\n/gm)].map(m=>m[1]);
  const calls=raw=>[...raw.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(m=>m[1]);
  const local=new Set(definitions),oldCalls=calls(input.complete_old_unit38),newCalls=calls(input.complete_new_unit38);
  need(same(definitions,changed.complete_defined_function_order)&&oldCalls.length===944&&newCalls.length===946,"all65 definitions and946 source calls");
  need(newCalls.filter(x=>!local.has(x)).length===890&&oldCalls.filter(x=>!local.has(x)).length===888,"all source cross-module calls in changed unit");
  const p=clone(parent),changes=[];
  function set(path,value){let o=p;for(const key of path.slice(0,-1))o=o[key];const key=path.at(-1),had=Object.hasOwn(o,key);changes.push({path,before_present:had,before:had?clone(o[key]):null,after:clone(value)});o[key]=clone(value)}
  set(["source"],contract.source);
  set(["status"],"PASS_FIXED_PARENT_GROUPS_TWO_BODY_SUCCESSOR_SOURCE_ONLY");
  set(["manifest"],literal);set(["manifest_raw"],pretty(literal));set(["manifest_identity"],id(pretty(literal)));
  set(["unit_roster",39],changed);
  set(["unit_storage_receipts",39],{...parent.unit_storage_receipts[39],blob:input.new_unit38_blob,bytes:changed.source.bytes,sha256:changed.source.sha256});
  set(["total_call_sites"],42252);set(["predicted_external_call_sites"],38028);set(["profile"],literal.name);
  set(["source_call_prediction","all_calls"],42252);set(["source_call_prediction","external_calls"],38028);
  set(["source_call_prediction","per_unit",39],{...parent.source_call_prediction.per_unit[39],source:changed.source,call_sites:946,external_call_sites:890});
  set(["complete_grouping","schema"],"heptatorch.main3777-adam-order.fixed-parent63-source-plan.v1");
  set(["complete_grouping","source"],contract.source);set(["complete_grouping","profile"],literal.name);
  set(["complete_grouping","complete_config","source"],contract.source);set(["complete_grouping","complete_config","profile"],literal.name);
  set(["complete_grouping","complete_facts_identity"],{bytes:contract.complete_expected_facts.bytes,sha256:contract.complete_expected_facts.sha256});
  set(["complete_grouping","complete_original_fact_file"],{blob:contract.complete_expected_facts.blob,bytes:contract.complete_expected_facts.bytes,sha256:contract.complete_expected_facts.sha256});
  set(["complete_grouping","source_call_prediction","all_calls"],42252);set(["complete_grouping","source_call_prediction","external_calls"],38028);
  set(["complete_grouping","original_source_publication"],input.source_publication);
  set(["complete_grouping","all_original_body_pins_and_ABIs_preserved"],false);
  set(["complete_grouping","successor_derivation"],{parent_complete_plan:id(input.complete_parent_plan),parent_complete_grouping:parent.complete_plan_identity,whole_balanced_result_is_parent_mapping_evidence_only:true,original_failed_candidates_remain_historical:true,new_optimizer_search_executed:false,whole_parent_groups_and_order_preserved:true,changed_function_names:contract.changed_functions,unchanged_core_bodies:3775,all3777_ABIs_preserved:true,changed_unit:changed.name,unchanged_units:62,complete_original_config_limits_unchanged:true});
  set(["complete_plan_identity"],id(pretty(p.complete_grouping)));
  set(["native_linker_requirement"],{...parent.native_linker_requirement,contract:input.qualified_linker_contract,candidate_source:input.qualified_linker_source,native_gate_publication:input.qualified_linker_gate_head,native_gate_run:input.qualified_linker_gate_run,actual_binary_identity:null,qualification:"HOLD",qualified_historical_linker_binary:input.qualified_linker_binary,qualified_linker_history_is_not_new_runtime_qualification:true});
  set(["successor_source_derivation"],{schema:"heptatorch.main3777-adam-order.native-plan-derivation.v1",parent_plan:id(input.complete_parent_plan),parent_source:parent.source,source:contract.source,source_contract:id(input.complete_source_contract),literal_manifest:id(input.complete_literal_manifest),native_manifest_serialization:"json.dumps(sort_keys=True,indent=2)+LF",literal_manifest_value_equal:true,manifest_byte_equality_claimed:false,changed_unit_count:1,unchanged_unit_count:62,unit_global_inverse:true,unit_coordinate_inverse:true,full_source_composition_requires_original_ancestor_and_original_patch_controls:true,all_source_inputs_fixed:true,Python_executed:false,native_executed:false,Torch_executed:false});
  need(p.source_call_prediction.per_unit.reduce((s,r)=>s+r.call_sites,0)===42252&&p.source_call_prediction.per_unit.reduce((s,r)=>s+r.external_call_sites,0)===38028,"whole63-unit all/source-cross-call totals");
  need(semantic(p.complete_grouping.complete_groups,parent.complete_grouping.complete_groups)&&semantic(p.module_dependencies,parent.module_dependencies)&&semantic(p.whole_original_topological_function_order,parent.whole_original_topological_function_order),"complete grouping and both dependency orders unchanged");
  for(let i=0;i<63;i++)if(i!==39)need(semantic(p.unit_roster[i],parent.unit_roster[i])&&semantic(p.unit_storage_receipts[i],parent.unit_storage_receipts[i]),"all complete unchanged unit"+i);
  need(p.source_call_prediction.external_calls>=32768&&p.source_call_prediction.original_global_prediction_accepted===false,"original strict global prediction failure retained");
  const planRaw=JSON.stringify(p)+"\n";
  let inverse=clone(p);for(const e of [...changes].reverse()){let o=inverse;for(const k of e.path.slice(0,-1))o=o[k];const k=e.path.at(-1);need(semantic(o[k],e.after),"full structured inverse "+e.path.join("/"));if(e.before_present)o[k]=clone(e.before);else delete o[k];}
  need(JSON.stringify(inverse)+"\n"===input.complete_parent_plan,"whole exact parent plan text recovered");
  let partition=input.complete_parent_partition,edits=[];
  function edit(before,after,label){need(before&&after&&partition.split(before).length===2,"unique Python partition edit "+label);const at=partition.indexOf(before),old=id(partition);partition=partition.slice(0,at)+after+partition.slice(at+before.length);edits.push({label,at,before,after,before_source:old,after_source:id(partition)});}
  edit('"""Reproduce the fixed main3777 63-unit source plan; streamed native qualification remains separate."""','"""Reproduce the fixed two-body Adam successor with all original63 groups and source/native budgets."""',"description");
  edit('len(PLAN_RAW) == 1093944 and build.sha(PLAN_RAW) == "abb89dffc7bfcbdb64a444b1b93706b8a133ad9ab7b31ed1f82f5b9a7bf88888"','len(PLAN_RAW) == '+id(planRaw).bytes+' and build.sha(PLAN_RAW) == "'+id(planRaw).sha256+'"',"whole derived plan pin");
  edit('PLAN["source"] == {"bytes":12194906,"sha256":"038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42"}','PLAN["source"] == '+JSON.stringify(contract.source),"exact successor source");
  edit('total_definitions == 3805 and total_calls == 42250\n                  and external_calls == 38026','total_definitions == 3805 and total_calls == 42252\n                  and external_calls == 38028',"complete source call counts");
  let backward=partition,position=partition;for(const e of [...edits].reverse()){need(backward.split(e.after).length===2&&position.slice(e.at,e.at+e.after.length)===e.after,"Python two inverse contexts "+e.label);backward=backward.replace(e.after,e.before);position=position.slice(0,e.at)+e.before+position.slice(e.at+e.after.length);}
  need(backward===position&&backward===input.complete_parent_partition,"whole original Python partition both inverses");
  need(partition.slice(partition.indexOf("def partition("),partition.indexOf("def main():"))===input.complete_parent_partition.slice(input.complete_parent_partition.indexOf("def partition("),input.complete_parent_partition.indexOf("def main():")),"entire whole-function grouping/emission algorithm unchanged");
  return {complete_files:{"complete-plan.json":planRaw,"partition.py":partition,"build_portable.py":input.complete_parent_builder},
    complete_structured_plan_edits:changes,complete_partition_edits:edits,complete_unit_edits:unitEdits,
    report:{schema:"heptatorch.main3777-adam-order.native-plan-source-review.v1",status:"PASS_SOURCE_DRAFT_ONLY",checks:rows.length,complete_checks:rows,source:contract.source,plan:id(planRaw),partition:id(partition),builder:id(input.complete_parent_builder),units:63,unchanged_units:62,changed_group:38,calls:42252,external_calls:38028,old_global_prediction_accepted:false,whole_parent_plan_inverse:true,whole_partition_two_inverses:true,whole_unit_two_inverses:true,grouping_algorithm_unchanged:true,original_limits:parent.unchanged_original_builder_limits,original_packing:parent.unchanged_original_packing_limits,new_native_identity:null,native_executed:false,Torch_executed:false,Python_executed:false,qualification:"HOLD"}};
}