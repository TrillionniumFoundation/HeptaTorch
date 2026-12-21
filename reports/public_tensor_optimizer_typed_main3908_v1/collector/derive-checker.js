function deriveTypedPublicChecker(I,U,G){
 let text=I.before.raw;const before=text,edits=[],checks=[];
 const need=(v,m)=>{if(!v)throw Error(m);checks.push({label:m,passed:true,scope:"SOURCE_ONLY"});};
 need(G(text,U)===I.before.pin.blob_sha&&U.identity(text).sha256===I.before.pin.sha256,"complete old source checker");
 function edit(label,a,b,want=1){let at=0,n=0;while((at=text.indexOf(a,at))>=0){edits.push({ordinal:edits.length,label,offset:at,before:a,after:b});text=text.slice(0,at)+b+text.slice(at+a.length);at+=b.length;n++;}need(n===want,"exact "+label);}
 for(const [a,b] of [["public_tensor_optimizer_main3908_v1","public_tensor_optimizer_typed_main3908_v1"],["heptatorch.optimizer3924.","heptatorch.optimizer3924.typed-state."],["71187259a6a4ed27b5609b1f48f47505ddac61d2272f66baa115cadd5f06b609",I.common.sha256],["12901676","12902812"],["ee3eabee9e9c7007a8f4f56096313d70609cdcfa3d06ac33056fb881298d9293",I.source.sha256],["43728","43729"],["32638","32639"],["32645","32646"]]){
  const n=text.split(a).length-1;if(n)edit("typed source identity "+a,a,b,n);
 }
 edit("relative typed-unit delta","changed_units=14,whole_unchanged_units=50","changed_units=1,whole_unchanged_units=63");
 edit("thirty actual reference cases",'spec["actual_gate"]["shared_reference_cases"]==15','spec["actual_gate"]["shared_reference_cases"]==30');
 edit("sixty exact cold comparisons",'spec["actual_gate"]["exact_comparisons"]==30','spec["actual_gate"]["exact_comparisons"]==60');
 edit("four original Owners",'spec["actual_gate"]["original_Owners_per_native_worker"]==2','spec["actual_gate"]["original_Owners_per_native_worker"]==4');
 edit("correct new Runtime beforeimage",'"Module Runtime to own3924 Runtime"','"own3924 Runtime to typed3924 Runtime"');
 edit("full original and typed scenario list",'len(scenario.CASE_NAMES)==15','len(scenario.CASE_NAMES)==30');
 edit("typed models preserve whole original result",'and interface_result["actual_math_qualification"] is False,','and interface_result["actual_tensor_math"] is False\n            and interface_result["actual_Owner_started"] is False\n            and interface_result["original_complete_result"]["actual_math_qualification"] is False,');
 edit("new report status","PASS_COMPLETE_OWN3924_PUBLIC_NATIVE_SOURCE_INTERFACE_ONLY","PASS_COMPLETE_TYPED3924_PUBLIC_NATIVE_SOURCE_INTERFACE_ONLY");
 const anchor='        \"complete package and finite joint execution scope\")';
 edit("independent typed contract policy",anchor,anchor+'\n    C.need(len(spec["shared_scenarios"])==len(set(spec["shared_scenarios"]))==30\n        and spec["typed_policy"]==dict(SGD_parameter_dtypes=[0],AdamW_parameter_dtypes=[0,4],\n            moment_dtype="parameter",scalar_step_dtypes=[0,4],cast_opcode=60018,\n            import_opcode=60202,Python_tensor_arithmetic=False),\n        "exact typed algorithm/width/cast/independent-step contract")');
 let inverse=text;for(const e of [...edits].reverse()){need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"inverse "+e.ordinal);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}
 need(inverse===before,"whole old source checker inverse");
 return {schema:"heptatorch.optimizer3924.typed-state.checker-derivation.v1",before:{...I.before.pin,complete_utf8:before},after:{blob_sha:G(text,U),...U.identity(text),complete_utf8:text},complete_edits:edits,complete_checks:checks,actual_CPython:false,actual_native:false,actual_Torch:false};
}