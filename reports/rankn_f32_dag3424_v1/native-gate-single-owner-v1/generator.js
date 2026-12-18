function buildCurrent3424SingleOwnerNativeController(originalPacket,gate,sourcePublication,identity,helpers) {
"use strict";
const need=(v,m)=>{if(!v)throw Error("3424 native: "+m)},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const oldns="tools/current_runtime/rankn_f32_leaf_fill_native3394_v1",ns="tools/current_runtime/rankn_f32_dag_single_owner_native3424_v1",oldwf=".github/workflows/hia-rankn-f32-leaf-fill3394-native.yml",wf=".github/workflows/hia-rankn-f32-dag-single-owner3424-native.yml";
const original=Object.fromEntries(originalPacket.files.map(r=>{need(same(identity(r.content),{bytes:r.bytes,sha256:r.sha256}),"original file "+r.path);return[r.path,r.content]}));
const prior=JSON.parse(original[oldns+"/contract.json"]),config=gate.config,candidate={bytes:11231517,sha256:"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"};
need(same(config.candidate,candidate)&&config.namespace==="tools/current_runtime/rankn_f32_dag_partition3424_single_owner_v1","fixed source");
need(config.original_old_units===65&&config.expected_new_units===62&&same(config.original_limits,prior.source_partition_limits),"original source limits");
need(/^[0-9a-f]{40}$/.test(sourcePublication),"source publication");
const plan=JSON.parse(gate.files[config.namespace+"/complete-plan.json"]),checkerPath=config.namespace+"/check.py";
need(same(plan.source,candidate)&&plan.complete_function_count===3424&&plan.units_planned===62&&plan.total_native_defined_functions===3452&&plan.global_exports===3435,"fixed complete plan");
need(typeof gate.files[checkerPath]==="string","whole source checker");
const sourceRows=[...config.parent_parts,...config.candidate_parts,...config.new_component_files,...config.existing_inputs];
need(new Set(sourceRows.map(r=>r.path)).size===sourceRows.length,"unique complete inputs");
const sourcePins=Object.fromEntries(sourceRows.map(r=>[r.path,{bytes:r.bytes,sha256:r.sha256}]));
for(const r of sourceRows)if(Object.hasOwn(gate.files,r.path))need(same(identity(gate.files[r.path]),sourcePins[r.path]),"source pin "+r.path);
sourcePins[checkerPath]=identity(gate.files[checkerPath]);
for(const path of ["tools/current_runtime/source/units/rng03.hepta","tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta","tools/current_runtime/rankn_f32_retain3379_v1/basis-source-checker.py","tools/current_runtime/rankn_f32_retain3379_v1/basis-call-checker.py","tools/current_runtime/rankn_f32_retain3379_v1/basis-ssa-slot-checker.py"])need(same(sourcePins[path],prior.repository_inputs[path]),"original support/parser "+path);
const files={},ledgers={};
function safeLabels(raw){for(const run of raw.match(/[0-9a-f]{32,}/g)||[])need(!run.includes("3394"),"candidate label cannot edit digest");}
function derive(name,edits){const before=original[oldns+"/"+name];need(typeof before==="string","old module");safeLabels(before);let raw=before;const rows=[];for(const e of edits){if(e.before===e.after)continue;const q=helpers.makeEdit(raw,e.before,e.after,e.label);raw=q.output;rows.push(q.row);}const ledger={original:identity(before),current:identity(raw),edits:rows};helpers.whole(before,raw,ledger);ledgers[name]=ledger;files[ns+"/"+name]=raw;return raw;}
const labelEdit={label:"fixed3424 labels and population",before:"3394",after:"3424"};
derive("common.py",[labelEdit,{label:"whole exact3424 HIA candidate",before:'SOURCE = dict(bytes=11128797, sha256="01890199ff35fad722a10f2a169d237a528557966e244493c21b39d7d9d2c103")',after:'SOURCE = dict(bytes=11231517, sha256="a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94")'}]);
const oldCommon=identity(original[oldns+"/common.py"]).sha256,newCommon=identity(files[ns+"/common.py"]).sha256;
for(const name of ["native_build.py","source.py","cold.py","stage.py","run.py","archive.py"]){
 const edits=[];if(original[oldns+"/"+name].includes("3394"))edits.push(labelEdit);
 edits.push({label:"whole changed common dependency",before:oldCommon,after:newCommon});
 if(name==="source.py"){
  for(const object of ["plan","result"])edits.push({label:"complete native definitions "+object,before:object+'["total_native_defined_functions"] == 3422',after:object+'["total_native_defined_functions"] == 3452'});
  for(const object of ["plan","partition","result"])edits.push({label:"complete exports "+object,before:object+'["global_exports"] == 3405',after:object+'["global_exports"] == 3435'});
  edits.push({label:"entire source input roster",before:'result["complete_fixed_inputs"] == 25',after:'result["complete_fixed_inputs"] == '+sourceRows.length});
 }
 derive(name,edits);
}
files[ns+"/native-build-edits.json"]=original[oldns+"/native-build-edits.json"];
const derivation={schema:"heptatorch.current3424.native-controller-source-derivations.v1",parent:"complete reviewed current3394 native controller",complete_parent_derivations:originalPacket.complete_derivations,files:ledgers};
files[ns+"/source-derivations.json"]=JSON.stringify(derivation,null,2)+"\n";
files[ns+"/README.md"]="# Complete single Owner current3424 native build gate\n\nBuild the exact 3,424-function HIA runtime after the single Owner correction to ranknf32dag_run and its caller. The previous complete3424 source and its unit43 native refusal are preserved. The current public147, leaf-fill, opcode69 view and bounded F32 DAG repairs remain present. Source: "+candidate.bytes+" bytes / "+candidate.sha256+".\n\nThe source phase executes the complete production Python composer and both unchanged original source-checking paths. It preserves the original65-unit refusal, all62 complete native units, every original source/object/signature/block/instruction/link/stack limit, fixed compiler/linker identities and independent double-cold process tree. Two fresh builds produce124 complete objects through126 compiler/linker children. Every object, image, manifest, link request, process receipt, argument vector, environment and EOF is retained and compared under the original predicates.\n\nComplete inputs and attempted outputs are archived with original modes and failure conclusions. Proof transport keeps the original payload and total encoded limits.\n\nGenerated application execution, numerical/autograd conformance, accelerators, default runtime replacement and full PyTorch replacement remain independent requirements. Historical3206/3215 runtime qualification is not transferred to this source.\n";
const contract={...prior,schema:"heptatorch.current3424.complete-native-build-contract.v1",source_publication_commit:sourcePublication,workflow_path:wf,candidate,functions:3424,partition_name:config.profile,partition_prefix:config.prefix,source_plan_path:config.namespace+"/complete-plan.json",source_checker_path:checkerPath,partitioner_path:config.namespace+"/partition_portable.py",repository_inputs:sourcePins,local_inputs:{},scope:"Exact corrected single Owner current3424 source and original-budget62-unit double-cold build. Generated application and Torch execution remain separate required gates. No prior runtime qualification is inherited."};
for(const name of Object.keys(prior.local_inputs)){need(typeof files[ns+"/"+name]==="string","all local files");contract.local_inputs[name]=identity(files[ns+"/"+name]);}
files[ns+"/contract.json"]=JSON.stringify(contract,null,2)+"\n";
let workflow=original[oldwf];safeLabels(workflow);const workflowEdits=[];
function edit(before,after,label){if(before===after)return;const q=helpers.makeEdit(workflow,before,after,label);workflow=q.output;workflowEdits.push(q.row);}
edit("3394","3424","fixed source workflow labels");edit(oldns.replace("3394","3424"),ns,"complete controller namespace");edit(oldwf.replace("3394","3424"),wf,"current workflow path");edit("F32FILL3424_ROOT","F32DAG3424_SINGLE_OWNER_ROOT","current root environment");edit("F32FILL3424_ARTIFACT","F32DAG3424_SINGLE_OWNER_ARTIFACT","current archive environment");
edit("hia-current3424-native","hia-current3424-single-owner-native","independent workflow concurrency, artifact and temporary directory labels");
edit("Build exact current3424 HIA runtime twice with original62-unit native gates","Build exact single Owner current3424 HIA runtime twice with original62-unit native gates","explicit corrected source workflow name");
edit(identity(original[oldns+"/contract.json"]).sha256,identity(files[ns+"/contract.json"]).sha256,"whole contract pin");
const oldSparse=JSON.parse(workflow).jobs.native.steps[0].with["sparse-checkout"],sparse=[...Object.keys(sourcePins),ns,wf].join("\n");
edit(JSON.stringify(oldSparse),JSON.stringify(sparse),"all complete source checkout paths");
const preflight=JSON.parse(workflow).jobs.native.steps.find(s=>s.run&&s.run.includes("expected = ")),line=preflight.run.split("\n").find(x=>x.startsWith("expected = "));need(line,"whole original preflight");
const fixedPins=Object.fromEntries(Object.entries(files).filter(([path])=>path.startsWith(ns+"/")).map(([path,raw])=>[path,identity(raw)]));
edit(JSON.stringify(line).slice(1,-1),JSON.stringify("expected = "+JSON.stringify(fixedPins)).slice(1,-1),"whole native preflight map");
const workflowLedger={original:identity(original[oldwf]),current:identity(workflow),edits:workflowEdits};helpers.whole(original[oldwf],workflow,workflowLedger);
const parsed=JSON.parse(workflow);need(parsed.jobs.native["timeout-minutes"]===360&&parsed.permissions.contents==="read"&&parsed.concurrency["cancel-in-progress"]===false,"original workflow policy");need(parsed.jobs.native.steps.length===JSON.parse(original[oldwf]).jobs.native.steps.length,"all original stages");files[wf]=workflow;
return {schema:"heptatorch.current3424.complete-native-controller-construction.v1",namespace:ns,files,contract,source_config:config,source_input_count:sourceRows.length,derivations:derivation,workflow_derivation:workflowLedger,complete_original_controller_files:originalPacket.files,qualification:"HOLD",Python_executed:false,native_executed:false,application_executed:false,Torch_executed:false};
}