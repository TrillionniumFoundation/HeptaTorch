function deriveF32DimSumQualification(I,B,H) {
"use strict";
const checks=[],fixtureEdits=[],workflowEdits=[];
const need=(ok,label)=>{if(!ok)throw Error(label);checks.push(label);};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function read(pin){const raw=B[pin.blob_sha];need(typeof raw==="string","complete input "+pin.path);const id=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>id[k]===pin[k]),"three complete input identities "+pin.path);return raw;}
function clone(v){return JSON.parse(JSON.stringify(v));}
const beforeFixtureRaw=read(I.donor_fixture),beforeWorkflowRaw=read(I.donor_workflow);
const original=JSON.parse(beforeFixtureRaw),C=JSON.parse(read(I.component)),plan=JSON.parse(read(I.plan));
read(I.driver);read(I.suite);read(I.source_controls);read(I.candidate);read(I.runtime_base);read(I.source_contract);
need(I.schema==="heptatorch.public-f32-dim-sum.qualification-fixed-input.v1","fixed qualification input schema");
need(original.schema==="heptatorch.public-interfaces.actual-fixture.v1"&&original.files.length===36,"complete36-source donor fixture");
need(I.paired_cases===54&&plan.schema==="heptatorch.public-f32-dim-sum.actual-cases.v1"&&plan.paired_case_count===54&&plan.paired_cases.length===54,"complete fixed54 actual paired cases");
need(same(plan.native_only_controls,["closed-sum-live-input","closed-input-sum-refusal"]),"exact two final native-only lifetime controls");
need(same(C.canonical_before,I.runtime_base)&&same(C.candidate_after,I.candidate)&&same(C.source_contract,I.source_contract),"complete actual source and two-method candidate joins");
need(same(original.runtime_base,I.runtime_base),"candidate based on canonical original runtime without previous interface layer");
need(/^[0-9a-f]{40}$/.test(I.baseline_commit),"actual baseline Git commit identity");
const F=clone(original);
function set(key,value){const present=Object.prototype.hasOwnProperty.call(F,key);fixtureEdits.push({key,before_present:present,before:present?clone(F[key]):null,after_present:true,after:clone(value)});F[key]=clone(value);}
function remove(key){need(Object.prototype.hasOwnProperty.call(F,key),"present donor qualification field "+key);fixtureEdits.push({key,before_present:true,before:clone(F[key]),after_present:false,after:null});delete F[key];}
set("schema","heptatorch.public-f32-dim-sum.actual-fixture.v1");
set("baseline_commit",I.baseline_commit);
set("programs",{driver:I.driver,native_adapter:original.programs.native_adapter,suite:I.suite,source_controls:I.source_controls});
set("candidate",I.candidate);set("component",I.component);set("plan",I.plan);set("source_contract",I.source_contract);
set("paired_cases",54);set("full_comparisons_planned",108);
remove("original_Runtime_unchanged");remove("original_Tensor_methods_preserved");
set("original_installed_Runtime_unchanged",true);
set("original_Runtime_admission_Owner_and_EventJournal_unchanged",true);
set("candidate_Tensor_methods_changed",["sum"]);set("candidate_Runtime_methods_changed",["_sum"]);
set("candidate_other_methods_preserved",true);
set("dimensioned_sum_SOURCE_controls_planned",23);set("original_private_boundary_SOURCE_controls_planned",32);
set("actual_supervised_smoke_processes_planned",1);set("actual_SOURCE_control_processes_planned",1);
const removedPaths=[original.programs.driver.path,original.candidate.path,original.component.path,original.programs.suite.path,original.plan.path];
need(new Set(removedPaths).size===5&&removedPaths.every(p=>original.files.some(x=>x.path===p)),"exact five donor-specific files replaced");
const added=[I.driver,I.candidate,I.component,I.suite,I.plan,I.source_controls,I.source_contract];
const files=original.files.filter(p=>!removedPaths.includes(p.path)).concat(added).sort((a,b)=>a.path.localeCompare(b.path,"en"));
need(files.length===38&&new Set(files.map(p=>p.path)).size===38,"complete38 unique actual file closure");
set("files",files);
const unchangedKeys=Object.keys(original).filter(k=>!fixtureEdits.some(e=>e.key===k));
for(const k of unchangedKeys)need(same(F[k],original[k]),"whole original fixture field unchanged "+k);
for(const p of original.files.filter(p=>!removedPaths.includes(p.path)))need(same(files.find(x=>x.path===p.path),p),"entire inherited source pin unchanged "+p.path);
need(F.native_only_controls===2&&F.complete_empty_Owner_proofs_planned===6&&F.per_child_timeout_seconds===600
 &&F.actual_reference_processes_planned===1&&F.actual_native_Runtime_processes_planned===2
 &&F.candidate_installation_admitted===false&&F.canonical_installation_modified===false
 &&F.actual_CPython===false&&F.actual_Torch===false&&F.actual_native===false&&F.full_PyTorch_qualification===false,"unchanged finite process and no-admission scope");
