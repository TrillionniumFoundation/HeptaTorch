function reviewOriginal35FinalCompositionRepair(input,U,G,T){
"use strict";
const checks=[];
function need(value,label,detail){checks.push({index:checks.length,label,pass:!!value,...(detail===undefined?{}:{detail})});if(!value)throw Error("Original35 four-source SOURCE review: "+label);}
function eq(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object")return false;if(Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return JSON.stringify(ak)===JSON.stringify(bk)&&ak.every(k=>eq(a[k],b[k]));}
function id(raw){return{blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)};}
function defs(raw){const matches=[...raw.matchAll(/^def ([A-Za-z_]\w*)\(/gm)],out={};for(let i=0;i<matches.length;i++){const end=i+1<matches.length?matches[i+1].index:raw.length;out[matches[i][1]]=raw.slice(matches[i].index,end).trimEnd();}return out;}
const {stage1:s1,stage2:s2,stage3:s3,stage4:s4}=input.stages;
const all=[...s1.complete_derivations,s2.coordinator,...s3.complete_derivations,...s4.complete_derivations];
const map=Object.fromEntries(all.map(row=>[row.path,row]));
need(all.length===19&&Object.keys(map).length===19,"nineteen unique before/after production paths");
need(input.manifest.production.length===19,"full source manifest lists all nineteen exact pairs");
for(const row of all){
 need(eq(id(row.complete_before),row.before)&&eq(id(row.complete_after),row.after),"whole source pair "+row.path);
 const declared=input.manifest.production.find(x=>x.path===row.path);
 need(eq(declared,{path:row.path,before:row.before,after:row.after}),"frozen manifest source pair "+row.path);
 let raw=row.complete_before;
 for(const e of row.complete_edits){need(e.before&&e.before!==e.after&&raw.indexOf(e.before)===e.character_offset&&raw.lastIndexOf(e.before)===e.character_offset&&T.encode(raw.slice(0,e.character_offset)).length===e.byte_offset&&eq(U.identity(raw),e.complete_input),"complete unique forward input "+row.path+"/"+e.label);raw=raw.slice(0,e.character_offset)+e.after+raw.slice(e.character_offset+e.before.length);need(eq(U.identity(raw),e.complete_output),"entire forward output "+row.path+"/"+e.label);}
 need(raw===row.complete_after,"entire forward successor "+row.path);
 for(const e of row.complete_edits.slice().reverse()){need(eq(U.identity(raw),e.complete_output)&&raw.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"complete inverse input "+row.path+"/"+e.label);raw=raw.slice(0,e.character_offset)+e.before+raw.slice(e.character_offset+e.after.length);need(eq(U.identity(raw),e.complete_input),"complete inverse output "+row.path+"/"+e.label);}
 need(raw===row.complete_before&&row.whole_forward===true&&row.whole_reverse===true&&row.whole_second_forward===true,"whole beforeimage and full inverse flags "+row.path);
}
const GEN="tools/current_runtime/main3908_generator131_v1/",EX="tools/current_runtime/main3908_original35_execution_v1/",Q="tools/current_runtime/main3908_original35_qualification_v1/",COORD="tests/main3908_original35_candidate_v1/coordinator-contract.json";
const common=map[GEN+"common.py"],before=defs(common.complete_before),after=defs(common.complete_after);
need(eq(Object.keys(before),Object.keys(after)),"all original common definitions retained");
for(const name of Object.keys(before))if(name!=="actual_source_gate")need(before[name]===after[name],"whole original common helper unchanged "+name);
const change=common.complete_edits[0];
need(common.complete_edits.length===1&&change.before.startsWith('    need(set(composition["complete_sources"]) == {"owners", "probe", "joint"},'),"original exact three-source failing predicate preserved");
const originalTriple='    need(identity(sources["owners"]) == spec["Owner_source"]\n         and identity(sources["probe"]) == spec["original_probe"]\n         and identity(sources["joint"]) == result["joint_source"]\n         == check["joint_source"] == plan["joint_source"], "fixed complete original source identities")\n';
need(change.before.includes(originalTriple)&&change.after.includes(originalTriple),"whole original three-source identity conjunction unchanged");
const actual=JSON.parse(input.context.composition.raw),result=JSON.parse(input.context.composition_result.raw),sourceCheck=JSON.parse(input.context.composition_source.raw);
const spec=JSON.parse(map[GEN+"contract.json"].complete_after);
const sourceRoles=Object.keys(actual.complete_sources).sort();
need(eq(sourceRoles,["frozen_probe","joint","owners","probe"]),"actual final producer has exactly four roles");
need(!eq(sourceRoles,["joint","owners","probe"]),"preserved original three-role predicate rejects this complete actual report");
need(result.complete_reports["composition.json"].sha256===input.context.composition.pin.sha256&&result.complete_reports["source-check.json"].sha256===input.context.composition_source.pin.sha256,"actual whole result binds composition and source check");
const producer=input.context.producer.raw;
const insert='    ledger["complete_sources"]["frozen_probe"] = {\n        "identity": C.identity(frozen), "complete_text": frozen.decode("ascii")}';
need(producer.includes(insert)&&producer.indexOf(insert)<producer.indexOf('    C.write(output / "composition.json", ledger)')&&producer.includes('    ledger["original_four_probe_name_edits"] = rename_edits'),"complete producer appends frozen source and edit ledger before writing composition");
need(producer.includes('    old, new = b"putw", b"cg_putw"')&&producer.includes('len(matches) == frozen.count(old) == 4 and new not in frozen'),"original final producer requires exactly four original names");
function boundary(value,original=false){
 function test(v,label){if(!v)throw Error(label);}
 test(eq(Object.keys(value.complete_sources).sort(),original?["joint","owners","probe"]:["frozen_probe","joint","owners","probe"]),"exact source roles");
 if(original)return;
 test(value.schema==="heptatorch.main3908.generator-probe64.composition.v1"&&value.source_only===true&&value.native_qualification==="HOLD","final schema and source-only state");
 const raw={};
 for(const [role,row] of Object.entries(value.complete_sources)){test(eq(Object.keys(row).sort(),["complete_text","identity"]),"exact row fields");test(typeof row.complete_text==="string"&&/^[\x00-\x7f]*$/.test(row.complete_text),"strict ASCII whole source");test(eq(U.identity(row.complete_text),row.identity),"complete source identity");raw[role]=row.complete_text;}
 test(eq(U.identity(raw.owners),spec.Owner_source)&&eq(U.identity(raw.probe),spec.original_probe)&&eq(U.identity(raw.joint),result.joint_source)&&eq(result.joint_source,sourceCheck.joint_source),"original owners/probe/joint predicate");
 test(eq(U.identity(raw.frozen_probe),{bytes:spec.original_generator.frozen_probe.bytes,sha256:spec.original_generator.frozen_probe.sha256}),"original frozen manifest identity");
 const frozen=raw.frozen_probe,matches=[...frozen.matchAll(/(?<![A-Za-z_0-9])putw(?![A-Za-z_0-9])/g)];
 test(matches.length===4&&frozen.split("putw").length-1===4&&!frozen.includes("cg_putw"),"exact four names");
 const edits=matches.map((m,i)=>({before_start:m.index,before_end:m.index+4,after_start:m.index+3*i,after_end:m.index+3*i+7,before:"putw",after:"cg_putw"}));
 test(eq(value.original_four_probe_name_edits,edits)&&frozen.split("putw").join("cg_putw")===raw.probe&&raw.probe.split("cg_putw").join("putw")===frozen,"complete rename coordinates and both whole inverses");
 return Object.fromEntries(Object.entries(raw).map(([k,v])=>[k,U.identity(v)]));
}
let oldError;try{boundary(actual,true);}catch(e){oldError=e.message;}need(oldError==="exact source roles","original actual rejection is reproduced only as a pure source model");
const accepted=boundary(actual);for(const role of sourceRoles)need(eq(accepted[role],actual.complete_sources[role].identity),"all complete original bytes independently bound "+role);
const controls=[];
function negative(label,mutate){const changed=JSON.parse(JSON.stringify(actual));mutate(changed);let error=null;try{boundary(changed);}catch(e){error={name:e.name,message:e.message};}need(error!==null,"NON_NATIVE concrete boundary rejection "+label);controls.push({label,scope:"NON_NATIVE_SAVED_SOURCE_DATA_ONLY",whole_mutated_input:U.identity(JSON.stringify(changed)),rejected:true,complete_error:error});}
negative("unknown final producer schema",x=>x.schema+=".unknown");
negative("source-only flag changed",x=>x.source_only=false);
negative("unearned native status",x=>x.native_qualification="PASS");
negative("missing complete frozen probe",x=>delete x.complete_sources.frozen_probe);
negative("unlisted complete source role",x=>x.complete_sources.extra=x.complete_sources.probe);
negative("unlisted embedded row field",x=>x.complete_sources.owners.extra=true);
negative("wrong complete frozen-probe identity",x=>x.complete_sources.frozen_probe.identity.bytes++);
negative("changed frozen bytes with a self-consistent local identity",x=>{x.complete_sources.frozen_probe.complete_text+="\n";x.complete_sources.frozen_probe.identity=U.identity(x.complete_sources.frozen_probe.complete_text);});
negative("omitted fourth exact original rename",x=>x.original_four_probe_name_edits.pop());
negative("wrong final rename coordinate",x=>x.original_four_probe_name_edits[3].after_start++);
negative("changed complete probe inverse with a self-consistent local identity",x=>{x.complete_sources.probe.complete_text+="\n";x.complete_sources.probe.identity=U.identity(x.complete_sources.probe.complete_text);});
negative("wrong complete original joint identity",x=>x.complete_sources.joint.identity.sha256="0".repeat(64));
for(const name of ["preparation.py","preparation_readback.py","bridge.py","source.py","run.py","check_source.py"]){const row=map[GEN+name];need(row.complete_edits.length===1&&row.complete_before.replace(common.before.sha256,common.after.sha256)===row.complete_after,"complete Generator bootstrap-only source "+name);need(eq(defs(row.complete_before),defs(row.complete_after)),"all Generator numerical/phase definitions unchanged "+name);}
const privateRow=map[Q+"generator-run.py"],ledgerRow=map[Q+"generator-run-edits.json"];
need(privateRow.complete_before.replace(common.before.sha256,common.after.sha256)===privateRow.complete_after,"private interpreter controller only changes the complete common pin");
const oldLedger=JSON.parse(ledgerRow.complete_before),ledger=JSON.parse(ledgerRow.complete_after);
need(ledger.complete_edits.length===4&&ledger.complete_edits.every((r,i)=>["label","before","after","count"].every(k=>r[k]===oldLedger.complete_edits[i][k])),"all four original private-interpreter source edits remain exactly equal");
let derived=map[GEN+"run.py"].complete_after;
for(const edit of ledger.complete_edits){need(eq(U.identity(derived),edit.complete_input)&&derived.split(edit.before).length===edit.count+1,"real current private-run edit input "+edit.label);derived=derived.split(edit.before).join(edit.after);need(eq(U.identity(derived),edit.complete_output),"real current private-run edit output "+edit.label);}
need(derived===privateRow.complete_after&&eq(defs(privateRow.complete_before),defs(privateRow.complete_after)),"entire private-run source result and all phase bodies unchanged");
const helper=map["tests/main3908_original35_candidate_v1/coordinator_generator.py"];
need(helper.complete_edits.length===4&&eq(defs(helper.complete_before),defs(helper.complete_after)),"only four helper identity constants change, all helper phase definitions preserved");
const oldSpec=JSON.parse(map[GEN+"contract.json"].complete_before),restoredSpec=JSON.parse(map[GEN+"contract.json"].complete_after);
restoredSpec.package_inputs=oldSpec.package_inputs;need(eq(restoredSpec,oldSpec),"every Generator source receipt, native resource and numerical field retained");
for(const [name,pin]of Object.entries(spec.package_inputs))if(map[GEN+name])need(eq(pin,map[GEN+name].after),"Generator contract exact current whole package pin "+name);
const parent=JSON.parse(s2.coordinator.complete_before),current=JSON.parse(s2.coordinator.complete_after),original=JSON.parse(input.stage2_input.original402.raw);
need(Object.keys(current.original_files).length===285&&Object.keys(current.package_files).length===117&&eq(current.original_files,parent.original_files),"all285 immutable original inputs and117 current paths retained");
const changed=Object.keys(current.package_files).filter(p=>!eq(current.package_files[p],parent.package_files[p]));
need(eq(changed.slice().sort(),s1.changed_active402_paths.slice().sort())&&changed.length===11,"exact eleven current402 changed identities");
need(Object.keys(current.package_files).filter(p=>!eq(current.package_files[p],original.package_files[p])).length===15,"exact fifteen differences from historical original402");
need(current.complete_source_bytes===40008060&&Object.values({...current.original_files,...current.package_files}).reduce((n,p)=>n+p.bytes,0)===40008060,"full current402 source byte sum");
need(current.unchanged_existing_source_files===93&&current.complete_source_activation.complete_other387_inputs_unchanged===true&&current.complete_source_activation.complete_other397_inputs_unchanged===false,"final source count claims explicitly supersede only historical metadata");
for(const [p,pin]of Object.entries(current.package_files))if(map[p])need(eq(pin,map[p].after),"final402 binds repaired source "+p);
const activation=map[EX+"activation.py"],actDefs=defs(activation.complete_after),oldActDefs=defs(activation.complete_before);
for(const name of ["F64_complete_proof_controls","admit_fresh_active402"])need(oldActDefs[name]===actDefs[name],"whole original F64/fresh402 admission unchanged "+name);
need(actDefs.activate.includes('source_alignment = final_composition_consumer_alignment(')&&actDefs.activate.includes('"active_coordinator":source_alignment["coordinator"]')&&actDefs.activate.includes('"active_Generator_raw":source_alignment["Generator_raw"]'),"final caller uses complete new current manifests, retaining old proof separately");
need(actDefs.partial_source_alignment.includes('spec["active402_package_inputs"] == source_alignment["coordinator"]["package_files"]')&&actDefs.partial_source_alignment.includes('proof["unchanged_other397_original402_source_inputs"] is True'),"old partial proof retained as history, new current package map independently bound");
need(actDefs.final_composition_consumer_alignment.includes('len(changed) == 15')&&actDefs.final_composition_consumer_alignment.includes('len(newly_changed) == 7')&&actDefs.final_composition_consumer_alignment.includes('current["complete_source_bytes"] == 40008060'),"runtime fixed manifest cardinality, parent and full byte agreement");
const block=actDefs.Generator_composition_controls;need(block.includes('nodes = function.body[positions[0]:positions[0] + len(target)]')&&block.includes('code = compile(ast.Module(body=nodes, type_ignores=[])')&&block.includes('"projected_plan_joint_identity_only":True,"full_plan_admission_replaced":False'),"future CPython controls execute actual AST only, without claiming full plan admission");
for(const c of controls)need(block.includes('reject("'+c.label+'"'),"actual CPython control preserves concrete rejection "+c.label);
need(block.includes('C.need(len(rejected) == 12')&&block.includes('"native_executed":False,"Torch_executed":False'),"all twelve required future controls remain explicitly non-native");
const check=map[EX+"check_source.py"].complete_after,run=map[EX+"run.py"];
need(check.includes('composition_boundary = modules["activation.py"].Generator_composition_controls(')&&check.includes('"complete_Generator_composition_controls":composition_boundary'),"complete source checker emits new exact boundary result");
need(run.complete_after.includes('source["complete_Generator_composition_controls"]["negative_control_count"] == 12')&&run.complete_after.includes('source["complete_Generator_composition_controls"]["actual_consumer_identity"]'),"every runtime phase starts after exact current consumer source controls");
const runBefore=defs(run.complete_before),runAfter=defs(run.complete_after);
for(const name of Object.keys(runBefore).filter(n=>n!=="receipts"))need(runBefore[name]===runAfter[name],"entire original execution phase/helper unchanged "+name);
const execSpec=JSON.parse(map[EX+"contract.json"].complete_after),oldExec=JSON.parse(map[EX+"contract.json"].complete_before);
need(eq(execSpec.actual_source_activation,oldExec.actual_source_activation)&&eq(execSpec.source_compatibility_layer,oldExec.source_compatibility_layer)&&eq(execSpec.fixed402_original_inputs,oldExec.fixed402_original_inputs)&&eq(execSpec.fixed402_parent_package_inputs,oldExec.fixed402_parent_package_inputs),"historical original402/three-file/partial source evidence is immutable");
need(eq(execSpec.active402_package_inputs,current.package_files)&&execSpec.active402_CPython_preflight_required===true&&execSpec.original402_source_receipt_reused_as_active402===false,"new active402 must actually run using every current source identity");
for(const [name,pin]of Object.entries(execSpec.execution_sources))if(map[EX+name])need(eq(pin,map[EX+name].after),"complete execution source contract "+name);
need(eq(execSpec.source_receipt_shape_repair,{path:s4.new_support_file.path,...s4.new_support_file.pin})&&eq(id(s4.new_support_file.complete_raw),s4.new_support_file.pin),"the complete new proof is bound through both runtime and support file map");
const fixed=s4.complete_fixed_input_map;
need(Object.keys(fixed).length===510&&s4.complete_fixed_input_bytes===85787987&&Object.values(fixed).reduce((n,p)=>n+p.bytes,0)===85787987,"actual fixed-input map has510 files and exact full bytes");
for(const [p,pin]of Object.entries({...current.original_files,...current.package_files,[COORD]:s2.coordinator.after})){need(eq(fixed[p],{bytes:pin.bytes,sha256:pin.sha256}),"entire current402/coordinator present in final workflow "+p);}
for(const row of all.filter(r=>!r.path.startsWith(".github/workflows/")))need(eq(fixed[row.path],{bytes:row.after.bytes,sha256:row.after.sha256}),"workflow binds complete repaired runtime source "+row.path);
function steps(raw){return [...raw.matchAll(/^      - name: (.+)$/gm)].map(m=>m[1]);}
for(const [p,n]of [[".github/workflows/hia-main3908-original35-native.yml",18],[".github/workflows/hia-main3908-original35-complete-source-preflight.yml",4]]){const row=map[p];need(steps(row.complete_after).length===n&&eq(steps(row.complete_before),steps(row.complete_after)),"whole original workflow step order and count "+p);}
const native=map[".github/workflows/hia-main3908-original35-native.yml"].complete_after,exPin=map[EX+"contract.json"].after,coPin=s2.coordinator.after;
need(native.split("--contract-sha256 "+exPin.sha256).length-1===12&&native.includes("timeout-minutes: 360"),"all twelve execution contract CLIs and original360-minute budget");
const full=map[".github/workflows/hia-main3908-original35-complete-source-preflight.yml"].complete_after;
need(full.split(coPin.sha256).length-1===2&&full.includes("timeout-minutes: 15"),"both complete-source workflow pins and original fifteen-minute budget");
need(eq(s4.native_steps.filter(name=>name.startsWith('"Complete original35 phase: ')),["\"Complete original35 phase: receipts\"","\"Complete original35 phase: active-source\"","\"Complete original35 phase: reference\"","\"Complete original35 phase: cold\"","\"Complete original35 phase: inputs\"","\"Complete original35 phase: generator-source\"","\"Complete original35 phase: generator-prepare\"","\"Complete original35 phase: f64\"","\"Complete original35 phase: original35\""]),"exact nine mandatory runtime phases retain the full original order");
const unchangedKeys=["candidate_source","candidate_image","candidate_functions","candidate_units","candidate_calls","candidate_actual_relocations","strict_global_relocation_limit","original_runtime_children","original_streamed_linker_children","original_cold_products","original_cold_phase_order","original_groups","original_group_order","original_comparisons","separate_F64_view_comparisons","separate_F64_view_sessions","Generator_preparation_process_obligations","Generator_original_compile_obligations","Generator_original_process_obligations","Generator_original_comparison_obligations","Generator_reordered_original_objects","Generator_joint_original_objects","Generator_joint_object","Generator_joint_source_calls","Generator_joint_external_calls","Generator_original_packing_limits","Generator_original_native_limits","Generator_original_source_builder_limits","Generator_original_process_limits","HIASTKR1_runtime_tool_is_not_HIACGS01_launcher","unchanged_reference_provenance_checks","private_Torch_run_flags","isolated_source_preparation_reader_flags","original_Generator_run_timeout_seconds","original_Generator_qualification_custody_controller_timeout_seconds","preparation_aggregate_timeout_invented","archive"];
for(const k of unchangedKeys)need(eq(execSpec[k],oldExec[k]),"complete original numeric/resource/ABI/phase obligation unchanged "+k);
need(input.current_before.count===19&&input.current_before.all_exact===true,"all nineteen actual published beforeimages independently read");
return {schema:"heptatorch.original35.final-composition-source-review.v1",status:"PASS_FINITE_COMPLETE_SOURCE_REPAIR_ONLY",checks:checks.length,complete_checks:checks,actual_original_failure_preserved:true,complete_original_roles:sourceRoles,actual_source_identities:accepted,NON_NATIVE_boundary_controls:controls,old_predicate_source_model_error:oldError,production_files:20,changed_current402_inputs:11,unchanged_current402_inputs:391,changed_from_original402_inputs:15,unchanged_original402_inputs:387,complete_current402_source_bytes:40008060,fixed_runtime_inputs:510,fixed_runtime_input_bytes:85787987,native_workflow_steps:18,complete_source_workflow_steps:4,CPython_controls_executed_here:false,native_executed:false,Torch_executed:false,log_API_read:false,archive_decoded:false,refs_written:false};
}