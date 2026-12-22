function deriveF32DimSumRunner(I,B,H) {
"use strict";
const checks=[],edits=[];
const need=(ok,label)=>{if(!ok)throw Error(label);checks.push(label);};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function read(pin){const raw=B[pin.blob_sha];need(typeof raw==="string","complete body "+pin.path);const fact=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>fact[k]===pin[k]),"three complete identities "+pin.path);return raw;}
const before=read(I.donor_runner),fragments=JSON.parse(read(I.fragments)),plan=JSON.parse(read(I.plan));
const component=JSON.parse(read(I.component)),base=read(I.runtime_base),candidate=read(I.candidate);
read(I.suite);read(I.source_controls);
need(I.schema==="heptatorch.public-f32-dim-sum.runner-fixed-input.v1","fixed runner input schema");
need(fragments.schema==="heptatorch.public-f32-dim-sum.qualification-authored-fragments.v1","complete reviewed source fragments");
need(Number.isInteger(I.paired_cases)&&I.paired_cases>0&&plan.paired_cases.length===I.paired_cases
 &&new Set(plan.paired_cases.map(x=>x.name)).size===I.paired_cases,"fixed distinct paired case population");
need(Array.isArray(plan.native_only_controls)&&plan.native_only_controls.length===2,"two complete native-only controls");
need(eq(component.canonical_before,I.runtime_base)&&eq(component.candidate_after,I.candidate),"candidate component whole joins");
need(H.utf8(base).length===base.length&&H.utf8(candidate).length===candidate.length&&H.utf8(before).length===before.length,"complete author inputs are ASCII so source positions are exact byte offsets");
need(plan.schema==="heptatorch.public-f32-dim-sum.actual-cases.v1"&&plan.paired_case_count===I.paired_cases,"actual fixed case schema and whole population join");
let candidateForward=base;
for(const e of component.edits){const at=e.offset_in_current_before_bytes;need(candidateForward.slice(at,at+e.before.length)===e.before,"exact authored sequential candidate method "+e.role);candidateForward=candidateForward.slice(0,at)+e.after+candidateForward.slice(at+e.before.length);}
need(candidateForward===candidate,"whole candidate two-method forward");
let text=before;
function replace(oldText,newText,count,label){
 need(oldText!==newText&&oldText.length>0&&text.split(oldText).length-1===count,"fixed occurrence count "+label);
 for(let n=0;n<count;n++){const offset=text.indexOf(oldText);edits.push({offset,before:oldText,after:newText,label});text=text.slice(0,offset)+newText+text.slice(offset+oldText.length);}
}
function all(oldText,newText,label){const n=text.split(oldText).length-1;need(n>0,"present identity/scope literal "+label);replace(oldText,newText,n,label);}
const start=before.indexOf("def verify_component(root,I):\n"),end=before.indexOf("def installation_inputs(",start);
need(start>0&&end>start,"whole donor component verifier boundaries");
replace(before.slice(start,end),fragments.verify_component,1,"replace only component verifier with complete two-method whole inverse");
replace('identity(raw)==component["before"]','identity(raw)=={k:component["canonical_before"][k] for k in ("bytes","sha256","blob_sha")}',1,"actual installed runtime still exact canonical before");
const anchor='        need(base.decode(base.whole(directory/"runner.json")[0])==receipt,\n             "original actual process writer/supervisor/reader round trip")\n';
replace(anchor,anchor+fragments.source_controls,1,"execute exact23 SOURCE controls through original complete process caller after original smoke");
replace('and source_report["controlled_process_fixtures"]==32,','and source_report["controlled_process_fixtures"]==32\n             and source_report["actual_dim_sum_source_control_processes"]==1\n             and source_report["dim_sum_SOURCE_controls"]==23,',1,"collector requires actual new23 SOURCE controls as well as original32 and smoke");
replace('PREFIX="continuation/tensor_public_interfaces_v1/native-qualification-v1/"','PREFIX="continuation/public_tensor_f32_dim_sum_v1/native-qualification-v1/"',1,"new isolated caller prefix");
replace('"""Actual isolated candidate interfaces; original installed qualification remains separate."""','"""Actual isolated F32 dimensioned sum; original installed qualification remains separate."""',1,"accurate candidate scope");
replace('prefix="heptatorch_frontend11_candidate"','prefix="heptatorch_f32_dim_sum_candidate"',1,"fresh isolated sum namespace");
replace('"heptatorch.public-interfaces.combined-actual-suite.v1"','"heptatorch.public-f32-dim-sum.actual-suite.v1"',1,"agreed whole suite schema");
all('heptatorch.public-interfaces.','heptatorch.public-f32-dim-sum.',"new caller report schemas");
replace('"PASS_ACTUAL_COMBINED_PUBLIC_INTERFACES_ONLY"','"PASS_ACTUAL_PUBLIC_F32_DIM_SUM_ONLY"',1,"agreed finite suite status");
all('PASS_COMPLETE_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY','PASS_COMPLETE_DIM_SUM_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY',"strict full SOURCE status");
replace('I["paired_cases"]==76','I["paired_cases"]=='+I.paired_cases,1,"fixed fixture pair population");
replace('"fixed76 paired and2 native-only controls"','"fixed'+I.paired_cases+' paired and2 native-only controls"',1,"accurate fixed scope message");
replace('len(rows)==76','len(rows)=='+I.paired_cases,1,"all fixed actual suite rows");
replace('len(report["complete_comparisons"])==152,"all76 comparisons for each real cold image"','len(report["complete_comparisons"])=='+(2*I.paired_cases)+',"all'+I.paired_cases+' comparisons for each real cold image"',1,"all two-cold exact comparisons");
all('PASS_ISOLATED_COMBINED11_NATIVE_AND_FIXED_TORCH_76X2','PASS_ISOLATED_F32_DIM_SUM_NATIVE_AND_FIXED_TORCH_'+I.paired_cases+'X2',"exact complete candidate qualification status");
all('FAIL_ISOLATED_COMBINED11_ACTUAL_QUALIFICATION','FAIL_ISOLATED_F32_DIM_SUM_ACTUAL_QUALIFICATION',"accurate complete candidate failure status");
all('combined11-','f32-dim-sum-',"complete original JSON console role names");
replace('canonical_installation_modified=False,original_Runtime_modified=False,\n        candidate_installation_admitted=False,actual_native=False)',
 'canonical_installation_modified=False,original_Runtime_modified=False,\n        candidate_Runtime_methods_changed=["_sum"],candidate_Tensor_methods_changed=["sum"],\n        candidate_installation_admitted=False,actual_native=False)',1,"explicit candidate method changes separate from unchanged original package");