const fixtureRaw=JSON.stringify(F,null,2)+"\n";
const fixturePin={path:I.fixture_output_path,...H.identity(fixtureRaw)};
let recovered=clone(F);
for(const e of [...fixtureEdits].reverse()){need(Object.prototype.hasOwnProperty.call(recovered,e.key)===e.after_present&&(!e.after_present||same(recovered[e.key],e.after)),"exact reverse fixture field "+e.key);if(e.before_present)recovered[e.key]=clone(e.before);else delete recovered[e.key];}
const orderedRecovered=Object.fromEntries(Object.keys(original).map(k=>[k,recovered[k]]));
need(Object.keys(recovered).length===Object.keys(original).length&&same(orderedRecovered,original),"whole inverse fixture object with original key order");
const fixtureInverse=JSON.stringify(orderedRecovered,null,2)+"\n";
need(fixtureInverse===beforeFixtureRaw,"whole byte inverse donor fixture");
let text=beforeWorkflowRaw;
function replace(oldText,newText,count,label){need(oldText!==newText&&oldText.length>0&&text.split(oldText).length-1===count,"fixed occurrence count "+label);for(let n=0;n<count;n++){const offset=text.indexOf(oldText);workflowEdits.push({offset,before:oldText,after:newText,label});text=text.slice(0,offset)+newText+text.slice(offset+oldText.length);}}
function all(a,b,label){const n=text.split(a).length-1;need(n>0,"present scope literal "+label);replace(a,b,n,label);}
const pathStart=text.indexOf("    paths:\n"),pathEnd=text.indexOf("  workflow_dispatch:",pathStart);
need(pathStart>0&&pathEnd>pathStart,"whole exact on.paths block");
const triggerPaths=[I.workflow_output_path,fixturePin.path,...files.map(x=>x.path)].sort();
need(new Set(triggerPaths).size===40,"precise40 input and workflow trigger paths");
replace(text.slice(pathStart,pathEnd),"    paths:\n"+triggerPaths.map(p=>"      - "+p+"\n").join(""),1,"only actual fixed38 files fixture and workflow trigger");
replace("  group: hia-public-interfaces-native-${{ github.ref }}","  group: hia-public-f32-dim-sum-native-${{ github.ref }}",1,"isolated finite sum workflow concurrency");
all(original.programs.driver.path,I.driver.path,"actual immutable driver path");
all(I.donor_fixture.path,fixturePin.path,"actual complete fixture path");
all(original.programs.driver.sha256,I.driver.sha256,"all driver whole hashes");
all(I.donor_fixture.sha256,fixturePin.sha256,"all fixture whole hashes");
replace("len(interface_fixture_raw) == "+I.donor_fixture.bytes,"len(interface_fixture_raw) == "+fixturePin.bytes,1,"complete archive fixture byte count");
all("INTERFACES_SCOPE","DIM_SUM_SCOPE","new actual sum output scope");
all("hia-public-interfaces-","hia-public-f32-dim-sum-","same-execution unique source and raw archive scopes");
all("interfaces_source","dim_sum_source","source prerequisite id and actual dependency");
replace("id: interfaces_actual","id: dim_sum_actual",1,"sum actual qualification step id");
replace("Compile the complete isolated candidate and exercise the original process caller before building","Compile the isolated sum candidate and run its23 SOURCE controls and original process caller before building",1,"accurate early SOURCE name");
replace("Execute all eleven candidate interfaces through two original native Owners and fixed Torch","Execute all54 sum cases through two original native Owners and fixed Torch",1,"accurate complete actual case step name");
replace("Archive all combined interface inputs and actual outputs with original complete PAX readback","Archive all sum inputs and actual outputs with original complete PAX readback",1,"accurate complete archive name");
replace("PASS_ISOLATED_COMBINED11_NATIVE_AND_FIXED_TORCH_76X2","PASS_ISOLATED_F32_DIM_SUM_NATIVE_AND_FIXED_TORCH_54X2",1,"all exact actual comparison status");
replace('len(report["complete_comparisons"])==152','len(report["complete_comparisons"])==108',1,"complete two-cold54 comparisons guard");
replace("actual_finite_comparisons=152","actual_finite_comparisons=108",1,"accurate complete comparison summary");
replace("all447 original fixed sources and the complete isolated combined11 fixture, source copy and actual outputs","all447 original fixed sources and the complete isolated F32 dimensioned sum fixture, source copy and actual outputs",1,"complete actual archive scope");
replace("name: public-interfaces11-actual-","name: public-f32-dim-sum-actual-",1,"isolated always-upload actual artifact name");
let workflowInverse=text;for(const e of [...workflowEdits].reverse()){need(workflowInverse.slice(e.offset,e.offset+e.after.length)===e.after,"exact inverse workflow span "+e.label);workflowInverse=workflowInverse.slice(0,e.offset)+e.before+workflowInverse.slice(e.offset+e.after.length);}
need(workflowInverse===beforeWorkflowRaw,"complete50-step workflow byte inverse");
function steps(raw){const starts=[...raw.matchAll(/^      - name: /gm)].map(m=>m.index);return starts.map((s,i)=>raw.slice(s,starts[i+1]??raw.length));}
const previousSteps=steps(beforeWorkflowRaw),nextSteps=steps(text);
need(previousSteps.length===50&&nextSteps.length===50,"original50 total steps preserved");
const preserved=[];for(let n=1;n<=50;n++){if([7,47,48,50].includes(n))continue;need(previousSteps[n-1]===nextSteps[n-1],"entire original execution step unchanged "+n);preserved.push(n);}
need(preserved.filter(x=>x<=46).length===45,"all45 complete original preparation and qualification steps unchanged");
need(text.startsWith("name: Unified4005 F64 MSE scalar view44 native\n")&&text.includes("\njobs:\n  native:\n")
 &&text.includes("  cancel-in-progress: false\n")&&text.includes("    timeout-minutes: 360\n"),"unchanged original activation display-name job and limits");
