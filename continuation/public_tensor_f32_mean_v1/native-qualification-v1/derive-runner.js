function deriveF32MeanRunner(I,B,H) {
"use strict";
const checks=[],edits=[];
const need=(ok,label)=>{if(!ok)throw Error(label);checks.push(label);};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const triple=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
function read(p){const s=B[p.blob_sha];need(typeof s==="string","complete input "+p.path);need(eq(H.identity(s),triple(p)),"three whole identities "+p.path);return s;}
function block(s,name){const re=new RegExp("^(?:def|class) "+name+"\\b","m"),m=re.exec(s);need(!!m,"complete top-level block "+name);const rest=s.slice(m.index+1);const next=/^(?:def |class |if __name__==)/m.exec(rest);return s.slice(m.index,next?m.index+1+next.index:s.length);}
need(I.schema==="heptatorch.public-f32-mean.runner-fixed-input.v1","exact fixed input schema");
const before=read(I.donor_runner),fragments=JSON.parse(read(I.fragments));
const plan=JSON.parse(read(I.plan)),sumPlan=JSON.parse(read(I.sum_parent.plan));
const C=JSON.parse(read(I.component)),D=JSON.parse(read(I.mean_delta)),SC=JSON.parse(read(I.sum_parent.component));
const canonical=read(I.runtime_base),sumCandidate=read(I.sum_parent.candidate),candidate=read(I.candidate);
const adapter=read(I.native_adapter),AC=JSON.parse(read(I.native_adapter_component));
read(I.source_controls);read(I.mean_source_controls);read(I.sum_parent.suite);
need(fragments.schema==="heptatorch.public-f32-mean.runner-python-fragments.v1","complete authored Python fragments");
need(plan.schema==="heptatorch.public-f32-mean.actual-cases.v1"&&plan.paired_case_count===100
 &&plan.paired_cases.length===100&&new Set(plan.paired_cases.map(x=>x.name)).size===100,"fixed100 complete paired population");
need(plan.retained_sum_case_count===54&&plan.mean_case_count===46
 &&eq(plan.retained_sum.suite,I.sum_parent.suite)&&eq(plan.retained_sum.plan_pin,I.sum_parent.plan)
 &&eq(plan.retained_sum.plan,sumPlan)&&eq(plan.paired_cases.slice(0,54),sumPlan.paired_cases),"whole original Sum54 declaration retained");
need(plan.native_only_controls.length===7&&eq(plan.native_only_controls.slice(0,2),sumPlan.native_only_controls)
 &&plan.native_empty_owner_proofs_per_cold_execution===9,"fixed7 native controls and9 empty proofs per cold");
need(eq(C.canonical_before,I.runtime_base)&&eq(C.candidate_after,I.candidate)
 &&eq(C.base_sum_candidate,I.sum_parent.candidate)&&eq(C.sum_component,I.sum_parent.component)
 &&eq(C.mean_delta,I.mean_delta)&&eq(D.before,I.sum_parent.candidate)&&eq(D.after,I.candidate),"complete cumulative mean component joins");
need(eq(C.edits.slice(0,2),SC.edits.map(e=>Object.assign({},e,{kind:"replace"})))
 &&eq(C.edits.slice(2),D.edits),"frozen original sum edits and new mean insertions");
need([before,canonical,sumCandidate,candidate,...Object.values(fragments).filter(x=>typeof x==="string")]
 .every(x=>H.utf8(x).length===x.length),"all authored Python positions are exact ASCII byte positions");
let r=canonical;
for(let i=0;i<C.edits.length;i++){const e=C.edits[i],at=e.offset_in_current_before_bytes;
 need(Number.isInteger(at)&&at>=0&&r.slice(at,at+e.before.length)===e.before,"forward source span "+e.role);
 if(e.kind==="insert")need(e.before===""&&r.split(e.anchor).length===2&&r.slice(at,at+e.anchor.length)===e.anchor
 &&e.anchor_before_offset===at&&e.anchor_after_offset===at+e.after.length,"unique exact insertion anchor "+e.role);
 else need(e.kind==="replace"&&e.before&&r.split(e.before).length===2,"complete existing method replacement "+e.role);
 r=r.slice(0,at)+e.after+r.slice(at+e.before.length);
 if(i===1)need(r===sumCandidate,"first two edits recover full original Sum candidate");
}
need(r===candidate,"four source edits recover complete mean candidate");
for(let i=C.edits.length-1;i>=0;i--){const e=C.edits[i],at=e.offset_in_current_after_bytes;
 need(r.slice(at,at+e.after.length)===e.after,"inverse source span "+e.role);
 r=r.slice(0,at)+e.before+r.slice(at+e.after.length);
 if(i===2)need(r===sumCandidate,"two mean insertions inverse to original Sum candidate");
}
need(r===canonical,"all four source edits inverse to complete canonical runtime");
need(adapter.includes("len(self.empty_checks) == 9")&&!adapter.includes("len(self.empty_checks) == 3")
 &&AC.after&&eq(AC.after,I.native_adapter),"derived adapter joins exact9 population");
let current=before;
function edit(old,newText,label){need(old!==newText&&old.length>0,"effective runner edit "+label);need(current.split(old).length===2,"unique runner edit "+label);
 const offset=current.indexOf(old);current=current.slice(0,offset)+newText+current.slice(offset+old.length);
 edits.push({ordinal:edits.length,label,offset_in_current_before_bytes:offset,offset_in_current_after_bytes:offset,before:old,after:newText});}
function all(old,newText,n,label){need(current.split(old).length-1===n,"exact count "+label);let cursor=0;for(let i=0;i<n;i++){const offset=current.indexOf(old,cursor);need(offset>=0,"existing ordered repeated edit "+label+"/"+i);current=current.slice(0,offset)+newText+current.slice(offset+old.length);edits.push({ordinal:edits.length,label:label+"/"+i,offset_in_current_before_bytes:offset,offset_in_current_after_bytes:offset,before:old,after:newText});cursor=offset+newText.length;}}
function editAtFirst(old,newText,label){need(old!==newText&&old.length>0,"effective repeated edit "+label);const offset=current.indexOf(old);need(offset>=0,"existing repeated edit "+label);
 current=current.slice(0,offset)+newText+current.slice(offset+old.length);edits.push({ordinal:edits.length,label,offset_in_current_before_bytes:offset,offset_in_current_after_bytes:offset,before:old,after:newText});}
edit('"""Actual isolated F32 dimensioned sum; original installed qualification remains separate."""',
 '"""Actual isolated F32 sum and mean; complete original Sum54 suite executes unchanged."""',"scope docstring");
edit('PREFIX="continuation/public_tensor_f32_dim_sum_v1/native-qualification-v1/"',
 'PREFIX="continuation/public_tensor_f32_mean_v1/native-qualification-v1/"',"isolated prefix");
all("heptatorch.public-f32-dim-sum.","heptatorch.public-f32-mean.",8,"current report schemas");
all("f32-dim-sum-","f32-mean-",4,"complete report transfer labels");
all("PASS_COMPLETE_DIM_SUM_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY",
 "PASS_COMPLETE_SUM_AND_MEAN_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY",2,"source verdict");
edit('    need(type(I["paired_cases"]) is int and I["paired_cases"]==54\n         and type(I["native_only_controls"]) is int and I["native_only_controls"]==2,\n         "fixed54 paired and2 native-only controls")',
 '    need(type(I["paired_cases"]) is int and I["paired_cases"]==100\n         and type(I["native_only_controls"]) is int and I["native_only_controls"]==7,\n         "fixed100 paired and7 native-only controls")',"fixed declared populations");
edit(block(current,"verify_component"),
 block(before,"verify_component").replace("def verify_component(","def verify_sum_component(")+fragments.verify_component,
 "whole old verifier retained before cumulative verifier");
edit(block(current,"validate_suite"),
 block(before,"validate_suite").replace("def validate_suite(","def validate_sum_suite(")+fragments.retained_suite_validator,
 "whole old suite validator retained before cumulative validator");
edit('candidate_Runtime_methods_changed=["_sum"],candidate_Tensor_methods_changed=["sum"]',
 'candidate_Runtime_methods_changed=["_sum","_mean"],candidate_Tensor_methods_changed=["sum","mean"]',"precise source-copy methods");
edit('prefix="heptatorch_f32_dim_sum_candidate"','prefix="heptatorch_f32_mean_candidate"',"isolated import namespace");
edit('              "--candidate",str(root/I["candidate"]["path"]),\n              "--component",str(root/I["component"]["path"]),"--output",str(controls_output)]',
 '              "--candidate",str(root/I["sum_parent"]["candidate"]["path"]),\n              "--component",str(root/I["sum_parent"]["component"]["path"]),"--output",str(controls_output)]',
 "original Sum23 receives exactly its frozen two-edit candidate");
edit('emit_complete_json("f32-mean-23-source-controls-report",control_raw)',
 'emit_complete_json("f32-mean-parent-sum-23-source-controls-report",control_raw)',"retained Sum23 label");
edit('        report["dim_sum_SOURCE_controls"]=23\n',
 '        report["dim_sum_SOURCE_controls"]=23\n'+fragments.mean_source_controls,"independent actual Mean49 source process");
edit('             and source_report["dim_sum_SOURCE_controls"]==23,',
 '             and source_report["dim_sum_SOURCE_controls"]==23\n             and source_report["actual_mean_source_control_processes"]==1\n             and source_report["mean_SOURCE_controls"]==49,',"collector requires both actual SOURCE processes");
all('        plan=decode(env["inputs"].read(root/I["plan"]["path"],I["plan"]))\n',
 '        plan=decode(env["inputs"].read(root/I["plan"]["path"],I["plan"]))\n        sum_plan=load_retained_sum_plan(base,env,root,I,plan)\n',2,"read and bind whole original Sum plan");
edit('        suite=adapter.module(env,root/I["programs"]["suite"]["path"],"interfaces_actual_suite")\n',
 '        retained_sum_suite=adapter.module(env,root/I["sum_parent"]["suite"]["path"],\n            "mean_retained_complete_original_sum_suite")\n        suite=adapter.module(env,root/I["programs"]["suite"]["path"],"interfaces_actual_suite")\n',
 "load actual complete original Sum suite through original module reader");
all("returned=suite.run_suite(api,plan)","returned=suite.run_suite(api,plan,retained_sum_suite)",2,"actual third-argument invocation");
edit("validate_suite(returned,plan,not reference)","validate_suite(returned,plan,not reference,sum_plan,base.encode)","child full retained report validation");
edit('validate_suite(suite_value,plan,backend=="native")',
 'validate_suite(suite_value,plan,backend=="native",sum_plan,base.encode)',"collector independently validates retained full Sum report");
edit('        candidate=I["candidate"],component=I["component"],suite=I["programs"]["suite"],plan=I["plan"],\n',
 '        candidate=I["candidate"],component=I["component"],suite=I["programs"]["suite"],plan=I["plan"],\n        retained_sum_suite=I["sum_parent"]["suite"],retained_sum_plan=I["sum_parent"]["plan"],\n',
 "child complete retained program identities");
edit('                     and value["suite"]==I["programs"]["suite"] and value["plan"]==I["plan"]\n',
 '                     and value["suite"]==I["programs"]["suite"] and value["plan"]==I["plan"]\n                     and value["retained_sum_suite"]==I["sum_parent"]["suite"]\n                     and value["retained_sum_plan"]==I["sum_parent"]["plan"]\n',
 "collector checks complete retained program identities");
edit('and len(readback["complete_empty_Owner_checks"])==3,',
 'and len(readback["complete_empty_Owner_checks"])==9,',"all nine actual original empty Owner proofs");
edit("                    for role in (\"runtime_report\",\"runtime_state\",\"original_event_readback\",\"original_event_log\",\n",fragments.native_empty_join+"                    for role in (\"runtime_report\",\"runtime_state\",\"original_event_readback\",\"original_event_log\",\n","join full original and new empty proofs to actual suite reports");
edit('need(len(report["complete_comparisons"])==108,"all54 comparisons for each real cold image")',
 'need(len(report["complete_comparisons"])==200,"all100 comparisons for each real cold image")',"two complete actual100 comparisons");
edit('report["native_only_controls_passed"]=4','report["native_only_controls_passed"]=14',"seven controls for each of two cold images");
edit('report["complete_original_empty_Owner_proofs"]=6','report["complete_original_empty_Owner_proofs"]=18',"nine proofs for each of two cold images");
edit('PASS_ISOLATED_F32_DIM_SUM_NATIVE_AND_FIXED_TORCH_54X2',
 'PASS_ISOLATED_F32_SUM_AND_MEAN_NATIVE_AND_FIXED_TORCH_100X2',"exact finite successful population verdict");
edit('FAIL_ISOLATED_F32_DIM_SUM_ACTUAL_QUALIFICATION',
 'FAIL_ISOLATED_F32_SUM_AND_MEAN_ACTUAL_QUALIFICATION',"accurate failure verdict");
const after=current;
let inverse=after;
for(let i=edits.length-1;i>=0;i--){const e=edits[i],at=e.offset_in_current_after_bytes;need(inverse.slice(at,at+e.after.length)===e.after,"exact runner inverse "+i);
 inverse=inverse.slice(0,at)+e.before+inverse.slice(at+e.after.length);}
need(inverse===before,"entire original Sum54 runner restored by exact reverse edits");
const preserved=["need","identity","emit_complete_json","fixed","module","complete_error","fresh","boundary_environment","decode","installation_inputs","ProgressAPI","TorchAPI","initialize_observer","verify_process","main"];
for(const name of preserved)need(block(after,name)===block(before,name),"complete original helper unchanged "+name);
need(block(after,"verify_sum_component")===block(before,"verify_component").replace("def verify_component(","def verify_sum_component("),"original complete two-method verifier preserved with name only");
need(block(after,"validate_sum_suite")===block(before,"validate_suite").replace("def validate_suite(","def validate_sum_suite("),"original entire54 suite validator preserved with name only");
need(after.split("returned=suite.run_suite(api,plan,retained_sum_suite)").length===3,"both actual child backends execute old full suite via new suite argument");
need(after.includes('controlled["sum_parent_methods_preserved_verbatim"] is True'),"new49 controls assert frozen parent source preservation");
need(!after.includes("len(readback[\"complete_empty_Owner_checks\"])==3"),"collector no stale three-proof population");
return {schema:"heptatorch.public-f32-mean.complete-runner-derivation.v1",status:"PASS_FINITE_SOURCE_FORWARD_AND_WHOLE_INVERSE_ONLY",
 inputs:I,checks,check_count:checks.length,literal_edits:edits,before:{pin:I.donor_runner,complete_utf8:before},
 after:{path:I.output_path,...H.identity(after),complete_utf8:after},
 inverse:{...H.identity(inverse),complete_utf8:inverse,whole_before_equal:inverse===before},
 preserved_complete_helpers:preserved,original_sum_verifier_and_validator_preserved:true,
 original_sum_suite_execution_required:true,actual_CPython:false,actual_Torch:false,actual_native:false,
 candidate_installation_admitted:false,full_PyTorch_qualification:false};
}
