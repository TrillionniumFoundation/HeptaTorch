function deriveF32MeanQualification(I,B,H) {
"use strict";
const checks=[],fixtureEdits=[],workflowEdits=[];
const need=(ok,label)=>{if(!ok)throw Error(label);checks.push(label);};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function read(pin){const raw=B[pin.blob_sha];need(typeof raw==="string","complete input "+pin.path);const id=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>id[k]===pin[k]),"three complete identities "+pin.path);return raw;}
function clone(v){return JSON.parse(JSON.stringify(v));}
const beforeFixtureRaw=read(I.donor_fixture),beforeWorkflowRaw=read(I.donor_workflow);
const original=JSON.parse(beforeFixtureRaw),C=JSON.parse(read(I.component)),plan=JSON.parse(read(I.plan));
const sumPlan=JSON.parse(read(original.plan));
read(I.driver);read(I.suite);read(I.mean_source_controls);read(I.candidate);read(I.mean_delta);
read(I.native_adapter);read(I.native_adapter_component);read(original.programs.suite);
need(I.schema==="heptatorch.public-f32-mean.qualification-fixed-input.v1","fixed qualification input schema");
need(original.schema==="heptatorch.public-f32-dim-sum.actual-fixture.v1"&&original.files.length===38,"complete38-source actual Sum54 donor");
need(plan.schema==="heptatorch.public-f32-mean.actual-cases.v1"&&plan.paired_case_count===100
 &&plan.paired_cases.length===100&&plan.retained_sum_case_count===54&&plan.mean_case_count===46,"complete100 declared actual paired cases");
need(same(plan.retained_sum.plan,sumPlan)&&same(plan.retained_sum.plan_pin,original.plan)
 &&same(plan.retained_sum.suite,original.programs.suite)&&same(plan.paired_cases.slice(0,54),sumPlan.paired_cases),"complete original54 plan and suite identities retained");
need(plan.native_only_controls.length===7&&same(plan.native_only_controls.slice(0,2),sumPlan.native_only_controls)
 &&plan.native_empty_owner_proofs_per_cold_execution===9,"fixed7 actual native controls and9 empty proofs per cold");
need(same(C.canonical_before,original.runtime_base)&&same(C.candidate_after,I.candidate)
 &&same(C.source_contract,original.source_contract)&&same(C.base_sum_candidate,original.candidate)
 &&same(C.sum_component,original.component)&&same(C.mean_delta,I.mean_delta),"complete cumulative mean and frozen sum-parent joins");
need(/^[0-9a-f]{40}$/.test(I.baseline_commit),"actual baseline Git commit");
const F=clone(original);
function set(key,value){const present=Object.prototype.hasOwnProperty.call(F,key);fixtureEdits.push({key,before_present:present,before:present?clone(F[key]):null,after_present:true,after:clone(value)});F[key]=clone(value);}
set("schema","heptatorch.public-f32-mean.actual-fixture.v1");
set("baseline_commit",I.baseline_commit);
set("programs",{driver:I.driver,native_adapter:I.native_adapter,suite:I.suite,source_controls:original.programs.source_controls,mean_source_controls:I.mean_source_controls});
set("candidate",I.candidate);set("component",I.component);set("plan",I.plan);
set("sum_parent",{candidate:original.candidate,component:original.component,plan:original.plan,suite:original.programs.suite,source_controls:original.programs.source_controls});
set("mean_delta",I.mean_delta);set("native_adapter_component",I.native_adapter_component);
set("paired_cases",100);set("native_only_controls",7);set("full_comparisons_planned",200);
set("complete_empty_Owner_proofs_planned",18);
set("candidate_Tensor_methods_changed",["sum","mean"]);set("candidate_Runtime_methods_changed",["_sum","_mean"]);
set("mean_SOURCE_controls_planned",49);set("actual_SOURCE_control_processes_planned",2);
set("retained_sum_full_suite_required",true);
set("retained_sum_paired_cases",54);set("new_mean_paired_cases",46);
set("native_empty_Owner_proofs_per_cold_execution",9);
const removedPaths=[original.programs.driver.path];
need(original.files.filter(p=>removedPaths.includes(p.path)).length===1,"only previous runner removed from live source closure");
const added=[I.driver,I.candidate,I.component,I.mean_delta,I.suite,I.plan,I.mean_source_controls,I.native_adapter,I.native_adapter_component];
const files=original.files.filter(p=>!removedPaths.includes(p.path)).concat(added).sort((a,b)=>a.path.localeCompare(b.path,"en"));
need(files.length===46&&new Set(files.map(p=>p.path)).size===46,"complete46 unique actual source files");
set("files",files);
const unchangedKeys=Object.keys(original).filter(k=>!fixtureEdits.some(e=>e.key===k));
for(const k of unchangedKeys)need(same(F[k],original[k]),"entire inherited fixture field unchanged "+k);
for(const p of original.files.filter(p=>!removedPaths.includes(p.path)))need(same(files.find(x=>x.path===p.path),p),"entire inherited source pin unchanged "+p.path);
need(F.dimensioned_sum_SOURCE_controls_planned===23&&F.original_private_boundary_SOURCE_controls_planned===32
 &&F.actual_supervised_smoke_processes_planned===1&&F.per_child_timeout_seconds===600
 &&F.actual_reference_processes_planned===1&&F.actual_native_Runtime_processes_planned===2
 &&F.candidate_installation_admitted===false&&F.canonical_installation_modified===false
 &&F.actual_CPython===false&&F.actual_Torch===false&&F.actual_native===false&&F.full_PyTorch_qualification===false,"original finite scopes and process limits preserved");
