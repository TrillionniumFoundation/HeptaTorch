function reviewAdam16FactsSerializationFailure(input,U,parseJSON) {
"use strict";
let count=0;const rows=[];
const need=(ok,label,data)=>{count++;if(!ok)throw Error(label);rows.push({ordinal:count,label,data:data===undefined?null:data});};
function sorted(v){if(Array.isArray(v))return v.map(sorted);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,sorted(v[k])]));return v;}
const canon=v=>JSON.stringify(sorted(v));
const eq=(a,b,label)=>need(canon(a)===canon(b),label);
const pin=(raw,p,label)=>eq(U.identity(raw),{bytes:p.bytes,sha256:p.sha256},label);
const cap=input.patch_capsule,files=cap.complete_result.complete_files,old=cap.complete_input.complete_original_files;
const N="tools/current_runtime/main3777_adam_order_native_v1",A="tests/main3777_adam_order_public16_v1",W=".github/workflows/hia-main3777-adam-order-native16.yml";
const C=JSON.parse(old[N+"/contract.json"]),newC=JSON.parse(files[N+"/contract.json"]),D=JSON.parse(old[A+"/contract.json"]),newD=JSON.parse(files[A+"/contract.json"]);
const factsParsed=parseJSON(input.facts_raw),facts=factsParsed.value,plan=JSON.parse(input.plan_raw),reportRows=new Map(input.actual_files.map(r=>[r.path,r]));
function report(path){const r=reportRows.get(path);need(r&&typeof r.raw==="string","complete received actual report "+path);pin(r.raw,r.identity,"whole actual report identity "+path);return parseJSON(r.raw).value;}
pin(input.facts_raw,C.repository_inputs[C.facts_path],"frozen whole original facts");
pin(input.plan_raw,C.repository_inputs[C.source_plan_path],"whole fixed native plan");
pin(input.producer_raw,cap.complete_original_producer,"whole original producer");
pin(input.builder_raw,cap.complete_original_builder,"whole original json_bytes builder");
need(input.builder_raw.includes('def json_bytes(value):\n    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\\n").encode()'),"exact original sorted JSON serializer");
need(input.producer_raw.includes("need(rebuilt == facts and support == old_facts[\"support\"] and len(core) == 3777"),"producer requires entire actual rebuilt facts equal frozen dictionary");
need(input.producer_raw.includes("complete_frozen_facts=identity(facts_raw), complete_rebuilt_facts=identity(builder.json_bytes(rebuilt))"),"producer distinguishes raw-file versus rebuilt canonical identities");
need(factsParsed.stats.complete_parse&&factsParsed.stats.duplicate_keys_rejected&&factsParsed.stats.exact_unsafe_integer_tokens===0&&factsParsed.stats.exact_nonfinite_number_tokens===0,"whole strict fact JSON and exact integer scope");
let objects=0,arrays=0,strings=0,numbers=0,booleans=0,nulls=0,changedKeyOrders=0,leaves=0;
const atom=(ok,label)=>{if(!ok)throw Error(label);};
function audit(v){if(v===null){nulls++;leaves++;return;}if(Array.isArray(v)){arrays++;v.forEach(audit);return;}if(typeof v==="object"){objects++;const ks=Object.keys(v);if(JSON.stringify(ks)!==JSON.stringify([...ks].sort()))changedKeyOrders++;ks.forEach(k=>{atom(!/[^\x00-\x7f]/.test(k),"ASCII fact key");audit(v[k]);});return;}if(typeof v==="string"){strings++;atom(!/[^\x00-\x7f]/.test(v),"ASCII fact string");}else if(typeof v==="number"){numbers++;atom(Number.isSafeInteger(v),"safe exact fact integer");}else {booleans++;atom(typeof v==="boolean","strict primitive fact type");}leaves++;}
audit(facts);
need(objects>0&&strings>0&&numbers>0,"all complete fact keys/strings ASCII and numeric atoms exact safe integers",{objects,arrays,strings,numbers,booleans,nulls,leaves,changedKeyOrders});
const canonicalRaw=JSON.stringify(sorted(facts),null,2)+"\n",canonicalIdentity=U.identity(canonicalRaw),frozenIdentity=U.identity(input.facts_raw);
need(canonicalRaw!==input.facts_raw&&canonicalIdentity.bytes===frozenIdentity.bytes&&canonicalIdentity.sha256!==frozenIdentity.sha256,"real raw versus canonical serialization difference");
eq(parseJSON(canonicalRaw).value,facts,"every complete decoded fact value and array order preserved");
const literal=report("admission/literal/source/source-admission.json");
eq(literal.complete_frozen_facts,frozenIdentity,"actual raw frozen facts identity");
eq(plan.complete_grouping.complete_facts_identity,frozenIdentity,"original plan names raw frozen facts identity");
eq(literal.complete_rebuilt_facts,canonicalIdentity,"entire original canonical serialization exactly reproduces actual reported identity");
const originalClauses=[
["schema",literal.schema,"heptatorch.main3777-adam-order.complete-source-admission.v1"],
["status",literal.status,"PASS_COMPLETE_MAIN3777_ADAM_ORDER_SOURCE_ADMISSION_ONLY"],
["source",literal.source,C.candidate],["parent_source",literal.parent_source,C.parent_source],
["functions",literal.functions,3777],["blocks",literal.blocks,40065],["instructions",literal.instructions,171458],
["source_contract",literal.source_contract,C.repository_inputs[C.source_composition_contract_path]],
["source_index",literal.source_index,C.repository_inputs[C.source_index_path]],
["complete_original_plan",literal.complete_original_plan,C.repository_inputs[C.ancestor_plan_path]],
["complete_frozen_facts",literal.complete_frozen_facts,C.repository_inputs[C.facts_path]],
["complete_rebuilt_facts",literal.complete_rebuilt_facts,plan.complete_grouping.complete_facts_identity]
].map(([field,actual,expected])=>({field,actual,expected,equal:canon(actual)===canon(expected)}));
eq(originalClauses.filter(x=>!x.equal).map(x=>x.field),["complete_rebuilt_facts"],"exactly one failing actual compound-clause operand");
const edited=cap.complete_result.complete_source_edits;need(edited.length===2,"only two current-bind edits");
let source=old[N+"/source.py"];for(const e of edited){pin(source,e.before_source,"whole source before exact repair");need(source.slice(e.at,e.at+e.before.length)===e.before,"exact repair source coordinate");source=source.slice(0,e.at)+e.after+source.slice(e.at+e.before.length);pin(source,e.after_source,"whole source after exact repair");}
need(source===files[N+"/source.py"],"entire corrected source reconstructed");
for(const e of [...edited].reverse()){need(source.slice(e.at,e.at+e.after.length)===e.after,"exact source inverse coordinate");source=source.slice(0,e.at)+e.before+source.slice(e.at+e.after.length);}need(source===old[N+"/source.py"],"entire old consumer preserved");
function defs(raw){const m=[...raw.matchAll(/^def ([A-Za-z_]\w*)\(/gm)],out={};for(let i=0;i<m.length;i++){let end=i+1<m.length?m[i+1].index:raw.indexOf('\nif __name__ ==',m[i].index);if(end<0)end=raw.length;out[m[i][1]]=raw.slice(m[i].index,end);}return out;}
const beforeDefs=defs(old[N+"/source.py"]),afterDefs=defs(files[N+"/source.py"]);eq(Object.keys(afterDefs),Object.keys(beforeDefs),"all original Python definition names unchanged");for(const name of Object.keys(beforeDefs))if(name!=="bind")need(beforeDefs[name]===afterDefs[name],"entire unchanged consumer function "+name);
const restoredC=JSON.parse(JSON.stringify(newC));restoredC.local_inputs["source.py"]=C.local_inputs["source.py"];eq(restoredC,C,"native contract only source pin");
const restoredD=JSON.parse(JSON.stringify(newD));restoredD.native_contract=D.native_contract;restoredD.native_producer_files[N+"/source.py"]=D.native_producer_files[N+"/source.py"];restoredD.native_producer_files[N+"/contract.json"]=D.native_producer_files[N+"/contract.json"];eq(restoredD,D,"application contract only three producer pins");
const generator=new Function("return ("+cap.complete_generator+");")();const generated=generator(cap.complete_input,U);eq(generated,cap.complete_result,"entire four-file generator output and ledger replay");
for(const x of ["original_ancestor_prepare_executed","original_patch_checker_executed","all3775_unmodified_bodies_equal","all3777_ABIs_unchanged","published_literal_parts_equal","complete_original_body_facts_equal","original_block_checker_executed","original_ssa_slot_checker_executed","original_call_DAG_and_arity_checked","all63_original_source_checks_executed","all_inputs_unchanged","Python_executed"])need(literal[x]===true,"later exported original source predicate "+x);
eq([literal.actual_original_patch_controls,literal.unchanged_complete_unit_count,literal.original_ssa_slot_limit],[4,62,2047],"later original actual controls and limits");
eq(literal.exact_external_interfaces,C.exact_external_interfaces,"whole original external ABI dictionary");
eq(literal.original_builder_limits,C.source_partition_limits,"whole original source builder limits");
eq(literal.original_packing_limits,C.source_packing_limits,"whole original source packing limits");
eq(Object.keys(literal.complete_core_highest_ssa_slots).sort(),[...plan.whole_original_topological_function_order].sort(),"all3777 complete SSA row names");
for(const [name,v]of Object.entries(literal.complete_core_highest_ssa_slots))need(Number.isSafeInteger(v)&&v>=0&&v<=2047,"actual per-body SSA bound "+name);
for(const u of plan.unit_roster.filter(r=>["rng03","owners"].includes(r.name))){eq(Object.keys(literal.complete_support_highest_ssa_slots[u.name]).sort(),[...u.complete_defined_function_order].sort(),"full support definition names "+u.name);eq(literal.complete_support_import_ABIs[u.name],u.imports,"full support imported ABI "+u.name);for(const v of Object.values(literal.complete_support_highest_ssa_slots[u.name]))need(Number.isSafeInteger(v)&&v>=0&&v<=2047,"actual support SSA bound");}
eq(literal.Owner_source,C.Owner_source,"actual unchanged Owner");eq(literal.RNG_source,C.RNG_source,"actual unchanged RNG");
eq([literal.independent_support_definitions,literal.unique_global_exports,literal.complete_source_call_sites,literal.predicted_external_source_call_sites],[28,3788,42252,38028],"all current exported source counts");
need(literal.old_global_prediction_accepted===false&&literal.actual_new_native_image===null&&literal.qualification==="HOLD","no old-global or native qualification transfer");
for(const key of ["actual_ELF_relocation_rows_received","HIA_VM_executed","compiler_executed","linker_executed","native_executed","Torch_executed","runtime_qualified"])need(literal[key]===false,"unchanged actual source-only boundary "+key);
const lp=report("admission/literal/source/partition.json"),fp=report("admission/frozen63/partition.json"),ip=report("admission/independent-source/build.json");
eq(lp.complete_unit_roster,plan.unit_roster,"all complete actual literal unit/ABI records equal plan");
eq([lp.status,lp.unchanged_unit_count,lp.changed_unit_count,lp.complete_source_call_sites,lp.predicted_external_source_call_sites],["SOURCE_CHECKED_NATIVE_NOT_RUN",62,1,42252,38028],"entire original actual partition facts");
need(lp.all_frozen_unit_identities_and_ABIs_reparsed===true&&lp.original_fixed_groups_unchanged===true&&lp.actual_native_image===null,"actual producer partition source-only checks");
const fields=["functions","blocks","instructions","units_planned","complete_core_bodies_matched","global_exports","module_dependencies","source_sha256"];
for(const k of fields){eq(lp[k],fp[k],"literal/independent partition complete field "+k);eq(ip[k],fp[k],"original build/partition complete field "+k);}
eq(ip.limits,C.source_partition_limits,"independent original limits");
eq([ip.profile,ip.compiler_sha256,ip.linker_sha256],[C.partition_name,C.source_checker_tools.compiler_sha256,C.source_checker_tools.linker_sha256],"exact original check-only tools/profile");
need(ip.status==="SOURCE_CHECKED_NATIVE_NOT_RUN"&&ip.processes.length===0&&ip.units.length===0&&ip.all_inputs_unchanged===true&&ip.result_executable_executed===false&&ip.torch_executed===false,"complete source-only builder has zero native executions");
const processes=report("admission/source-processes.json");eq(processes.map(x=>x.phase),["ancestor-source","focused-patch","literal-compose","frozen-partition","independent-source"],"five actual source subprocesses");
for(const p of processes){const r=p.receipt,base="admission/processes/"+p.phase+"/",stored=report(base+"runner.json");eq(stored,r,"whole actual original receipt "+p.phase);need(r.started===true&&r.exit_code===0&&r.stdout_EOF===true&&r.stderr_EOF===true&&!r.timed_out&&r.forced_cleanup===false&&r.cleanup_errors.length===0&&r.running_descendants_after_cleanup.length===0&&!r.execution_error&&r.timeout_seconds===1800,"full successful original source process "+p.phase);for(const leaf of["stdout","stderr"])pin(reportRows.get(base+"runner."+leaf).raw,{bytes:r[leaf+"_bytes"],sha256:r[leaf+"_sha256"]},"complete actual source stream "+p.phase+"/"+leaf);need(r.stderr_bytes===0,"actual empty source stderr "+p.phase);}
const registry=report("run.json"),failed=report("admission/result.json");eq(registry.phases.map(x=>[x.phase,x.status]),[["source","FAIL"],["custody","PASS"]],"original failed source and successful custody retained");
need(failed.status.startsWith("FAIL_")&&failed.execution_error.message==="complete current literal admission and every original body/ABI/call fact","original failure remains exactly preserved");
return {schema:"heptatorch.adam16.actual-facts-serialization-diagnosis.v1",status:"PASS_COMPLETE_FAILED_SOURCE_DIAGNOSIS_AND_EXACT_REPAIR_SOURCE",checks:count,complete_checks:rows,original_run:50473945585,original_head:input.original_head,original_compound_predicate:originalClauses,whole_frozen_facts:frozenIdentity,whole_original_canonical_facts:canonicalIdentity,complete_fact_parse_stats:factsParsed.stats,fact_value_population:{objects,arrays,strings,numbers,booleans,nulls,leaves,changedKeyOrders},all_fact_values_and_array_order_preserved:true,complete_four_source_files:Object.fromEntries(Object.entries(files).map(([p,s])=>[p,U.identity(s)])),whole_consumer_definition_count:Object.keys(beforeDefs).length,only_changed_consumer_definition:"bind",whole_original_source_inverse:true,all_original_native_budget_and_application_case_files_unchanged:true,actual_failed_status_preserved:true,actual_Python_native_or_Torch_rerun:false,remaining_boundary:"The complete exported source/report predicates were checked. The actual aggregate, module binaries, full archive ZIP and on-disk future check_partition reads were not received or reexecuted; the new full workflow must still run.",qualification:"HOLD_PENDING_ACTUAL_REPAIRED_RUN"};
}