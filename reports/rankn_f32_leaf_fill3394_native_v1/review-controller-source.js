function reviewNative3394Whole(original,current,ledger,identity) {
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const need=(v,m)=>{if(!v)throw Error("independent native3394 whole: "+m)};
 const positions=(s,q)=>{need(typeof q==="string"&&q.length>0,"nonempty fragment");const a=[];let i=0;while((i=s.indexOf(q,i))>=0){a.push(i);i++;}return a};
 need(same(identity(original),ledger.original)&&same(identity(current),ledger.current),"complete endpoints");
 let globalForward=original,coordinateForward=original;
 const stages=[];
 for(const e of ledger.edits){
  need(same(identity(globalForward),e.input)&&coordinateForward===globalForward,"input stage "+e.label);
  need(same(positions(globalForward,e.before),e.positions)&&e.positions.length===e.count,"all forward positions "+e.label);
  globalForward=globalForward.split(e.before).join(e.after);
  for(const at of [...e.positions].reverse()){
   need(coordinateForward.slice(at,at+e.before.length)===e.before,"forward exact context");
   coordinateForward=coordinateForward.slice(0,at)+e.after+coordinateForward.slice(at+e.before.length);
  }
  need(globalForward===coordinateForward&&same(identity(globalForward),e.output),"both whole forward stages");
  need(same(positions(globalForward,e.after),e.inverse_positions),"all inverse positions");
  stages.push({label:e.label,count:e.count,input:e.input,output:e.output,forward:true});
 }
 need(globalForward===current&&coordinateForward===current,"both whole final forward results");
 let globalInverse=current,coordinateInverse=current;
 for(const e of [...ledger.edits].reverse()){
  need(globalInverse===coordinateInverse&&same(identity(globalInverse),e.output),"inverse whole input");
  need(same(positions(globalInverse,e.after),e.inverse_positions),"inverse complete match set");
  globalInverse=globalInverse.split(e.after).join(e.before);
  for(const at of [...e.inverse_positions].reverse()){
   need(coordinateInverse.slice(at,at+e.after.length)===e.after,"inverse exact context");
   coordinateInverse=coordinateInverse.slice(0,at)+e.before+coordinateInverse.slice(at+e.after.length);
  }
  need(globalInverse===coordinateInverse&&same(identity(globalInverse),e.input),"both inverse stages");
 }
 need(globalInverse===original&&coordinateInverse===original,"both complete original-source inverses");
 return{original:identity(original),current:identity(current),edit_count:ledger.edits.length,occurrences:ledger.edits.reduce((n,e)=>n+e.count,0),stages,complete_global_forward:true,complete_coordinate_forward:true,complete_global_inverse:true,complete_coordinate_inverse:true};
}