const fixtureRaw=JSON.stringify(F,null,2)+"\n",fixturePin={path:I.fixture_output_path,...H.identity(fixtureRaw)};
let recovered=clone(F);
for(const e of [...fixtureEdits].reverse()){need(Object.prototype.hasOwnProperty.call(recovered,e.key)===e.after_present&&same(recovered[e.key],e.after),"exact fixture reverse field "+e.key);if(e.before_present)recovered[e.key]=clone(e.before);else delete recovered[e.key];}
const orderedRecovered=Object.fromEntries(Object.keys(original).map(k=>[k,recovered[k]]));
need(Object.keys(recovered).length===Object.keys(original).length&&same(orderedRecovered,original),"entire original fixture object restored");
const fixtureInverse=JSON.stringify(orderedRecovered,null,2)+"\n";
need(fixtureInverse===beforeFixtureRaw,"complete fixture inverse equals original bytes");
let text=beforeWorkflowRaw;
function replace(oldText,newText,count,label){need(oldText!==newText&&oldText.length>0&&text.split(oldText).length-1===count,"exact workflow occurrence count "+label);let cursor=0;for(let n=0;n<count;n++){const offset=text.indexOf(oldText,cursor);need(offset>=0,"ordered workflow literal "+label+"/"+n);workflowEdits.push({offset,before:oldText,after:newText,label});text=text.slice(0,offset)+newText+text.slice(offset+oldText.length);cursor=offset+newText.length;}}
function all(a,b,label){const n=text.split(a).length-1;need(n>0,"present scope literal "+label);replace(a,b,n,label);}
const pathStart=text.indexOf("    paths:\n"),pathEnd=text.indexOf("  workflow_dispatch:",pathStart);
need(pathStart>0&&pathEnd>pathStart,"whole exact push paths block");
const triggerPaths=[I.workflow_output_path,fixturePin.path,...files.map(x=>x.path)].sort();
need(new Set(triggerPaths).size===48,"precise48 actual source fixture and workflow trigger paths");
replace(text.slice(pathStart,pathEnd),"    paths:\n"+triggerPaths.map(p=>"      - "+p+"\n").join(""),1,"exact live46 file closure trigger");
all(original.programs.driver.path,I.driver.path,"actual complete driver path");
all(I.donor_fixture.path,fixturePin.path,"actual complete fixture path");
all(original.programs.driver.sha256,I.driver.sha256,"all actual driver whole hashes");
all(I.donor_fixture.sha256,fixturePin.sha256,"all actual fixture whole hashes");
replace("len(interface_fixture_raw) == "+I.donor_fixture.bytes,"len(interface_fixture_raw) == "+fixturePin.bytes,1,"complete archive fixture length");
all("DIM_SUM_SCOPE","MEAN_SCOPE","isolated actual mean scope");
all("hia-public-f32-dim-sum-","hia-public-f32-mean-","separate native concurrency and complete output archive scope");
all("dim_sum_source","mean_source","actual required source preflight id");
replace("id: dim_sum_actual","id: mean_actual",1,"isolated actual qualification id");
replace("Compile the isolated sum candidate and run its23 SOURCE controls and original process caller before building",
 "Compile the cumulative sum and mean candidate and run Sum23 plus Mean49 SOURCE controls before building",1,"accurate early source preflight name");
replace("Execute all54 sum cases through two original native Owners and fixed Torch",
 "Execute all100 original sum and new mean cases through two original native Owners and fixed Torch",1,"complete actual100 case step");
replace("Archive all sum inputs and actual outputs with original complete PAX readback",
 "Archive all sum and mean inputs and actual outputs with original complete PAX readback",1,"complete cumulative archive step");