need(nextSteps[46].includes("if: always() && steps.public_installation.outcome == 'success' && steps.dim_sum_source.outcome == 'success'")
 &&nextSteps[47].includes("if: always()")&&nextSteps[49].includes("if: always()"),"actual prerequisite plus complete failure archive and raw upload");
need(!text.includes("FIXTURE_PATH")&&!text.includes(I.donor_fixture.sha256)&&!text.includes(original.programs.driver.sha256)
 &&!text.includes("COMBINED11")&&!text.includes("combined11")&&!text.includes("INTERFACES_SCOPE"),"no stale candidate whole pins or placeholder path");
need((text.match(/--fixture-sha256 /g)||[]).length===2
 &&(text.match(new RegExp(fixturePin.sha256,"g"))||[]).length===5
 &&(text.match(new RegExp(I.driver.sha256,"g"))||[]).length===2,"all two actual entry and archive fixture hashes are exact");
const workflowPin={path:I.workflow_output_path,...H.identity(text)};
return {schema:"heptatorch.public-f32-dim-sum.complete-qualification-derivation.v1",checked:checks.length,complete_checks:checks,actual_CPython:false,actual_native:false,actual_Torch:false,paired_cases:54,full_comparisons:108,source_controls:23,original_boundary_controls:32,original_total_steps:50,whole_original_preparation_steps_preserved:45,unchanged_complete_step_indices:preserved,trigger_paths:triggerPaths,
 fixture:{before:I.donor_fixture,after:fixturePin,complete_before:beforeFixtureRaw,complete_after:fixtureRaw,complete_value:F,complete_field_edits:fixtureEdits,whole_inverse_identity:H.identity(fixtureInverse)},
 workflow:{before:I.donor_workflow,after:workflowPin,complete_before:beforeWorkflowRaw,complete_after:text,complete_literal_edits:workflowEdits,whole_inverse_identity:H.identity(workflowInverse)}};
}
