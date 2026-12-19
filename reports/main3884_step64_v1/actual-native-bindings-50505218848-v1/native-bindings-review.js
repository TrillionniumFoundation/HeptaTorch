async function reviewMain3884CompleteNativeReportBindings(input,U,parseJSON,readOriginalReport) {
"use strict";
const checks=[];function need(v,label){checks.push({label,passed:!!v});if(!v)throw Error("main3884 original native report bindings: "+label);}
const canon=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(canon).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";
const eq=(a,b)=>canon(a)===canon(b),id=v=>({bytes:v.bytes,sha256:v.sha256}),pin=(a,b)=>eq(id(a),id(b)),parse=raw=>parseJSON(raw).value;
for(const [name,row]of Object.entries(input.complete_fixed_inputs))need(pin(U.identity(row.raw),row),"whole fixed source/receipt "+name);
const C=JSON.parse(input.complete_fixed_inputs.native_contract.raw),receipt=JSON.parse(input.complete_fixed_inputs.complete_receipt.raw),WF=input.complete_fixed_inputs.workflow.raw;
need(receipt.status==="PASS_COMPLETE_80_ORIGINAL_EXPORTED_REPORT_FILES_TRANSPORT_ONLY"&&receipt.complete_original_files.length===80&&receipt.received_stream_count===92&&receipt.received_chunk_count===226,"exact original80 transport receipt scope");
need(receipt.fixed_producing_identity.run===50505218848&&receipt.fixed_producing_identity.job===155837145031&&receipt.fixed_producing_identity.head==="9ea6ece4e8ac9aa06e9c48578039ada68a08b23b"&&receipt.fixed_producing_identity.attempt===1,"actual producing tuple");
need(pin(U.identity(input.complete_fixed_inputs.custody_producer.raw),C.local_inputs["custody.py"])&&pin(U.identity(input.complete_fixed_inputs.snapshot_helper.raw),C.base_inputs["tools/current_runtime/linker_image16_v1/build.py"]),"complete actual custody and original snapshot helper source");
const raw={},meta=new Map(receipt.complete_original_files.map(x=>[x.path,x]));
for(const row of receipt.complete_original_files){raw[row.path]=await readOriginalReport(row.path);need(typeof raw[row.path]==="string"&&pin(U.identity(raw[row.path]),row),"entire received original report "+row.path);}
const obj=path=>{need(Object.hasOwn(raw,path),"required complete report present "+path);return parse(raw[path]);};
const R=obj("run.json"),D=obj("cold/result.json"),B={a:obj("cold/a/native/build.json"),b:obj("cold/b/native/build.json")};
need(eq(C.candidate,R.source)&&eq(R.source,D.source)&&C.functions===3884&&C.units===63&&C.Owner_imports===21,"exact source/3884/63/21-import Owner contract");
need(C.total_native_defined_functions===3912&&C.global_exports===3895&&C.import_declarations===6040,"current complete definition/export/import counts");
need(R.status==="PASS_COMPLETE_MAIN3884_QUALIFIED_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY"&&R.qualification==="HOLD"&&R.runtime_qualified===false&&R.application_executed===false&&R.Torch_executed===false&&R.failed_phases.length===0,"registry is successful build-only and preserves scope");
need(R.context.GITHUB_RUN_ID==="50505218848"&&R.context.GITHUB_RUN_ATTEMPT==="1"&&R.context.GITHUB_SHA===receipt.fixed_producing_identity.head,"registry actual run context");
need(pin(R.complete_workflow.identity,U.identity(WF))&&pin(R.complete_workflow.file,U.identity(WF))&&C.workflow_path===".github/workflows/hia-main3884-step64-native.yml","actual complete workflow identity");
need(eq(R.phases.map(x=>x.phase),["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold","custody"]),"seven build phases then original custody in order");
const empty=U.identity("");
function supervisor(t,path){
 need(t.started===true&&t.exit_code===0&&t.stdout_EOF===true&&t.stderr_EOF===true&&t.forced_cleanup===false&&t.cleanup_errors.length===0&&t.running_descendants_after_cleanup.length===0&&t.terminated_process_groups.length===0,"whole supervisor success/EOF/cleanup "+path);
 need(t.timeout_seconds===C.outer_phase_timeout_seconds,"original phase timeout "+path);
 need(pin({bytes:t.stdout_bytes,sha256:t.stdout_sha256},meta.get(path+"/runner.stdout"))&&pin({bytes:t.stderr_bytes,sha256:t.stderr_sha256},meta.get(path+"/runner.stderr")),"entire supervisor stdout/stderr identity "+path);
 need(t.stderr_bytes===0&&t.stderr_sha256===empty.sha256,"complete empty successful stderr "+path);
}
for(const phase of R.phases){
 need(phase.status==="PASS"&&phase.all_fixed_inputs_unchanged===true&&eq(phase.complete_fixed_inputs,R.phases[0].complete_fixed_inputs),"complete same frozen input census "+phase.phase);
 need(pin(phase.complete_producer_report,meta.get(phase.report_path)),"registry points to entire exact producer report "+phase.phase);
 const t=obj("processes/"+phase.phase+"/runner.json");need(eq(t,phase.process_receipt)&&eq(t.argv,phase.argv),"original phase argv/receipt exact object "+phase.phase);supervisor(t,"processes/"+phase.phase);
}
need(Object.keys(R.phases[0].complete_fixed_inputs).length===416,"complete actual416 source/tool/context inputs");
need(D.status==="PASS_EXACT_MAIN3884_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY"&&D.runtime_qualified===false&&D.application_executed===false&&D.Torch_executed===false&&D.qualification==="HOLD","complete cold build-only scope");
need(D.functions===3884&&D.units_per_cold===63&&D.independently_produced_objects===126&&D.application_compiler_linker_children===128&&D.separately_recorded_fresh_linker_children===8,"128 runtime and8 fresh linker children counted separately");
need(D.predicted_external_source_calls===40265&&D.original_global_source_prediction_accepted===false&&C.original_global_source_prediction.accepted===false,"old strict global source capacity remains false");
need(pin(D.complete_source_phase.report,meta.get("admission/result.json"))&&D.complete_source_phase.binding.fixed_inputs_unchanged===true,"entire source phase identity and immutable inputs");
const image=D.native;need(image.bytes===14397440&&image.sha256==="416e40bb234156bb2641f3cc4e5dfacbe3a461978a1850e3f17538cf211cafa8","actual new two-image identity");
need(D.complete_compared_files.length===130&&new Set(D.complete_compared_files.map(x=>x.path)).size===130&&D.complete_compared_files.every(x=>x.distinct_inodes===true),"all130 products have distinct physical cold files and exact equality");
const compared=new Map(D.complete_compared_files.map(x=>[x.path,x.identity]));
need(pin(compared.get("heptatorch"),image)&&pin(compared.get("runtime.hepta"),C.candidate),"both actual image/source comparisons");
const manifests={},partitions={};
let compilerChildren=0,runtimeLinkChildren=0,objectBytes=0;

for(const side of ["a","b"]) {
 const b=B[side],manifest=obj("cold/"+side+"/source/manifest.json"),partition=obj("cold/"+side+"/source/partition.json");manifests[side]=manifest;partitions[side]=partition;
 need(b.status==="PASS_NATIVE_BUILD_ONLY"&&b.all_inputs_unchanged===true&&b.objects_reused===false&&b.runtime_qualified===false&&b.torch_executed===false&&b.result_executable_executed===false,"actual complete build-only result "+side);
 need(b.units_planned===63&&b.units.length===63&&b.processes.length===64&&b.functions===3884&&b.complete_core_bodies_matched===3884&&b.global_exports===3895,"complete63 compiler records plus one link "+side);
 need(b.source_sha256===C.candidate.sha256&&pin({bytes:b.native_bytes,sha256:b.native_sha256},image)&&b.compiler_sha256===C.compiler.sha256&&b.linker_sha256===C.linker.sha256&&b.link_exit===0,"source/compiler/qualified linker/current image all bound "+side);
 need(eq(b.limits,C.limits)&&b.limits.objects===64&&b.limits.object_bytes===1048576&&b.limits.image_bytes===16777216&&b.limits.link_bytes===33554432&&b.limits.stack_bytes===8388608,"entire original native budget retained "+side);
 need(pin(D.original_build_reports[side],meta.get("cold/"+side+"/native/build.json")),"cold report binds complete actual build bytes "+side);
 need(pin(U.identity(raw["cold/"+side+"/source/manifest.json"]),D.complete_partition_files[side].manifest)&&b.manifest_sha256===D.complete_partition_files[side].manifest.sha256,"actual full manifest identity "+side);
 need(manifest.units.length===63&&manifest.runtime.sha256===C.candidate.sha256&&manifest.runtime.functions===3884,"manifest entire source and population "+side);
 need(partition.status==="SOURCE_CHECKED_NATIVE_NOT_RUN"&&partition.source_sha256===C.candidate.sha256&&partition.units_planned===63&&partition.complete_core_bodies_matched===3884&&partition.predicted_external_source_call_sites===40265&&partition.original_global_prediction_accepted===false,"actual partition source scope/counts remain exact "+side);
 need(partition.complete_source_call_sites===43559&&partition.blocks===b.blocks&&partition.instructions===b.instructions&&partition.global_exports===b.global_exports,"all reported source structural totals equal actual partition "+side);
 need(eq(partition.module_dependencies,b.module_dependencies)&&b.units.reduce((n,x)=>n+x.functions,0)===3912&&b.units.filter(x=>x.name.startsWith(C.partition_prefix)).reduce((n,x)=>n+x.blocks,0)===b.blocks&&b.units.filter(x=>x.name.startsWith(C.partition_prefix)).reduce((n,x)=>n+x.instructions,0)===b.instructions,"complete unit/dependency/totals population "+side);
 const physical=D.physical_build_files[side];need(pin(physical.executable,image)&&physical.executable.stat.st_size===image.bytes&&physical.executable.mode===320&&Object.keys(physical.objects).length===63,"whole reported physical executable and63 objects "+side);
 const deriv=b.actual_process_recording_derivation;need(deriv.actual_argument_variables_are_passed_directly===true&&deriv.all_original_native_acceptance_predicates_preserved===true&&pin(deriv.current,C.recorded_builder)&&pin(deriv.candidate_Owner_support_source,C.Owner_source)&&pin(deriv.original_Owner_support_source,C.original_Owner_source),"actual recorded builder and complete Owner rebound "+side);
 for(let i=0;i<63;i++){
  const unit=b.units[i],process=b.processes[i],declared=manifest.units[i];compilerChildren++;objectBytes+=unit.object_bytes;
  need(unit.name===process.name&&unit.name===declared.name&&unit.source_sha256===declared.sha256&&unit.compiler_exit===0&&unit.compiler_stderr_bytes===0,"unit compile order/source/status "+side+"/"+i);
  need(unit.object_bytes>0&&unit.object_bytes<=C.limits.object_bytes&&unit.functions<=C.limits.functions&&unit.blocks<=C.limits.blocks&&unit.instructions<=C.limits.instructions,"all original object/unit limits "+side+"/"+i);
  if(unit.name.startsWith(C.partition_prefix))need(unit.functions<=C.source_packing_limits.functions&&unit.instructions<=C.source_packing_limits.instructions&&unit.blocks<=C.source_packing_limits.blocks,"strict source packing limits "+side+"/"+i);
  need(process.started===true&&process.exit_code===0&&process.stdout_EOF===true&&process.stderr_EOF===true&&process.stderr_bytes===0&&process.stderr_sha256===empty.sha256,"actual compiler process/EOF "+side+"/"+i);
  need(process.argv.length===1&&process.argv[0].endsWith("/cold/"+side+"/native/toolchain/stack-module-compiler")&&process.cwd.endsWith("/cold/"+side+"/native")&&eq(process.environment,{PATH:""})&&process.timeout_seconds===C.native_tool_timeout_seconds,"original direct argv/cwd/empty PATH/timeout "+side+"/"+i);
  need(pin(process.tool_identity,C.compiler)&&process.input_sha256===unit.source_sha256&&process.input_bytes<=C.limits.source_bytes&&process.stdout_bytes===unit.object_bytes&&process.stdout_sha256===unit.object_sha256,"entire source/tool/object process byte identities "+side+"/"+i);
  need(pin(physical.objects[unit.name],{bytes:unit.object_bytes,sha256:unit.object_sha256})&&pin(compared.get(unit.name+".o"),physical.objects[unit.name])&&pin(compared.get(unit.name+".hepta"),{bytes:process.input_bytes,sha256:unit.source_sha256}),"each physical object and source comparison "+side+"/"+i);
 }
 const link=b.processes[63];runtimeLinkChildren++;
 need(link.name==="link"&&link.started===true&&link.exit_code===0&&link.stdout_EOF===true&&link.stderr_EOF===true&&link.stderr_bytes===0&&link.stderr_sha256===empty.sha256&&link.timeout_seconds===C.native_tool_timeout_seconds,"actual original runtime link/EOF/timeout "+side);
 need(link.argv.length===1&&link.argv[0].endsWith("/cold/"+side+"/native/toolchain/stack-linker-session")&&link.cwd.endsWith("/cold/"+side+"/native")&&eq(link.environment,{PATH:""})&&pin(link.tool_identity,C.linker),"actual qualified linker argv and empty environment "+side);
 need(pin({bytes:link.input_bytes,sha256:link.input_sha256},compared.get("link.request.bin"))&&link.input_bytes<=C.limits.link_bytes&&pin({bytes:link.stdout_bytes,sha256:link.stdout_sha256},image)&&image.bytes<=C.limits.image_bytes,"entire actual link input/output identities and limits "+side);
 need(eq(b.stack,D.stack)&&b.stack.maximum_path_bytes<=C.limits.stack_path_bytes&&b.stack.required_stack_bytes===b.stack.maximum_path_bytes+b.stack.reserved_helper_and_startup_bytes&&b.stack.required_stack_bytes<=C.limits.stack_bytes&&b.stack.reserved_helper_and_startup_bytes===4096,"reported complete stack inspection bounds "+side);
 const owner=manifest.units.find(x=>x.name==="owners"),ownerUnit=b.units.find(x=>x.name==="owners");
 need(owner&&owner.sha256===C.Owner_source.sha256&&ownerUnit.source_sha256===C.Owner_source.sha256&&pin(compared.get("owners.hepta"),C.Owner_source),"same exact Owner input and native source copy "+side);
 const ownerInputs=Object.entries(b.inputs).filter(([path])=>path.endsWith("/source/units/owners.hepta"));need(ownerInputs.length===1&&pin(ownerInputs[0][1],C.Owner_source),"complete actual builder Owner input "+side);
}
need(compilerChildren===126&&runtimeLinkChildren===2,"actual128 runtime children exact");
need(eq(manifests.a,manifests.b)&&B.a.manifest_sha256===B.b.manifest_sha256,"whole two cold manifests equal");
need(D.physical_build_files.a.executable.stat.st_ino!==D.physical_build_files.b.executable.stat.st_ino,"independent actual runtime image inodes");
const frozenOwners=Object.entries(D.complete_source_phase.binding.complete_frozen_partition.complete_files).filter(([path])=>path.endsWith("/owners.hepta"));need(frozenOwners.length===2&&frozenOwners.every(([,row])=>pin(row,C.Owner_source)),"published and newly prepared Owner byte identities");
for(const side of ["a","b"]) {
 const owners=Object.entries(D.complete_partition_files[side].complete_files).filter(([path])=>path.endsWith("/owners.hepta"));need(owners.length===2&&owners.every(([,row])=>pin(row,C.Owner_source)),"entire frozen/source Owner custody "+side);
 for(const phase of ["partition","native"]){const path="cold/processes/"+side+"-"+phase,t=obj(path+"/runner.json"),declared=D.supervised_processes.find(x=>x.side===side&&x.phase===phase);need(declared&&eq(declared.receipt,t),"full independent cold child supervisor receipt "+side+"/"+phase);supervisor(t,path);}
}

let freshLinkerChildren=0;
for(const side of ["a","b"]) {
 const link=obj("streamed-linker/cold-"+side+"/build.json");need(link.status==="PASS_UNPINNED_OBJECT_STREAMED_IMAGE16_BUILD"&&link.all_inputs_unchanged===true&&link.processes.length===4&&pin({bytes:link.native_bytes,sha256:link.native_sha256},C.linker),"complete fresh qualified-candidate linker build "+side);
 need(eq(link.processes.map(x=>x.name),["compile-bootstrap","link-bootstrap","compile-entropy","link-entropy"]),"exact four fresh linker process order "+side);
 for(const process of link.processes){freshLinkerChildren++;need(process.started===true&&process.exit_code===0&&process.timed_out===false&&process.stdout_EOF===true&&process.stderr_EOF===true&&process.stderr_bytes===0&&process.stderr_sha256===empty.sha256,"actual fresh linker child success/EOF "+side+"/"+process.name);}
 need(link.input_bytes===C.limits.link_bytes&&link.application_image_limit===C.limits.image_bytes&&link.stack_bytes===C.limits.stack_bytes,"original streamer input/image/stack boundary "+side);
}
need(freshLinkerChildren===8&&D.complete_qualified_streamed_linker_pair.fresh_candidate_native_children===8&&pin(D.complete_qualified_streamed_linker_pair.native,C.linker)&&D.complete_qualified_streamed_linker_pair.status==="PASS_QUALIFIED_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY","independent fresh linker qualification bound to actual8 children");
const custody=obj("custody/result.json");need(custody.status==="PASS_ATTEMPTED_TOOLCHAIN_INPUT_CUSTODY"&&custody.all_fixed_inputs_unchanged===true&&custody.missing_original_reports.length===0&&eq(custody.complete_fixed_inputs,R.phases[0].complete_fixed_inputs),"entire original after-custody and immutable input rows");
need(eq(Object.keys(custody.original_reports).sort(),["streamed-linker/cold-a","streamed-linker/cold-b","streamed-linker/toolchain"]),"complete three original custody build records");
for(const [path,row]of Object.entries(custody.original_reports)){
 need(pin(row.original,meta.get(path+"/build.json"))&&row.source.endsWith("/"+path+"/build.json"),"complete original custody build bytes and source "+path);
 const original=obj(path+"/build.json");
 need(Number.isSafeInteger(row.attempted_inputs)&&row.attempted_inputs===Object.keys(original.inputs).length,"reported attempted snapshot count equals complete original input table "+path);
 need(row.copied_report&&Number.isSafeInteger(row.copied_report.bytes)&&row.copied_report.bytes>0&&/^[a-f0-9]{64}$/.test(row.copied_report.sha256),"reported complete copied-report identity retained without substituted bytes "+path);
}
const observed=receipt.complete_actual_application_stdout_records,binding=observed.filter(x=>x.value.status==="PASS_CURRENT3884_COMPLETE_SOURCE_TOOL_AND_DOUBLE_COLD_BINDING_ONLY");
need(binding.length===1&&pin(binding[0].value.source,C.candidate)&&binding[0].value.failure===null,"original application same-workspace binding stdout");
for(const side of ["a","b"]){const row=binding[0].value.images[side],physical=D.physical_build_files[side].executable;need(pin(row.identity,image)&&pin(row.complete_build_report,D.original_build_reports[side])&&row.path.endsWith("/cold/"+side+"/native/heptatorch"),"application stdout names exact current whole build/image "+side);for(const [key,value]of Object.entries(physical.stat))need(eq(value,row.physical[key]),"every original physical image field preserved "+side+"/"+key);need(row.physical.st_nlink===1,"application reports one regular image link "+side);}
const reports=observed.filter(x=>x.value.status==="PASS_COMPLETE_PUBLIC16_F32_STEP_BOUNDARY_NATIVE_OBSERVATIONS"||x.value.status==="PASS_COMPLETE_PUBLIC16_STEP_WORD_NATIVE_OBSERVATIONS");
need(reports.length===4&&new Set(reports.map(x=>x.value.profile+"/"+x.value.side)).size===4,"complete four original profile/side stdout reports");
for(const row of reports){const v=row.value;need(["a","b"].includes(v.side)&&["f32step16","f64step16"].includes(v.profile)&&v.cases===16&&v.cycles===128&&v.snapshots===3168&&v.native_case_processes_actual===16&&v.failure===null&&v.failed_cases.length===0,"actual native case stdout population "+v.profile+"/"+v.side);need(v.frames===(v.profile==="f32step16"?12728:12744),"actual frame count "+v.profile+"/"+v.side);}
let previousLine=binding[0].line;const actualCasePIDs=new Set();for(const report of reports){const v=report.value,plan=JSON.parse(input.complete_fixed_inputs[v.profile+"_cases"].raw),rows=receipt.complete64_actual_case_stdout_records.filter(x=>x.line>previousLine&&x.line<report.line);need(rows.length===16,"all sixteen actual case lines before their profile summary "+v.profile+"/"+v.side);for(let i=0;i<16;i++){const row=rows[i].value;need(row.ordinal===i&&row.name===plan.cases[i].name&&row.snapshots===plan.cases[i].expected_snapshot_count&&row.status==="PASS_PUBLIC_NATIVE_OBSERVATION","actual complete case-name/snapshot identity "+v.profile+"/"+v.side+"/"+i);need(Number.isSafeInteger(row.actual_pid)&&row.actual_pid>0&&!actualCasePIDs.has(row.actual_pid),"distinct actual case process "+v.profile+"/"+v.side+"/"+i);actualCasePIDs.add(row.actual_pid);}need(rows.reduce((n,x)=>n+x.value.frames,0)===v.frames&&rows.reduce((n,x)=>n+x.value.snapshots,0)===v.snapshots,"actual per-case totals exactly sum to profile stdout "+v.profile+"/"+v.side);previousLine=report.line;}
need(actualCasePIDs.size===64,"all64 actual native case PIDs distinct");
const comparisons=observed.filter(x=>x.value.status==="PASS_EXACT_FROZEN_PUBLIC12_FIELDS");
need(comparisons.length===4&&comparisons.every(x=>x.value.fields===38016&&x.value.snapshots===3168&&x.value.difference_count===0&&x.value.audit.process_attempts===0&&x.value.audit.Torch_import_attempts===0),"four original comparison stdout observations");
const total=observed.filter(x=>x.value.status==="PASS_CURRENT3884_ORIGINAL_F32STEP16_AND_F64STEP16_ON_BOTH_COLD_IMAGES");
need(total.length===1&&total[0].value.actual_total_native_case_processes===64&&total[0].value.actual_cycles===512&&total[0].value.actual_frames===50944&&total[0].value.actual_snapshots===12672&&total[0].value.actual_public_fields===152064&&total[0].value.complete_failure===null,"exact original aggregate application stdout");
need(receipt.complete64_actual_case_stdout_records.length===64&&receipt.full_archive_received===false&&receipt.application_full_reports_received===false,"full case/archive qualification remains unreceived");
return{schema:"heptatorch.main3884.actual50505218848.complete-native-report-bindings.v1",status:"PASS_COMPLETE_ORIGINAL_NATIVE_REPORT_BINDINGS_AND_APPLICATION_STDOUT_ONLY",check_count:checks.length,complete_checks:checks,complete_fixed_input_identities:Object.fromEntries(Object.entries(input.complete_fixed_inputs).map(([name,row])=>[name,id(row)])),complete_original_report_identities:receipt.complete_original_files.map(x=>({path:x.path,...id(x)})),source:C.candidate,Owner_source:C.Owner_source,actual_two_image_identity:image,reported_physical_images:{a:D.physical_build_files.a.executable,b:D.physical_build_files.b.executable},actual_runtime_compiler_children:compilerChildren,actual_runtime_link_children:runtimeLinkChildren,actual_fresh_streamed_linker_children:freshLinkerChildren,reported_total_runtime_object_bytes:objectBytes,all_original_native_limits:C.limits,original_source_packing_limits:C.source_packing_limits,original_global_source_prediction:C.original_global_source_prediction,reported_stack:D.stack,actual_runtime_ELF_bytes_independently_received:false,actual_stack_bytes_independently_received:false,all80_original_reports_reassembled:true,original_log_chunks_redecoded:false,all128_original_runtime_process_records_cross_bound:true,complete_original_custody_report_records:custody.original_reports,custody_copied_reports_independently_received:false,custody_copy_scope:"Original build reports were fully received. Copied-report identities and attempted-input counts are reported by the complete original custody result; copied-report bodies and snapshot payloads were not independently received.",full_source_checker_reexecuted:false,full_archive_received:false,complete_application_reports_received:false,complete_case_wire_received:false,application_observation_scope:"Original complete stdout records only; numerical comparator and per-case saved-wire bodies have not been received.",complete_actual_application_stdout_records:observed,complete64_actual_case_stdout_records:receipt.complete64_actual_case_stdout_records,new_native_or_Torch_execution:false,original_adam16_failure_requalification:false,runtime_or_full_PyTorch_qualification:false};
}