replace("PASS_ISOLATED_F32_DIM_SUM_NATIVE_AND_FIXED_TORCH_54X2",
 "PASS_ISOLATED_F32_SUM_AND_MEAN_NATIVE_AND_FIXED_TORCH_100X2",1,"strict actual200 finite comparison verdict");
replace('len(report["complete_comparisons"])==108','len(report["complete_comparisons"])==200',1,"all200 complete comparisons");
replace('report["native_only_controls_passed"]==4 and report["complete_original_empty_Owner_proofs"]==6',
 'report["native_only_controls_passed"]==14 and report["complete_original_empty_Owner_proofs"]==18',1,"both cold native populations");
replace("actual_finite_comparisons=108","actual_finite_comparisons=200",1,"accurate actual comparison summary");
replace("all447 original fixed sources and the complete isolated F32 dimensioned sum fixture, source copy and actual outputs",
 "all447 original fixed sources and the complete isolated F32 sum and mean fixture, source copy and actual outputs",1,"entire retained original archive source scope");
replace("name: public-f32-dim-sum-actual-","name: public-f32-mean-actual-",1,"unique complete actual artifact name");
let workflowInverse=text;
for(const e of [...workflowEdits].reverse()){need(workflowInverse.slice(e.offset,e.offset+e.after.length)===e.after,"exact workflow inverse "+e.label);workflowInverse=workflowInverse.slice(0,e.offset)+e.before+workflowInverse.slice(e.offset+e.after.length);}
need(workflowInverse===beforeWorkflowRaw,"entire original50-step workflow restored");
function steps(raw){const starts=[...raw.matchAll(/^      - name: /gm)].map(m=>m.index);return starts.map((s,i)=>raw.slice(s,starts[i+1]??raw.length));}
const beforeSteps=steps(beforeWorkflowRaw),afterSteps=steps(text);
need(beforeSteps.length===50&&afterSteps.length===50,"same original50 named steps");
const preserved=[];
for(let n=1;n<=50;n++){if([7,47,48,50].includes(n))continue;need(beforeSteps[n-1]===afterSteps[n-1],"whole original workflow step unchanged "+n);preserved.push(n);}
need(preserved.filter(x=>x<=46).length===45,"all45 complete original preparation and qualification steps remain unchanged");
need(text.startsWith("name: Unified4005 F64 MSE scalar view44 native\n")&&text.includes("\njobs:\n  native:\n")
 &&text.includes("  cancel-in-progress: false\n")&&text.includes("    timeout-minutes: 360\n"),"original strict activation name job and finite timeout preserved");
need(afterSteps[46].includes("if: always() && steps.public_installation.outcome == 'success' && steps.mean_source.outcome == 'success'")
 &&afterSteps[47].includes("if: always()")&&afterSteps[49].includes("if: always()"),"actual required installation and source prerequisites plus complete always archive upload");
need(!text.includes("FIXTURE_PATH")&&!text.includes(I.donor_fixture.sha256)&&!text.includes(original.programs.driver.sha256)
 &&!text.includes("DIM_SUM_SCOPE")&&!text.includes("dim_sum_source")&&!text.includes("54X2"),"no stale executable donor identity or scope");
need((text.match(/--fixture-sha256 /g)||[]).length===2
 &&text.split(fixturePin.sha256).length-1===5&&text.split(I.driver.sha256).length-1===2,"all entry/archive whole fixture and driver bindings");
const workflowPin={path:I.workflow_output_path,...H.identity(text)};
return {schema:"heptatorch.public-f32-mean.complete-qualification-derivation.v1",checked:checks.length,complete_checks:checks,
 actual_CPython:false,actual_native:false,actual_Torch:false,paired_cases:100,retained_sum_paired_cases:54,new_mean_paired_cases:46,full_comparisons:200,
 source_controls:{retained_sum:23,mean:49,original_boundary:32,actual_smoke_processes:1},
 original_total_steps:50,whole_original_preparation_steps_preserved:45,unchanged_complete_step_indices:preserved,trigger_paths:triggerPaths,
 fixture:{before:I.donor_fixture,after:fixturePin,complete_before:beforeFixtureRaw,complete_after:fixtureRaw,complete_value:F,complete_field_edits:fixtureEdits,whole_inverse_identity:H.identity(fixtureInverse)},
 workflow:{before:I.donor_workflow,after:workflowPin,complete_before:beforeWorkflowRaw,complete_after:text,complete_literal_edits:workflowEdits,whole_inverse_identity:H.identity(workflowInverse)}};
}