let inverse=text;for(const e of [...edits].reverse()){need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"exact inverse source span "+e.label);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}
need(inverse===before,"complete runner byte inverse");
need(!text.includes("COMBINED11")&&!text.includes("combined11-")&&!text.includes("fixed76")&&!text.includes("len(rows)==76"),"no old population or qualification label");
const pin={path:I.output_path,...H.identity(text)};
need(pin.path==="continuation/public_tensor_f32_dim_sum_v1/native-qualification-v1/run_dim_sum.py","exact new isolated runner path");
const protectedNames=["fixed","module","boundary_environment","decode","installation_inputs","load_candidate","initialize_observer","verify_process"];
function block(raw,name){const a=raw.indexOf("def "+name+"(");need(a>=0,"complete function "+name);const n=raw.indexOf("\ndef ",a+1),c=raw.indexOf("\nclass ",a+1);const ends=[n,c].filter(x=>x>=0);return raw.slice(a,ends.length?Math.min(...ends)+1:raw.length);}
for(const name of protectedNames.filter(x=>x!=="load_candidate"))need(block(before,name)===block(text,name),"entire original loader/custody/process helper unchanged "+name);
need(block(before,"load_candidate").replace('prefix="heptatorch_frontend11_candidate"','prefix="heptatorch_f32_dim_sum_candidate"')===block(text,"load_candidate"),"whole original candidate package/values loader differs only by namespace");
return {schema:"heptatorch.public-f32-dim-sum.complete-runner-derivation.v1",source_only:true,actual_CPython:false,actual_native:false,actual_Torch:false,checked:checks.length,complete_checks:checks,paired_cases:I.paired_cases,native_only_controls:2,source_controls:23,original_boundary_controls:32,original_smoke_processes:1,actual_source_control_processes_planned:1,before:I.donor_runner,after:pin,complete_before:before,complete_after:text,complete_forward_inverse_edits:edits,whole_inverse_identity:H.identity(inverse)};
}
