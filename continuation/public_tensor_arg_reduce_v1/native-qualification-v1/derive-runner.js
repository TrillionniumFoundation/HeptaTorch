"use strict";
function deriveArgReduceQualificationRunner(I,B,H){
  let checked=0;
  const checks=[],reads=[];
  function need(ok,label){if(!ok)throw new Error(label);checked++;checks.push(label);}
  function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
  function whole(pin){const raw=B[pin.blob_sha];need(typeof raw==="string","whole input available "+pin.path);const q=H.identity(raw);need(q.blob_sha===pin.blob_sha&&q.bytes===pin.bytes&&q.sha256===pin.sha256,"three complete identities "+pin.path);reads.push(pin);return raw;}
  need(I.schema==="heptatorch.public.arg-reduce.runner-construction-input.v1","fixed runner input schema");
  const before=whole(I.donor_runner),F=JSON.parse(whole(I.fragments)),plan=JSON.parse(whole(I.plan));
  need(F.schema==="heptatorch.public.arg-reduce.actual-runner-authored-fragments.v1"&&F.source_control_count===46,"fixed two authored verifier/source functions");
  need(eq(F.donor_runner,I.donor_runner),"entire fixed donor join");
  need(Array.isArray(plan.paired_cases)&&plan.paired_cases.length>0&&new Set(plan.paired_cases.map(x=>x.name)).size===plan.paired_cases.length,"actual fixed plan unique paired rows");
  need(Array.isArray(plan.native_only_controls)&&plan.native_only_controls.every(x=>typeof x==="string")&&new Set(plan.native_only_controls).size===plan.native_only_controls.length,"actual fixed native-only names");
  const population={paired:plan.paired_cases.length,native_controls:plan.native_only_controls.length,empty_per_cold:plan.native_empty_owner_proofs_per_cold_execution,source_controls:46};
  need(Number.isSafeInteger(population.empty_per_cold)&&population.empty_per_cold>=0,"explicit fixed per-cold empty proof population");
  need(I.output_path==="continuation/public_tensor_arg_reduce_v1/native-qualification-v1/run_arg_reduce.py","exact isolated program path");
  let current=before;const edits=[];
  function count(s,x){return s.split(x).length-1;}
  function editAt(at,old,next,label){need(Number.isSafeInteger(at)&&at>=0&&current.slice(at,at+old.length)===old,"exact current span "+label);const offset=H.utf8(current.slice(0,at)).length;edits.push({offset_in_current_before_bytes:offset,before:old,after:next,label});current=current.slice(0,at)+next+current.slice(at+old.length);}
  function one(old,next,label){need(count(current,old)===1,"unique exact literal "+label);editAt(current.indexOf(old),old,next,label);}
  function all(old,next,label){const total=count(current,old);need(total>0,"complete literal population "+label);let start=0;for(let n=0;n<total;n++){const at=current.indexOf(old,start);need(at>=0,"ordered literal "+label+" "+n);editAt(at,old,next,label+" "+n);start=at+next.length;}}
  function top(raw,name){const escaped=name.replace(/[.*+?^$()|[\]\\]/g,"\\$&");const m=new RegExp("^(?:def|class) "+escaped+"(?:\\(|:)","m").exec(raw);need(!!m,"whole top-level source "+name);const tail=raw.slice(m.index+1),n=/\n(?:def|class) [A-Za-z_]\w*(?:\(|:)/.exec(tail);return raw.slice(m.index,n?m.index+1+n.index+1:raw.length);}
  one(F.complete_verifier_before,F.complete_verifier_after,"whole two-insertion component verifier");
  one(F.complete_source_before,F.complete_source_after,"whole original32 plus actual process smoke and new46 SOURCE stage");
  one('"""Actual isolated F32 dimensioned sum; original installed qualification remains separate."""','"""Actual isolated argmin and argmax; original installed qualification remains separate."""',"accurate qualification scope docstring");
  one('PREFIX="continuation/public_tensor_f32_dim_sum_v1/native-qualification-v1/"','PREFIX="continuation/public_tensor_arg_reduce_v1/native-qualification-v1/"',"isolated program prefix");
  all("heptatorch.public-f32-dim-sum.","heptatorch.public-arg-reduce.","actual schemas");
  one('I["paired_cases"]==54','I["paired_cases"]=='+population.paired,"fixed paired population");
  one('I["native_only_controls"]==2,','I["native_only_controls"]=='+population.native_controls+'\n         and type(I["empty_owner_proofs_per_cold_execution"]) is int\n         and I["empty_owner_proofs_per_cold_execution"]=='+population.empty_per_cold+',',"fixed native and empty populations");
  one('"fixed54 paired and2 native-only controls"','"fixed'+population.paired+' paired, '+population.native_controls+' native-only controls and '+population.empty_per_cold+' empty Owner proofs per cold"',"accurate fixture population message");
  one('component["canonical_before"]','component["before"]',"actual arg component before field");
  one('candidate_Runtime_methods_changed=["_sum"],candidate_Tensor_methods_changed=["sum"],','candidate_Runtime_methods_changed=["_arg_reduce"],candidate_Tensor_methods_changed=["argmin","argmax"],',"exact candidate methods");
  one('"heptatorch_f32_dim_sum_candidate"','"heptatorch_arg_reduce_candidate"',"separate import namespace");
  one('"PASS_ACTUAL_PUBLIC_F32_DIM_SUM_ONLY"','"PASS_ACTUAL_PUBLIC_ARG_REDUCTIONS_ONLY"',"actual suite verdict");
  one('need(len(rows)==54 and','need(len(rows)=='+population.paired+' and',"all paired suite rows");
  one('need(len(controls)==2 and','need(len(controls)=='+population.native_controls+' and',"all native-only suite rows");
  one('"two actual native closed-handle controls"','"all fixed actual native-only controls"',"native control scope description");
  one('source_report["status"]=="PASS_COMPLETE_DIM_SUM_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY"','source_report["status"]=="PASS_COMPLETE_ARG_REDUCE_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY"',"complete source stage verdict join");
  one('source_report["actual_dim_sum_source_control_processes"]==1','source_report["actual_arg_reduce_source_control_processes"]==1',"actual SOURCE child join");
  one('source_report["dim_sum_SOURCE_controls"]==23','source_report["arg_reduce_SOURCE_controls"]==46',"SOURCE46 exact population join");
  one('len(readback["complete_empty_Owner_checks"])==3','len(readback["complete_empty_Owner_checks"])=='+population.empty_per_cold,"complete original empty Owner readback population");
  one('need(len(report["complete_comparisons"])==108,"all54 comparisons for each real cold image")','need(len(report["complete_comparisons"])=='+population.paired*2+',"all'+population.paired+' comparisons for each real cold image")',"two-cold complete comparisons");
  one('report["native_only_controls_passed"]=4','report["native_only_controls_passed"]='+population.native_controls*2,"two-cold actual native controls");
  one('report["complete_original_empty_Owner_proofs"]=6','report["complete_original_empty_Owner_proofs"]='+population.empty_per_cold*2,"two-cold complete empty Owner proofs");
  one('"PASS_ISOLATED_F32_DIM_SUM_NATIVE_AND_FIXED_TORCH_54X2"','"PASS_ISOLATED_ARG_REDUCTIONS_NATIVE_AND_FIXED_TORCH_'+population.paired+'X2"',"actual qualification pass scope");
  one('"FAIL_ISOLATED_F32_DIM_SUM_ACTUAL_QUALIFICATION"','"FAIL_ISOLATED_ARG_REDUCTIONS_ACTUAL_QUALIFICATION"',"actual qualification failure scope");
  all("f32-dim-sum-","arg-reduce-","complete original report transport labels");
  need(!current.includes("public-f32-dim-sum")&&!current.includes("F32_DIM_SUM")&&!current.includes("actual_dim_sum_source_control_processes")&&!current.includes('"dim_sum_SOURCE_controls"'),"no stale donor role or qualification label");
  need(top(current,"verify_component")===F.complete_verifier_after&&top(current,"source")===F.complete_source_after,"authored complete functions retained exactly");
  const unchanged=["need","identity","emit_complete_json","fixed","module","complete_error","fresh","boundary_environment","decode","installation_inputs","ProgressAPI","TorchAPI","initialize_observer","verify_process","main"];
  const preserved=[];
  for(const name of unchanged){const old=top(before,name),after=top(current,name);need(old===after,"whole original helper unchanged "+name);preserved.push({name,identity:H.identity(old)});}
  const after=current;
  for(const e of [...edits].reverse()){
    const at=e.offset_in_current_before_bytes;
    need(H.utf8(current.slice(0,at)).length===at&&current.slice(at,at+e.after.length)===e.after,"exact sequential byte inverse "+e.label);
    current=current.slice(0,at)+e.before+current.slice(at+e.after.length);
  }
  need(current===before,"complete original runner restored byte for byte");
  return {schema:"heptatorch.public.arg-reduce.runner-construction-return.v1",source_only:true,actual_CPython:false,actual_Torch:false,actual_native:false,checked,complete_checks:checks,complete_fixed_read_callbacks:reads,population,output:{path:I.output_path,...H.identity(after)},complete_after:after,complete_before:before,complete_forward_inverse_edits:edits,whole_inverse:H.identity(current),complete_original_helpers_preserved:preserved,scope:{actual_original_supervisor_and_600_second_children_unchanged:true,original_canonical_installation_not_modified:true,complete_candidate_package_copy:true,real_canonical_values_path_and_Runtime_Owner_EventJournal_unchanged:true,no_numerical_mock:true,fixed_plan_used_for_all_populations:true}};
}
