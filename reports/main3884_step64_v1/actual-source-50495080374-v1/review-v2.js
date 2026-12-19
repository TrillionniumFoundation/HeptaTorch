function reviewMain3884ActualSourceReports(input,raws,transportRaw,U){
"use strict";
let predicateCount=0;const checks=[];
function need(ok,label,quiet=false){predicateCount++;if(!quiet)checks.push({check:label,passed:!!ok});if(!ok)throw Error("Main3884 source semantic: "+label);}
function canonical(v){if(v===null||typeof v!=="object")return JSON.stringify(v);if(Array.isArray(v))return"["+v.map(canonical).join(",")+"]";return"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";}
const eq=(a,b,label,quiet=false)=>need(canonical(a)===canonical(b),label,quiet);
eq(U.identity(transportRaw),{bytes:71338,sha256:"3deedce42571b1ce7cf03d988aab194a2f16bb7d99e996a785480a7248f0507a"},"complete host transport receipt");
const T=JSON.parse(transportRaw);need(T.status==="PASS_COMPLETE_13_ORIGINAL_SOURCE_REPORT_BYTES"&&T.complete_report_bytes===3503615&&T.complete_chunks===55&&T.complete_streams===16,"all13 original reports");
for(const[k,p]of Object.entries(T.complete_input_pins))eq(U.identity(input[k]),p,"entire original input "+k);
const parse=new Function(input.jsonRaw)(),document=raw=>{const r=parse(raw);need(r.stats.complete_parse&&r.stats.duplicate_keys_rejected,"whole duplicate-free actual JSON");return r.value;};
const C=document(input.pinsRaw),unitRoster=document(input.unitRosterRaw),frozenManifest=document(input.frozenManifestRaw);
eq(Object.keys(raws).sort(),T.complete_original_export.files.map(f=>f.path).sort(),"all and only original report bodies");
const F={};for(const row of T.complete_original_export.files){eq(U.identity(raws[row.path]),row.identity,"whole immutable report "+row.path);F[row.path]=document(raws[row.path]);}
const before=F["input-custody-before.json"],after=F["input-custody-after.json"],admission=F["prepared/source/source-admission.json"],composition=F["prepared/source/composition.json"],preparation=F["prepared/report.json"],partition=F["prepared/partition/partition.json"],build=F["prepared/independent-check-only/build.json"],result=F["result.json"],context=F["workflow-context.json"];
const source=C.source,HEAD="6c9506951a174155f13de471ee8fb4a9abf98000",ns="tools/current_runtime/main3884_step64_source_v1";
const ctx={GITHUB_REPOSITORY:"TrillionniumFoundation/HeptaTorch",GITHUB_SHA:HEAD,GITHUB_REF:"refs/heads/hia/continuation-20261215",GITHUB_RUN_ID:"50495080374",GITHUB_RUN_ATTEMPT:"1",GITHUB_JOB:"source_preflight",GITHUB_WORKFLOW_REF:"TrillionniumFoundation/HeptaTorch/.github/workflows/hia-main3884-step64-source-preflight.yml@refs/heads/hia/continuation-20261215"};
eq(source,{bytes:12706504,sha256:"d6dd286c47414d25e48b042fd69e1fe8ffcb1806d72fe0a1640e119c21b842d6"},"entire current3884 source");
for(const r of[before,after,result,context])eq(r.official_context,ctx,"all seven actual official workflow fields");
need(before.phase==="before"&&after.phase==="after"&&before.Python_sources_compiled===12&&after.all_inputs_unchanged===true&&before.actual_native_execution===false&&after.actual_native_execution===false,"source-only before/after custody");
eq(before.manifest,U.identity(input.pinsRaw),"entire actual preflight manifest");eq(after.manifest,before.manifest,"same after manifest");
eq(before.complete_inputs,after.complete_inputs,"every full source identity and physical state unchanged");
eq(Object.keys(before.complete_inputs).sort(),Object.keys(C.inputs).sort(),"all118 original input paths");
need(Object.keys(C.inputs).length===118&&Object.values(C.inputs).reduce((s,r)=>s+r.bytes,0)===50795640,"entire118-input extent");
for(const[path,p]of Object.entries(C.inputs)){const row=before.complete_inputs[path];eq(row.identity,p,"actual complete source "+path,true);
const fields=["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"];eq(Object.keys(row.physical).sort(),fields.sort(),"all source physical fields "+path,true);
need(fields.every(k=>typeof row.physical[k]==="string"&&/^(?:0|[1-9][0-9]*)$/.test(row.physical[k]))&&BigInt(row.physical.st_size)===BigInt(p.bytes)&&BigInt(row.physical.st_nlink)===1n&&BigInt(row.physical.st_ino)>0n&&(BigInt(row.physical.st_mode)&61440n)===32768n,"exact regular source physical row "+path,true);}
const packageInputs=Object.fromEntries(Object.entries(C.inputs).filter(([p])=>p.startsWith(ns+"/")).map(([p,v])=>[p.slice(ns.length+1),v]));
eq(admission.source_inputs,packageInputs,"all actual source-admission inputs");eq(preparation.complete_package_inputs,packageInputs,"all actual preparation inputs");
need(admission.status==="PASS_COMPLETE_3884_STEP64_CPYTHON_SOURCE_ONLY"&&admission.functions===3884&&admission.parent_functions===3870&&admission.unchanged_parent_functions===3868,"actual function composition population");
eq(admission.source,source,"entire admitted source");eq(admission.changed_parent_functions,["entry","frame_valid"],"only two old dispatchers change");
need(admission.added_functions.length===14&&new Set(admission.added_functions).size===14,"all fourteen distinct additions");
for(const k of["complete_current_facts_recomputed","complete_parent_inverse","all_original_ABIs_preserved","original_Python_checkers_executed","complete_source_inputs_unchanged","all_original_case_objects_unchanged","original_Adam16_gate_unchanged","original_protocols_64_65_66_unchanged"])need(admission[k]===true,"original source invariant "+k);
eq(admission.current_facts_raw,C.current_facts_raw,"entire raw facts");eq(admission.current_facts_canonical,C.current_facts_canonical,"entire canonical facts");
need(admission.current_facts_raw.sha256!==admission.current_facts_canonical.sha256,"raw and canonical identities stay distinct");
eq(admission.complete_support,{owners:C.Owner_source,rng03:C.RNG_source,Owner_imports:21},"entire unchanged Owner RNG and imports");
const ssa=admission.complete_original_source_and_SSA_checks,calls=admission.complete_scoped_calls,table=new Map();
need(ssa.length===3912&&calls.length===3912,"all3912 actual scoped functions");
for(const r of ssa){const key=r.scope+"::"+r.function;need(!table.has(key)&&r.original_structural_checker===true&&Number.isSafeInteger(r.highest_ssa_slot)&&r.highest_ssa_slot>=0&&r.highest_ssa_slot<=2047,"complete original SSA2047 check "+key,true);table.set(key,r);}
const seen=new Set(),scopes={};let callCount=0,edgeCount=0;
for(const r of calls){const key=r.scope+"::"+r.function,s=table.get(key);need(!!s&&!seen.has(key),"unique complete typed caller "+key,true);eq(r.whole_body,s.whole_body,"same entire typed and SSA body "+key,true);seen.add(key);scopes[r.scope]=(scopes[r.scope]||0)+1;
need(Number.isSafeInteger(r.calls)&&r.calls>=0&&Array.isArray(r.callees)&&new Set(r.callees).size===r.callees.length&&r.callees.length<=r.calls,"complete typed caller extent "+key,true);
for(const callee of r.callees){need(table.has(callee),"closed actual scoped callee "+key+" to "+callee,true);edgeCount++;}callCount+=r.calls;}
eq(scopes,{aggregate:3884,rng03:18,owners:10},"entire core and support scope population");need(callCount===43559,"all43559 actual source calls");
eq(composition.source,source,"entire actual composition");eq(composition.complete_body_derivations,admission.complete_original_donor_derivations,"all actual donor derivations");
need(composition.complete_body_derivations.length===16,"all sixteen donor and dispatch derivations");
eq(composition.stages,admission.complete_stage_inverses,"entire actual stage inverses");need(composition.stages.length===1&&composition.stages.every(s=>s.global_inverse===true&&s.coordinate_inverse===true),"whole global and coordinate inverses");
eq(U.identity(input.compositionRaw),C.inputs[ns+"/composition.json"],"whole frozen component source");
eq(U.identity(input.donorInputsRaw),C.inputs[ns+"/donor-inputs.json"],"whole frozen original donor inputs");
const component=document(input.compositionRaw),donor=document(input.donorInputsRaw),literalSource=donor.complete_donor_files["compose.py"];eq(U.identity(literalSource.raw),literalSource.identity,"entire original literal producer source");
let literalBodies=0,editedBodies=0;
for(const row of composition.complete_body_derivations){
 const body=component.complete_additions[row.name]??component.complete_replacements[row.name];need(typeof body==="string","complete original component body "+row.name,true);eq(U.identity(body),row.whole_body,"entire frozen body equals actual report "+row.name,true);
 if(Array.isArray(row.edits)){need(row.edits.length>0&&row.edits.every((e,i)=>e.ordinal===i&&e.global_inverse===true&&e.coordinate_inverse===true),"every original body edit inverse "+row.name,true);eq(row.edits[row.edits.length-1].after,row.whole_body,"whole final edited body "+row.name,true);editedBodies++;}
 else{const original=component.complete_derivations.find(r=>r.name===row.name);need(["adam_scalar67_exponent_word_valid","adam_scalar67_step_word"].includes(row.name)&&original?.whole_literal_equal===true,"exact two unchanged donor literal roles",true);
 eq(row.literal_source,literalSource.identity,"complete actual literal producer identity",true);eq(row.literal_source,original.literal_source,"same original literal source",true);
 need(row.literal_offset===original.literal_offset&&row.literal_bytes===original.literal_bytes&&row.literal_bytes===row.whole_body.bytes,"exact original literal byte interval",true);
 eq(literalSource.raw.slice(row.literal_offset,row.literal_offset+row.literal_bytes),body,"entire original literal bytes",true);eq(donor.complete_donor_files[original.donor_path].raw,body,"entire original donor function bytes",true);literalBodies++;}
 eq(table.get("aggregate::"+row.name)?.whole_body,row.whole_body,"whole donor body matches typed source "+row.name,true);
}
need(editedBodies===14&&literalBodies===2,"all fourteen edited and two literal bodies preserved");

for(const p of[preparation,result]){eq(p.source,source,"whole source in original result");eq(p.Owner_source,C.Owner_source,"whole Owner in original result");}
eq(preparation.RNG_source,C.RNG_source,"entire preparation RNG");
need(preparation.status==="PASS_STEP_WORD3884_CPYTHON_SOURCE_AND63_CHECK_ONLY"&&preparation.functions===3884&&preparation.units_planned===63&&preparation.complete_all63_source_bytes_read_back===true,"whole actual preparation");
for(const[name,key]of[["prepared/source/source-admission.json","source_report"],["prepared/partition/partition.json","partition_report"],["prepared/independent-check-only/build.json","independent_build_report"]])eq(preparation[key],U.identity(raws[name]),"whole nested report "+key);
eq(preparation.complete_original_partition_report,partition,"whole original partition report");eq(preparation.complete_original_build_report,build,"whole original independent build report");
for(const r of[partition,build]){need(r.status==="SOURCE_CHECKED_NATIVE_NOT_RUN"&&r.source_sha256===source.sha256&&r.functions===3884&&r.blocks===42368&&r.instructions===178708&&r.units_planned===63&&r.complete_core_bodies_matched===3884&&r.global_exports===3895,"complete original checker population");need(r.manifest_sha256===U.identity(input.frozenManifestRaw).sha256,"whole checker manifest identity");}
eq(raws["prepared/partition/manifest.json"],input.frozenManifestRaw,"all original emitted manifest bytes");eq(raws["prepared/independent-check-only/manifest.json"],input.frozenManifestRaw,"all independent manifest bytes");
need(partition.compiler_executed===false&&partition.runtime_executed===false&&partition.all_frozen_unit_identities_and_ABIs_reparsed===true&&partition.complete_source_call_sites===43559&&partition.predicted_external_source_call_sites===40265&&partition.original_global_prediction_accepted===false&&partition.actual_ELF_relocation_rows_received===false&&partition.streamed_linker_native_qualification==="HOLD","original external40265 prediction refusal retained");
need(build.processes.length===0&&build.units.length===0&&build.all_inputs_unchanged===true,"check-only executes no native child");eq(build.limits,admission.original_native_limits,"all original native budgets");
for(const k of["objects_reused","historical_runtime_executed","result_executable_executed","torch_executed","runtime_qualified","full_pytorch_rewrite_complete"])need(build[k]===false,"source-only builder "+k);
for(const k of["compiler_executed","linker_executed","HIA_VM_executed","native_executed","Torch_executed"])need(preparation[k]===false,"source-only preparation "+k);
need(preparation.qualification==="HOLD"&&admission.qualification==="HOLD"&&preparation.native_image===null&&admission.native_image===null&&admission.previous_numerical_qualification_transferred===false,"no original runtime qualification transferred");
for(const name of["prepared/report.json","prepared/source/source-admission.json"]){const idx=F[name+".parts/index.json"],fileRow=T.complete_original_export.files.find(f=>f.path===name);
eq(idx.whole,U.identity(raws[name]),"entire original report parts identity");
need(idx.schema==="heptatorch.lossless-ordered-utf8-source-report.v1"&&idx.maximum_part_bytes===900000&&idx.whole_reconstruction_exact===true&&idx.complete_original_report_retained===true&&idx.all_part_payloads_read_back===true,"original complete parts custody");
need(idx.parts.length===fileRow.parts.length,"all source part rows");for(const[i,p]of idx.parts.entries()){const q=fileRow.parts[i];need(p.ordinal===i&&p.offset===q.start&&p.bytes===q.identity.bytes&&p.sha256===q.identity.sha256,"all source part extents and identities "+i);}}
need(unitRoster.units===63&&unitRoster.files.length===63&&frozenManifest.units.length===63&&result.units.length===63,"entire63-unit population");
for(const[i,u]of unitRoster.files.entries()){eq(frozenManifest.units[i],{name:u.name,path:"units/"+u.name+".hepta",sha256:u.sha256},"whole source manifest unit "+i,true);eq(result.units[i],{name:u.name,source:{bytes:u.bytes,sha256:u.sha256},complete_three_way_equal:true},"whole actual three-way unit "+i,true);}
need(result.status==="PASS_COMPLETE_MAIN3884_PYTHON_SOURCE_PREFLIGHT_ONLY"&&result.source_publication===HEAD&&result.functions===3884&&result.complete_fixed_inputs===118&&result.all_inputs_unchanged===true&&result.actual_step_word_composition_executed===true&&result.original_check_only_builder_executed===true,"complete actual source result");
for(const[name,p]of Object.entries(result.complete_reports))eq(U.identity(raws[name]),p,"all original result report links "+name);
for(const k of["old_global_prediction_accepted","HIA_VM_executed","native_executed","Torch_executed","runtime_qualified"])need(result[k]===false,"actual source result "+k);
need(result.qualification==="HOLD"&&context.result_exists===true&&context.native_executed===false&&context.qualification==="HOLD"&&context.source_publication===C.source_publication&&C.source_publication===null,"source-only workflow context retains original null");
return {schema:"heptatorch.main3884.actual-source.semantic-review.v1",status:"PASS_COMPLETE_ACTUAL_CPYTHON_SOURCE_REPORTS_ONLY",predicate_count:predicateCount,complete_top_level_checks:checks,complete_reports:Object.fromEntries(Object.entries(raws).map(([k,v])=>[k,U.identity(v)])),source,source_publication:HEAD,original_run:50495080374,original_job:155805965089,complete_inputs:118,complete_input_bytes:50795640,Python_source_count:12,scoped_functions:3912,core_functions:3884,source_calls:43559,unique_scoped_edges:edgeCount,maximum_actual_SSA_slot:Math.max(...ssa.map(r=>r.highest_ssa_slot)),units:63,global_exports:3895,external_source_call_prediction:40265,old_global_prediction_accepted:false,all_body_and_stage_inverses_retained:true,complete_original_transport_identity:U.identity(transportRaw),actual_original_CPython_source_execution:true,source_reports_received_entirely:true,whole_native_build_performed:false,original_ELF_or_stack_received:false,native_qualified:false,full_PyTorch_rewrite_complete:false};
}
return reviewMain3884ActualSourceReports;