function reviewNative3394Workflow(old,current,files,contract,identity) {
 const need=(v,m)=>{if(!v)throw Error("independent native3394 workflow: "+m)};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const ns="tools/current_runtime/rankn_f32_leaf_fill_native3394_v1",wf=contract.workflow_path;
 need(same(current.permissions,old.permissions)&&same(current.permissions,{contents:"read"}),"original read-only permission");
 need(current.concurrency["cancel-in-progress"]===false&&old.concurrency["cancel-in-progress"]===false,"no cancellation");
 need(same(current.on.push.branches,old.on.push.branches)
      &&same(current.on.push.paths,[ns+"/**",wf])&&same(current.on.workflow_dispatch,{}),"single scoped push and manual trigger");
 const job=current.jobs.native,original=old.jobs.native;
 need(Object.keys(current.jobs).length===1&&job["runs-on"]===original["runs-on"]&&job["timeout-minutes"]===original["timeout-minutes"]&&job["timeout-minutes"]===360,"same single runner and workflow timeout");
 need(!Object.hasOwn(job,"env")&&same(job.defaults,original.defaults),"original shell; no invalid job runner.temp context");
 const steps=job.steps;
 need(steps.length===13&&original.steps.length===13,"all thirteen declared steps, including complete failure archiving");
 const checkout="actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803";
 for(const i of [0,1,2])need(steps[i].uses===checkout&&steps[i].with["persist-credentials"]===false&&steps[i].with["fetch-depth"]===1,"original fixed checkout "+i);
 const sparse=steps[0].with["sparse-checkout"].split("\n");
 need(steps[0].with["sparse-checkout-cone-mode"]===false
      &&same(sparse,[...Object.keys(contract.repository_inputs),ns,wf])&&new Set(sparse).size===28,"all26 source paths plus local namespace and workflow");
 need(same(steps[1],original.steps[1])&&same(steps[2],original.steps[2]),"both complete fixed old checkouts byte-equivalent as parsed objects");
 const baseRows=steps[1].with["sparse-checkout"].trimEnd().split("\n").map(s=>s.replace(/^\//,"")).sort();
 need(same(baseRows,Object.keys(contract.base_inputs).sort())&&baseRows.length===215,"all215 fixed original files selected");
 need(steps[1].with.ref===contract.baseline_commit&&steps[2].with.ref===contract.upstream_commit,"fixed baseline/upstream commits");
 const preflight=steps[3].run,expectedLines=preflight.split("\n").filter(s=>s.startsWith("expected = "));
 need(expectedLines.length===1,"one complete preflight map");
 const pins=JSON.parse(expectedLines[0].slice("expected = ".length));
 const allLocal=Object.fromEntries(Object.keys(files).filter(p=>p.startsWith(ns+"/")).map(p=>[p,identity(files[p])]));
 need(same(pins,allLocal)&&Object.keys(pins).length===11,"all eleven local files fully pinned, contract included");
 const oldPreflight=original.steps[3].run.replace(/^expected = .*$/m,"expected = <WHOLE-PIN-MAP>").split("3392").join("3394");
 need(preflight.replace(/^expected = .*$/m,"expected = <WHOLE-PIN-MAP>")===oldPreflight,"whole original CPython/canonical/stable-file preflight retained");
 const root="$"+"{{ runner.temp }}/hia-current3394-native",archive="$"+"{{ runner.temp }}/hia-current3394-native-artifact";
 const phases=["source","toolchain","linker32","linker16","cold","custody"];
 const phaseRows=[];
 for(let n=0;n<phases.length;n++){
  const s=steps[4+n],phase=phases[n];
  need(same(s.env,{F32FILL3394_ROOT:root,F32FILL3394_ARTIFACT:archive}),"exact step-local paths "+phase);
  const command='set -euo pipefail\nulimit -s 8192\npython3.12 -I -S -B '+ns+'/run.py --phase '+phase+' --base "$GITHUB_WORKSPACE/.toolchain/public32-fixed-base" --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --root "$F32FILL3394_ROOT"\n';
  need(s.run===command,"whole preserved controller argv "+phase);
  need(phase==="custody"?s.if==="always()":!Object.hasOwn(s,"if"),"original phase success/failure sequencing");
  phaseRows.push({phase,whole_command_identity:identity(s.run),whole_environment:s.env,always:s.if==="always()"});
 }
 need(same(steps[10].env,{F32FILL3394_ROOT:root,F32FILL3394_ARTIFACT:archive})&&steps[10].if==="always()","archive on every attempted outcome");
 const archiveCommand='set -euo pipefail\nulimit -s 8192\npython3.12 -I -S -B '+ns+'/archive.py --base "$GITHUB_WORKSPACE/.toolchain/public32-fixed-base" --root "$F32FILL3394_ROOT" --output "$F32FILL3394_ARTIFACT" --contract-sha256 '+identity(files[ns+"/contract.json"]).sha256+'\n';
 need(steps[10].run===archiveCommand,"whole archive command, separate output and exact contract pin");
 const upload=steps[11];
 need(upload.uses===original.steps[11].uses&&upload.uses==="actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"
      &&upload.id==="evidence"&&upload.if==="always()"&&upload.with.path===archive+"/"
      &&upload.with["if-no-files-found"]==="error"&&upload.with["include-hidden-files"]===true
      &&upload.with["retention-days"]===30&&upload.with["compression-level"]===6,"original complete artifact upload settings and runner context path");
 need(steps[12].if==="always()"&&same(steps[12].env,original.steps[12].env)
      &&steps[12].run===original.steps[12].run.split("3392").join("3394"),"whole official artifact identity receipt unchanged except source label");
 return{declared_steps:13,original_declared_steps:13,timeout_minutes:360,contents_permission:"read",
  cancel_in_progress:false,source_sparse_paths:sparse,original_base_sparse_count:215,
  complete_preflight_pins:pins,preflight_source_only_checked:true,phase_commands:phaseRows,
  archive_command:identity(archiveCommand),upload_settings:upload.with,artifact_action:upload.uses,
  all_original_step_order_preserved:true,original_checkout_and_preflight_guards_preserved:true,
  source_retry_or_native_run_triggered_by_review:false};
}

function reviewNative3394Interfaces(original,current,ons,ns,gate,contract,identity) {
 const need=(v,m)=>{if(!v)throw Error("independent native3394 interface: "+m)};
 const oldCommon=identity(original[ons+"/common.py"]).sha256,newCommon=identity(current[ns+"/common.py"]).sha256;
 const oldSource='SOURCE = dict(bytes=11120421, sha256="6de5aee85232dcce0c897e092f9e3a1143e74466201894a283e2b6a3292a901f")';
 const newSource='SOURCE = dict(bytes=11128797, sha256="01890199ff35fad722a10f2a169d237a528557966e244493c21b39d7d9d2c103")';
 const modules=[];
 for(const name of ["common.py","native_build.py","source.py","cold.py","stage.py","run.py","archive.py"]){
  const before=original[ons+"/"+name];
  for(const digest of before.match(/[0-9a-f]{32,}/g)||[])need(!digest.includes("3392"),"whole digest not renamed "+name);
  let expected=before.split("3392").join("3394");
  if(name==="common.py")expected=expected.replace(oldSource,newSource);
  else expected=expected.split(oldCommon).join(newCommon);
  if(name==="source.py"){
   for(const object of ["plan","result"])expected=expected.replace(object+'["total_native_defined_functions"] == 3420',object+'["total_native_defined_functions"] == 3422');
   for(const object of ["plan","partition","result"])expected=expected.replace(object+'["global_exports"] == 3403',object+'["global_exports"] == 3405');
   expected=expected.replace('result["complete_fixed_inputs"] == 22','result["complete_fixed_inputs"] == 25');
  }
  need(expected===current[ns+"/"+name],"entire module equals only permitted source identity/count/label/dependency substitutions "+name);
  modules.push({name,original:identity(before),current:identity(expected),only_explicit_metadata_and_dependency_changes:true});
 }
 const producer=gate.files[contract.source_checker_path],consumer=current[ns+"/source.py"];
 const fields=[
  ["status",'status="PASS_ACTUAL_PYTHON3394_COMPOSITION_AND62_UNIT_SOURCE_PARTITION"','result["status"] == "PASS_ACTUAL_PYTHON3394_COMPOSITION_AND62_UNIT_SOURCE_PARTITION"'],
  ["source","source=pin(composed)",'result["source"] == common.SOURCE'],
  ["source_functions","source_functions=3394",'result["source_functions"] == 3394'],
  ["complete_fixed_inputs",'complete_fixed_inputs=CONFIG["fixed_input_count"]','result["complete_fixed_inputs"] == 25'],
  ["all_complete_inputs_unchanged","all_complete_inputs_unchanged=True",'result["all_complete_inputs_unchanged"] is True'],
  ["original_Python_executed","original_Python_executed=True",'result["original_Python_executed"] is True'],
  ["all3394_original_block_SSA_and_call_gates_executed","all3394_original_block_SSA_and_call_gates_executed=True",'result["all3394_original_block_SSA_and_call_gates_executed"] is True'],
  ["original_object_limit","original_object_limit=64",'result["original_object_limit"] == 64'],
  ["total_native_defined_functions","total_native_defined_functions=3422",'result["total_native_defined_functions"] == 3422'],
  ["global_exports","global_exports=3405",'result["global_exports"] == 3405'],
  ["native_executed","native_executed=False",'result["native_executed"] is False'],
  ["native_or_numerical_qualification","native_or_numerical_qualification=False",'result["native_or_numerical_qualification"] is False']
 ];
 const bindings=fields.map(([field,producerText,consumerText])=>{
  need(producer.includes(producerText)&&consumer.includes(consumerText),"producer/consumer field "+field);
  return{field,complete_producer_expression:producerText,complete_consumer_expression:consumerText};
 });
 const reportStart=producer.indexOf('result = dict(schema="heptatorch.current3394.original-python-composition-and-partition.v1"');
 const reportEnd=producer.indexOf('\n    write(output / "result.json", encode(result))',reportStart);
 need(reportStart>=0&&reportEnd>reportStart,"complete actual producer result statement");
 const reportStatement=producer.slice(reportStart,reportEnd);
 need(reportStatement.includes('actual62_partition=dict(process=packed_process, complete_original_report=partition')
      &&reportStatement.includes('independent_source_check=dict(process=check_process, complete_original_report=checked_report)'),"both whole reports actually produced");
 need(consumer.includes('result["actual62_partition"]["complete_original_report"] == partition')
      &&consumer.includes('independent == result["independent_source_check"]["complete_original_report"]')
      &&consumer.includes('independent["limits"] == contract["source_partition_limits"]')
      &&consumer.includes('independent["profile"] == contract["partition_name"]'),"whole report equality, exact profile and unchanged limits");
 need(consumer.includes('directory / "packed62/partition.json"')&&consumer.includes('directory / "independent-source-check/build.json"')
      &&consumer.includes('directory / "composed.hepta"')&&producer.includes('write(output / "result.json", encode(result))'),"whole output file names");
 const cold=current[ns+"/cold.py"],run=current[ns+"/run.py"],archive=current[ns+"/archive.py"],builder=current[ns+"/native_build.py"];
 need(cold.includes('old.check_receipt, SOURCE_MODULE.check_partition, old.check_native')
      &&cold.includes('for side in ("a", "b"):')
      &&cold.includes('len(report["processes"]) == 63')
      &&cold.includes('total == contract["expected_application_compiler_linker_children"] == 126')
      &&cold.includes('independently_produced_objects=124'),'unchanged original two-cold checks and complete census');
 need(cold.includes('row["environment"] == {"PATH": ""}')&&cold.includes('row["timeout_seconds"] == 120')
      &&cold.includes('receipt["timeout_seconds"] == contract["outer_phase_timeout_seconds"] == 1800')
      &&run.includes('contract["original_toolchain_phase_timeout_seconds"] == 600'),"original argv/env/budgets");
 need(builder.includes('original_module.LIMITS == contract["limits"]')
      &&builder.includes('recorded = common.apply_edits(derived, ledger)')
      &&builder.includes('result = implementation.main(forwarded)'),"entire original image16 implementation, exact ledger and actual argv");
 need(archive.includes('need(len(raw) <= 1048576, "bounded whole native proof payload")')
      &&archive.includes('need(total <= 4194304, "complete native proof inline budget")')
      &&archive.includes('index * 16384:(index + 1) * 16384')
      &&archive.includes('earlier_failure_conclusions_changed=False')
      &&archive.includes('raw == original and identity(raw) == row["identity"]'),"all original archive/proof bounds and whole byte readback");
 return{whole_permitted_module_changes:modules,source_fields:bindings,complete_actual_producer_result_statement:reportStatement,
  source_checker:identity(producer),native_source_receiver:identity(consumer),
  complete_partition_report_and_all_eight_source_fields_preserved:true,
  independent_builder_profile_and_source_limits_bound:true,
  original_native_checker_and_process_checker_called_directly:true,
  original_argument_recording_and_real_image16_main_preserved:true,
  original_children_per_cold:63,total_children:126,independent_objects:124,
  source_member_raw_limit:1048576,total_proof_encoded_limit:4194304,chunk_text_limit:16384,
  Python_or_native_execution_performed_by_this_review:false};
}

function reviewNative3394Controller(packet,publishedGate,originalFiles,publishedFiles,identity) {
 "use strict";
 const need=(v,m)=>{if(!v)throw Error("independent native3394 controller: "+m)};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const keys=v=>Object.keys(v).sort(),seteq=(a,b)=>same([...a].sort(),[...b].sort());
 const ns="tools/current_runtime/rankn_f32_leaf_fill_native3394_v1";
 const ons="tools/current_runtime/rankn_graph147_native_v1";
 const wf=".github/workflows/hia-rankn-f32-leaf-fill3394-native.yml";
 const owf=".github/workflows/hia-rankn-graph147-native.yml";
 need(packet.source_publication==="c9673bc5c7275a29fea2925eea61702ebc3fcc8a","fixed source publication");
 need(same(packet.source,{bytes:11128797,sha256:"01890199ff35fad722a10f2a169d237a528557966e244493c21b39d7d9d2c103"}),"exact complete source");
 need(same(identity(packet.complete_generator),{bytes:9272,sha256:"8bf57e13a6b294af21b884c6b6c818d0d84668bbfe15a58b05991e0b266a63df"}),"entire generator");
 need(same(identity(packet.complete_edit_helper),{bytes:2201,sha256:"67a8b6a835688a743c28bc897a81fae3531d63542afbd2c91cc58fbe7a9293cc"}),"entire helper");
 need(same(packet.complete_source_gate.config,publishedGate.config)
      &&same(packet.complete_source_gate.files,publishedGate.files),"independently constructed published source gate, all nine files");
 const original=Object.fromEntries(packet.complete_original_packet.files.map(r=>{need(same(identity(r.content),{bytes:r.bytes,sha256:r.sha256}),"complete original packet pin "+r.path);return[r.path,r.content]}));
 const current=Object.fromEntries(packet.files.map(r=>{need(same(identity(r.content),{bytes:r.bytes,sha256:r.sha256}),"complete current packet pin "+r.path);return[r.path,r.content]}));
 const originalPaths=keys(original).filter(path=>path.startsWith(ons+"/")||path===owf);
 need(originalPaths.length===12&&seteq(keys(originalFiles),originalPaths),"all twelve actual3392 controller files");
 const actualOld=[];
 for(const path of originalPaths){need(originalFiles[path]===original[path],"entire fresh actual3392 file "+path);actualOld.push({path,...identity(originalFiles[path])});}
 const generated=new Function(packet.complete_generator+"\nreturn buildCurrent3394NativeController;")()(
  packet.complete_original_packet,publishedGate,packet.source_publication,identity,
  new Function(packet.complete_edit_helper+"\nreturn wholeEditHelpers;")()(identity));
 need(keys(current).length===12&&seteq(keys(current),keys(generated.files)),"all twelve generated files");
 const regenerated=[];
 for(const path of keys(current)){need(current[path]===generated.files[path],"whole generator output "+path);regenerated.push({path,...identity(current[path]),whole_bytes_equal:true});}
 need(same(packet.complete_source_derivations,generated.derivations)
      &&same(packet.complete_workflow_derivation,generated.workflow_derivation),"all complete supplied ledgers reproduced");
 const sourceLedgerResults={},names=["common.py","native_build.py","source.py","cold.py","stage.py","run.py","archive.py"];
 need(seteq(keys(generated.derivations.files),names),"seven whole production modules");
 for(const name of names)sourceLedgerResults[name]=reviewNative3394Whole(original[ons+"/"+name],current[ns+"/"+name],generated.derivations.files[name],identity);
 need(Object.values(sourceLedgerResults).reduce((n,r)=>n+r.edit_count,0)===19,"nineteen complete module transactions");
 const workflowLedger=reviewNative3394Whole(original[owf],current[wf],generated.workflow_derivation,identity);
 need(workflowLedger.edit_count===8,"eight complete workflow transactions");
 need(current[ns+"/native-build-edits.json"]===original[ons+"/native-build-edits.json"],"complete original argument recording ledger unchanged");
 need(same(generated.derivations.complete_parent_derivations,packet.complete_original_packet.complete_derivations),"complete historical derivation unchanged");
 const prior=JSON.parse(original[ons+"/contract.json"]),contract=JSON.parse(current[ns+"/contract.json"]),config=publishedGate.config;
 need(seteq(keys(prior),keys(contract)),"no omitted or extra contract fields");
 const mutable=["schema","source_publication_commit","workflow_path","candidate","functions","partition_name","partition_prefix","source_plan_path","source_checker_path","partitioner_path","repository_inputs","local_inputs","scope"];
 const immutable={};
 for(const name of keys(prior))if(!mutable.includes(name)){need(same(prior[name],contract[name]),"unchanged original contract "+name);immutable[name]=contract[name];}
 need(contract.schema==="heptatorch.current3394.complete-native-build-contract.v1"
      &&contract.source_publication_commit===packet.source_publication&&contract.workflow_path===wf
      &&same(contract.candidate,packet.source)&&contract.functions===3394,"new fixed source contract");
 need(contract.partition_name===config.profile&&contract.partition_prefix===config.prefix
      &&contract.source_plan_path===config.namespace+"/complete-plan.json"
      &&contract.source_checker_path===config.namespace+"/check.py"
      &&contract.partitioner_path===config.namespace+"/partition_portable.py","exact source CLI paths/profile");
 const rows=[...config.parent_parts,...config.candidate_parts,...config.new_component_files,...config.existing_inputs];
 need(rows.length===config.fixed_input_count&&rows.length===25&&new Set(rows.map(r=>r.path)).size===25,"all unique source inputs");
 const repository=Object.fromEntries(rows.map(r=>[r.path,{bytes:r.bytes,sha256:r.sha256}]));
 repository[contract.source_checker_path]=identity(publishedGate.files[contract.source_checker_path]);
 need(same(repository,contract.repository_inputs)&&keys(repository).length===26,"entire twenty-six source repository pin map");
 const local={};need(seteq(keys(contract.local_inputs),keys(prior.local_inputs))&&keys(contract.local_inputs).length===10,"same ten local input names");
 for(const name of keys(contract.local_inputs)){need(same(identity(current[ns+"/"+name]),contract.local_inputs[name]),"complete local pin "+name);local[name]=contract.local_inputs[name];}
 need(keys(contract.base_inputs).length===215&&same(contract.base_inputs,prior.base_inputs),"all215 original full input pins unchanged");
 const material=keys(repository).filter(path=>!path.includes("/aggregate.part-"));
 need(material.length===18&&seteq(keys(publishedFiles),material),"all18 fresh nonaggregate published sources");
 const published=[];
 for(const path of material){need(same(identity(publishedFiles[path]),repository[path]),"fresh publication whole pin "+path);if(Object.hasOwn(publishedGate.files,path))need(publishedFiles[path]===publishedGate.files[path],"entire source gate publication "+path);published.push({path,...identity(publishedFiles[path]),whole_bytes_checked:true});}
 const plan=JSON.parse(publishedGate.files[contract.source_plan_path]);
 need(same(plan.source,packet.source)&&plan.complete_function_count===3394&&plan.units_planned===62
      &&plan.total_native_defined_functions===3422&&plan.global_exports===3405
      &&plan.unit_roster.length===62&&plan.manifest.units.length===62,"complete fixed source plan census");
 const coldPath="tools/current_runtime/scoped_main_typed_triangle_cold_v1/cold.py";
 need(same(identity(packet.complete_original_packet.whole_original_cold_module),contract.base_inputs[coldPath]),"whole original cold checker source");
 const bridge={compiler:contract.compiler,linker:contract.linker,limits:contract.limits,source_partition_limits:contract.source_partition_limits,
  cold_builds:contract.cold_builds,units:contract.units,application_compiler_linker_children:contract.expected_application_compiler_linker_children,
  native_tool_timeout_seconds:contract.native_tool_timeout_seconds,outer_phase_timeout_seconds:contract.outer_phase_timeout_seconds,original_toolchain_phase_timeout_seconds:contract.original_toolchain_phase_timeout_seconds};
 need(bridge.cold_builds===2&&bridge.units===62&&bridge.application_compiler_linker_children===126
      &&bridge.native_tool_timeout_seconds===120&&bridge.outer_phase_timeout_seconds===1800&&bridge.original_toolchain_phase_timeout_seconds===600,"original native process census and budgets");
 const wfReport=reviewNative3394Workflow(JSON.parse(original[owf]),JSON.parse(current[wf]),current,contract,identity);
 const interfaceReport=reviewNative3394Interfaces(original,current,ons,ns,publishedGate,contract,identity);
 return{schema:"heptatorch.current3394.independent-native-controller-source-review.v1",
  status:"PASS_SOURCE_ONLY_CURRENT3394_NATIVE_CONTROLLER_REVIEW",
  candidate:packet.source,source_publication:packet.source_publication,
  complete_generated_files:regenerated,complete_actual3392_source_files:actualOld,
  complete_published_source_files:published,complete_source_module_derivations:sourceLedgerResults,
  complete_workflow_derivation:workflowLedger,unchanged_original_contract_fields:immutable,
  complete_local_pins:local,complete_repository_pins:repository,source_input_count:25,repository_input_count:26,
  base_input_count:215,local_input_count:10,workflow_preflight_pin_count:11,
  native_build_census:bridge,actual3394_source_producer_interface:interfaceReport,workflow:wfReport,
  generator_complete_output_bytes_equal:true,all_original_native_and_source_limits_unchanged:true,
  complete_original_argument_recording_ledger_unchanged:true,complete_historical_derivation_unchanged:true,
  original_check_native_and_check_receipt_imported_without_edits:true,whole_source_reparse_repeated:false,
  Python_executed:false,native_executed:false,application_executed:false,Torch_executed:false,
  historical_success_transferred:false,qualification:"HOLD"};
}
