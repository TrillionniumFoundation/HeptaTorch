function reviewMain3777NativeController(input,U) {
"use strict";
const checks=[],need=(ok,label,detail=null)=>{if(!ok)throw Error(label);checks.push({label,detail});};
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const pin=(raw,p,label)=>need(equal(U.identity(raw),{bytes:p.bytes,sha256:p.sha256}),label,p);
const subject=input.subject,context=input.contract_input;
need(subject.schema==="heptatorch.main3777.streamed-linker-native-complete-controller-preparation.v1","complete fixed subject schema");
need(subject.Python_executed===false&&subject.HIA_VM_executed===false&&subject.native_executed===false
 &&subject.Torch_executed===false&&subject.qualified_native_identity===null&&subject.recorded_builder===null
 &&subject.workflow_generated===false&&subject.qualification==="HOLD","preparation has no invented execution or native qualification");
const files={};
for(const row of subject.complete_files){
 need(!files[row.path]&&typeof row.content==="string","unique complete production path",row.path);
 pin(row.content,row,"complete production bytes "+row.path);
 files[row.path]=row.content;
}
need(Object.keys(files).length===12&&subject.complete_production_roster.length===12,"exact twelve production files");
for(const row of subject.complete_production_roster)pin(files[row.path],row,"immutable full readback roster "+row.path);
const edit=new Function("return ("+input.complete_edit_engine+");")();
const derived={};
for(const [name,d]of Object.entries(subject.complete_file_derivations)){
 const replay=edit(d.complete_original,d.edits.map(e=>({before:e.before,after:e.after,count:e.count,label:e.label})),U.identity);
 need(equal(replay,d),"all complete edits and both independent whole inverses "+name,d.edits.length);
 need(files[subject.complete_pending_contract.namespace+"/"+name]===replay.complete_current,"generated production bytes "+name);
 derived[name]=replay.complete_current;
 for(const e of d.edits)need(e.old_offsets.length===e.new_offsets.length&&e.old_offsets.length===e.count,
 "complete edit occurrence roster "+name+" "+e.label,e.count);
}
const make=new Function("return ("+context.complete_generator+");")();
need(context.complete_generator===subject.complete_contract_generator,"one complete actual contract generator");
need(equal(context.complete_arguments[1],derived),"contract generated from the complete current Python and README bytes");
const contract=make(...context.complete_arguments,U.identity);
need(equal(contract,subject.complete_pending_contract),"full pending contract regenerated");
need(files[contract.namespace+"/contract.json"]===JSON.stringify(contract,null,2)+"\n","whole exact serialized contract");
const [parent,,sourcePackage,lock,coreLock,index,plan,correctedGate]=context.complete_arguments;
const N="tools/current_runtime/main3777_streamed_linker_native_v1",S="tools/current_runtime/main3777_streamed_linker_source_v1";
need(contract.namespace===N&&contract.source_namespace===S,"independent source and native namespaces");
need(equal(contract.candidate,{bytes:12194906,sha256:"038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42"}),"actual published source identity");
need(contract.source_publication_commit==="382b418c128f624f62e83543ebcf56ab334060cb"
 &&contract.source_preparation_publication_commit==="f90bdb36d3288d4f289f7f92488443c49e04c5ff","two actual published source commits");
need(contract.functions===3777&&contract.units===63&&contract.total_native_defined_functions===3805
 &&contract.global_exports===3788&&contract.import_declarations===5513&&contract.Owner_imports===21,
 "complete actual emitted populations");
need(contract.cold_builds===2&&contract.expected_application_compiler_linker_children===2*(63+1)
 &&contract.current_fresh_linker_builds===2&&contract.current_fresh_linker_native_children===8,
 "128 runtime children and eight fresh linker children remain separate");
need(contract.native_execution_enabled===false&&["linker","qualified_streamed_linker","recorded_builder","actual_native_identity"].every(k=>contract[k]===null),
 "all executable qualification pins remain null");
for(const key of ["baseline_commit","upstream_commit","compiler","limits","source_partition_limits","base_inputs",
 "native_tool_timeout_seconds","outer_phase_timeout_seconds","original_toolchain_phase_timeout_seconds","job_timeout_minutes",
 "exact_external_interfaces","source_checker_tools","original_Owner_source","current_producer_workspace"])
 need(equal(contract[key],parent[key]),"entire original budget, source or interface preserved "+key);
need(contract.native_tool_timeout_seconds===120&&contract.outer_phase_timeout_seconds===1800
 &&contract.original_toolchain_phase_timeout_seconds===600&&contract.job_timeout_minutes===360,
 "original 120/1800/600/360 process and job limits");
need(equal(contract.source_packing_limits,plan.unchanged_original_packing_limits)
 &&equal(contract.source_partition_limits,plan.unchanged_original_builder_limits),"actual plan retains all original packing and hard source limits");
need(contract.original_global_source_prediction.external_calls===38026
 &&contract.original_global_source_prediction.threshold===32768
 &&contract.original_global_source_prediction.predicate==="external_calls < 32768"
 &&contract.original_global_source_prediction.accepted===false,"old strict global prediction remains refused");
for(const [path,p]of Object.entries(sourcePackage.complete_required_repository_inputs))
 need(equal(contract.repository_inputs[path],p),"complete required source input pin "+path);
need(Object.keys(contract.repository_inputs).length===113,"all113 fixed repository files");
for(const row of correctedGate){
 pin(row.content,row,"whole corrected gate file "+row.path);
 need(equal(contract.repository_inputs[row.path],{bytes:row.bytes,sha256:row.sha256}),"corrected source pin in controller "+row.path);
}
need(contract.streamed_gate_publication==="6fe9c58becbc23c47ffcf5c085bc89b1b7512f70"
 &&contract.streamed_gate_run===50455917374&&contract.streamed_gate_workflow_id===460078825,
 "corrected real finite gate tuple without inferred success");
need(plan.native_linker_requirement.qualification==="HOLD"&&plan.native_linker_requirement.actual_binary_identity===null,
 "immutable source-time linker record stays unqualified");
need(equal(contract.Owner_source,{bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"})
 &&equal(contract.original_Owner_source,{bytes:19708,sha256:"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"}),
 "whole original and candidate Owner identities");
need(equal(contract.composition_parents,{main:coreLock.main.source,donor:coreLock.donor.source}),"both exact composition parent source identities");
need(equal(contract.source_parts,index.parts.map(row=>({...row,path:"reports/main3727_saved6_core_v1/source-v1/aggregate.part-"+row.ordinal+".hepta"}))),
 "every complete published candidate part and range");
const names=["common.py","compose.py","source.py","linker.py","native_build.py","cold.py","run.py","stage.py","custody.py","archive.py","README.md"];
for(const name of names)pin(derived[name],contract.local_inputs[name],"exact local input pin "+name);
function body(raw,name){
 const all=[...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)[(:]/gm)],at=all.findIndex(m=>m[1]===name);
 if(at<0)throw Error("missing full definition "+name);
 return raw.slice(all[at].index,at+1<all.length?all[at+1].index:raw.length);
}
for(const name of ["need","identity","unique","decode","canonical","state","read","relative","save","write_new","Inputs","environment","apply_edits"])
 need(body(derived["common.py"],name)===body(subject.complete_file_derivations["common.py"].complete_original,name),
 "whole common integrity definition unchanged "+name);
const native=derived["native_build.py"],cold=derived["cold.py"],source=derived["source.py"],compose=derived["compose.py"],linker=derived["linker.py"],archive=derived["archive.py"];
need(native.includes('original_module.SUPPORT["owners"] == contract["original_Owner_source"]["sha256"]')
 &&native.includes('implementation.SUPPORT["owners"] == contract["Owner_source"]["sha256"]')
 &&native.includes("Owner_support_source_unchanged=False,")
 &&native.includes("exact_Owner_support_identity_rebound=True,"),"builder original/new Owner preconditions and accurate transition proof");
need(cold.includes('["Owner_support_source_unchanged"] is False')&&cold.includes('["exact_Owner_support_identity_rebound"] is True'),
 "cold rereads explicit original/current Owner proof");
need(cold.includes('len(report["processes"]) == 64')&&cold.includes('== 128,')
 &&cold.includes("units_per_cold=63, independently_produced_objects=126"),"actual per-cold and total process/ELF counts");
need(compose.includes('preparer.prepare(output, common.ROOT)')&&compose.includes('preparer.ROOT == common.ROOT')
 &&compose.includes('preparer.LOCK_PIN == contract["repository_inputs"][contract["source_preparation_lock_path"]]'),
 "wrapper invokes fixed full preparer in one producer workspace");
pin(subject.complete_actual_preparer,contract.repository_inputs[contract.source_preparer_path],"complete actual portable prepare source");
need(equal(subject.complete_preparation_lock,lock),"same complete current preparation lock");
const sourceFields='SOURCE_FIELDS = ("functions", "blocks", "instructions", "units_planned",\n                 "complete_core_bodies_matched", "global_exports", "module_dependencies", "source_sha256")';
need(source.includes(sourceFields)&&subject.complete_file_derivations["source.py"].complete_original.includes(sourceFields),
 "all eight original source acceptance fields preserved");
for(const text of ['original_block_checker_executed','original_ssa_slot_checker_executed',
 'original_call_DAG_and_arity_checked','original_ssa_slot_limit"] == 2047',
 'complete_original_source_check','all_frozen_unit_identities_and_ABIs_reparsed',
 'complete_body_checks','complete63_scope_mapping','complete60_missing_resolution','complete24_existing_original_aliases'])
 need(source.includes(text),"complete source acceptance retained "+text);
for(const text of ['lock["main"]["source"]','lock["donor"]["source"]','facts["core"][:3727]',
 'row["candidate"] == current[name]','row["unchanged"] is (name not in changes)',
 'identity(changes[name]["old_body"].encode("ascii"))','identity(changes[name]["new_body"].encode("ascii"))',
 'current[row["name"]] == row["derived"]','by_name[name]["unchanged"] is True',
 'literal["complete_composition_parts"] == parts["complete_index"]',
 'len(literal["complete_support_import_ABIs"]["owners"]) == 21'])
 need(source.includes(text),"actual full-body or report-shape binding "+text);
for(const text of ['index["whole_path"] == path.name','index["whole"] == identity(raw)',
 'index["maximum_part_bytes"] == 900000','row["offset"] == offset','row["ordinal"] == ordinal',
 'row["path"] == path.name + ".part-" + str(ordinal).zfill(3) + ".json"',
 'raw[offset:offset + len(piece)] == piece','b"".join(pieces) == raw','errors="strict"'])
 need(source.includes(text),"complete ordered UTF8 report coverage "+text);
const normal='NORMAL = ("source", "linker-source", "toolchain", "streamed-a", "streamed-b", "linker-bind", "cold")';
need(derived["run.py"].includes(normal),"same seven actual supervised phases");
for(const text of ['check_receipt, check_partition, check_native = old.check_receipt, SOURCE_MODULE.check_partition, old.check_native',
 'check_native(native, contract)','SOURCE_MODULE.bind(admission, ROOT, contract) == (proof, source_binding)',
 'LINKER_MODULE.rebind(root, ROOT, UPSTREAM, contract) == tool_binding',
 'row["environment"] == {"PATH": ""}','row["timeout_seconds"] == 120'])
 need(cold.includes(text),"entire original native receipt and current custody interface "+text);
pin(input.complete_original_cold,{bytes:47620,sha256:"17456ce937635a5fe69ab15e16153a3108ba4ed94ee6aea451f0b39e6f609810"},
 "complete original native check implementation");
for(const text of ['report["units_planned"] == len(report["units"]) == contract["units"]',
 'row["stdout_EOF"] is True and row["stderr_EOF"] is True',
 'and not row.get("timed_out", False)','len(stderr) == 0',
 'report["stack"]["maximum_path_bytes"] <= contract["limits"]["stack_path_bytes"]',
 'all original native inputs remain byte-identical'])
 need(body(input.complete_original_cold,"check_native").includes(text),"actual preserved original native predicate "+text);
need(/^import json$/m.test(archive)&&archive.includes('json.dumps(plan,')
 &&!/^import json$/m.test(subject.complete_file_derivations["archive.py"].complete_original),
 "necessary inherited archive json import repair");
for(const text of ['RAW_PART = 900000','MAX_STREAM = 1 << 20','MAX_ENCODED = 4 << 20',
 'CHUNK = 16384','MAX_FILE = 16 << 20','MAX_SELECTED = 64 << 20',
 'all_whole_file_bytes_retained=True','earlier_failure_conclusions_changed=False',
 '"admission/literal/composition.json"','"admission/frozen63/partition.json"'])
 need(archive.includes(text),"complete archive original bound or payload "+text);
for(const name of ["files_below","bounded_read","ranges","encode","chunks"])
 need(body(archive,name)===body(subject.complete_file_derivations["archive.py"].complete_original,name),
 "entire original archive implementation unchanged "+name);
need(linker.includes('GATE_RUN = 50455917374')&&linker.includes('GATE_HEAD = "6fe9c58becbc23c47ffcf5c085bc89b1b7512f70"')
 &&!linker.includes("50450120809")&&!linker.includes("45caa9fa0efead05028cb1b1480abf4888e3f765"),
 "no failed prior gate in new actual qualification predicate");
for(const [name,derivation]of Object.entries(subject.complete_generator_derivations)){
 const actual=edit(derivation.complete_original,derivation.edits.map(e=>({before:e.before,after:e.after,count:e.count,label:e.label})),U.identity);
 need(equal(actual,derivation),"complete activation generator and both inverses "+name);
 new Function("return ("+actual.complete_current+");")();
 checks.push({label:"complete hosted generator parses "+name,detail:actual.current});
}
const builder=subject.complete_builder_activation_generator,activate=subject.complete_activation_generator,wf=subject.complete_workflow_generator;
need(builder===subject.complete_generator_derivations.builder.complete_current
 &&activate===subject.complete_generator_derivations.activation.complete_current
 &&wf===subject.complete_generator_derivations.workflow.complete_current,"only exact revised activation generators");
need(builder.includes("derived.edits.length!==8")&&builder.includes("Owner_support_unchanged:false")
 &&builder.includes('"owners": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"')
 &&builder.includes('"owners": "09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"'),
 "exact eighth builder edit changes only declared Owner identity");
need(activate.includes('derived.complete_derivation.edits.length===8')
 &&activate.includes("derived.ledger.Owner_support_unchanged===false")
 &&activate.includes("same(derived.ledger.original_Owner_source,initial.original_Owner_source)")
 &&activate.includes("same(derived.ledger.candidate_Owner_source,initial.Owner_source)"),
 "activation retains complete original/new Owner evidence");
need(wf.includes("planned_runtime_children:128")&&wf.includes("planned_fresh_linker_children:8")
 &&wf.includes("runtime_modules_per_cold:63,planned_independent_objects:126")
 &&wf.includes("fa6c8b1af94cfb92197aadde3526e6b7028237872e1f498972d5958a647650b6"),
 "workflow generator fixed corrected source and actual current counts");
need(wf.includes('blocks[2],blocks[3]')&&wf.includes('timeout-minutes: 360')
 &&wf.includes('permissions:\\n  contents: "read"')
 &&wf.includes('custody",true')&&wf.includes('if: "always()"')
 &&wf.includes("current_finite_linker_behavior_rerun:false"),
 "original checkout, resources, always custody/archive and no historical behavior rerun");
const actualGate=JSON.parse(correctedGate.find(row=>row.path.endsWith("/contract.json")).content);
need(actualGate.candidate_source.sha256===contract.streamed_linker_source.sha256
 &&equal(actualGate.compiler,contract.compiler)&&equal(actualGate.limits,contract.limits)
 &&actualGate.baseline_commit===contract.baseline_commit&&actualGate.upstream_commit===contract.upstream_commit,
 "same exact compiled gate candidate, compiler, toolchain parents and full limits");
for(const [path,p]of Object.entries(actualGate.current_inputs))
 need(equal(contract.repository_inputs[path],p),"whole original gate transitive source pin "+path);
need(actualGate.execution.candidate_native_children===8&&actualGate.execution.finite_native_compiler_children===18
 &&actualGate.execution.finite_native_linker_children===24&&actualGate.execution.finite_generated_application_children===11,
 "historical finite population stays separate from current runtime builds");
const replayHelper=new Function("return ("+subject.complete_original_edit_helper+");")();
const recovery=input.complete_original_builder_recovery;
pin(JSON.stringify(recovery),input.normalized_original_builder_recovery,"complete decoded original builder recovery");
const original=recovery.complete_image16_recovery.complete_current,oldRecording=recovery.complete_original_recording_four_edits;
pin(original,{bytes:18959,sha256:"bd36a76f5f15b5473b5a75ce3317d8da31fc9bbea3aafaf76b681ea5503da6f2"},
 "entire image16 parent native builder");
need(oldRecording.complete_original===original&&oldRecording.edits.length===4,"same complete original four recording edits");
const recorded=replayHelper(original,oldRecording.edits.map(e=>({before:e.before,after:e.after})),U.identity);
need(recorded.complete_current===oldRecording.complete_current
 &&recorded.current.sha256==="a283bd03928f7c126eb23ee72edd5ca19c09811821f90ba6a66cf3f665fa5bfc",
 "complete original argv recording reproducible before actual qualification");
const refusal=[];
function refuses(label,run,wanted){
 let error=null;try{run();}catch(e){error=String(e.message);}
 need(typeof error==="string"&&error.includes(wanted),label,error);refusal.push({label,error});
}
const buildFunction=new Function("return ("+builder+");")(),workflowFunction=new Function("return ("+wf+");")();
refuses("missing actual native tool cannot generate a recorded builder",
 ()=>buildFunction(recovery,null,U.identity,replayHelper),"HOLD until the exact actually completed native gate");
refuses("pending contract cannot emit an executable workflow",
 ()=>workflowFunction(subject.complete_original_gate_workflow,contract,files[N+"/contract.json"],U.identity,replayHelper),
 "HOLD until actual qualified identity");
const activateFunction=new Function("return ("+activate+");")();
refuses("missing complete actual evidence cannot activate a controller",
 ()=>activateFunction(subject,{evidence:{}},recovery,U.identity,replayHelper,buildFunction,workflowFunction),
 "all complete historical official/process/transport raw inputs");
return{
 schema:"heptatorch.main3777.streamed-linker-native-finite-source-review.v1",
 status:"PASS_COMPLETE_CURRENT_SOURCE_AND_CONTROLLER_INTERFACES_ONLY",
 checks:checks.length,complete_checks:checks,complete_missing_actual_refusals:refusal,
 complete_production_roster:subject.complete_production_roster,
 source:contract.candidate,Owner:contract.Owner_source,original_Owner:contract.original_Owner_source,
 current_runtime_units:63,planned_runtime_compiler_linker_children:128,
 separately_planned_fresh_linker_children:8,
 corrected_gate:{head:contract.streamed_gate_publication,run:contract.streamed_gate_run,workflow:contract.streamed_gate_workflow_id},
 current_qualified_native_identity:null,recorded_builder:null,workflow_emitted:false,
 complete_generated_Python_bytes_replayed:true,complete_source_generation_inverses_checked:true,
 original_compiler_linker_native_acceptance_predicates_unchanged:true,
 inherited_archive_json_import_repaired:true,
 initial_helper_parent_identity_shape_correction_preserved:true,
 finite_missing_actual_guards_executed:true,
 actual_historical_qualification_received_or_validated:false,
 Python_executed:false,HIA_VM_executed:false,compiler_executed:false,native_executed:false,Torch_executed:false,
 whole_aggregate_loaded:false,qualification:"HOLD"};
}