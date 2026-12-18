(function(){
 const B=eval(load("byte_helper"))(),enc=eval(load("utf8encode_source"));
 const pin=s=>({bytes:enc(s).length,sha256:B.sha256(enc(s))});
 const parent=load("singlemul_r157_native_final_packet"),old=parent.files["controller.py"].text;
 const replacements=[
 ["new80 admission","new168 admission",1],
 ["singlemul80","broadcast168",2],
 ["r157.v1","r158.v1",1],
 ["F64_MULTIPLICATION","F64_BROADCAST",2],
 ["ACTUAL_MULTIPLICATION","ACTUAL_BROADCAST",2],
 ["PAIRED3400_COLD","PAIRED3405_COLD",1],
 ["native80","native168",6],
 ["pure80","pure168",4],
 ["PASS_80_","PASS_168_",2],
 ["PASS_ALL80_","PASS_ALL168_",2],
 ["cases=80","cases=168",2],
 ['value["cases"]==value["sessions"]==80','value["cases"]==value["sessions"]==168',1],
 ['value["actual_backward_calls"]==204 and value["genuine_Saved_errors"]==16','value["actual_backward_calls"]==444 and value["genuine_Saved_errors"]==15',1],
 ['value["successful_backward_calls"]==188','value["successful_backward_calls"]==429',1],
 ['value["reference_cases"]==80 and value["reference_events"]==240 and value["reference_backwards"]==204','value["reference_cases"]==168 and value["reference_events"]==480 and value["reference_backwards"]==444',1],
 ['value["all80_forward_and_declared_backward_lifecycle_equivalence_claimed"] and value["new_same_shape_single_grad_cases"]==80','value["all168_forward_and_declared_backward_lifecycle_equivalence_claimed"] and value["bounded_broadcast_leaf_cases"]==168',1],
 ['value["legacy_single_grad_numeric_cases"]','value["old_scope_control_cases"]',1],
 ["events=240,backwards=204,genuine_saved_errors=16,successful_backward_calls=188","events=480,backwards=444,genuine_saved_errors=15,successful_backward_calls=429",1],
 ["all160_individual_case_reports_reread","all336_individual_case_reports_reread",1]
 ];
 let current=old;const edits=[];
 for(const [before,after,count]of replacements){const got=current.split(before).length-1;if(got!==count)throw Error("controller count "+JSON.stringify({before,count,got}));current=current.split(before).join(after);edits.push({before,after,count});}
 let inverse=current;
 for(const e of edits.slice().reverse()){if(inverse.split(e.after).length-1!==e.count)throw Error("controller inverse count "+e.after);inverse=inverse.split(e.after).join(e.before);}
 if(inverse!==old)throw Error("whole original controller inverse");
 const prior=JSON.parse(parent.files["controller-inverse.json"].text);let priorRestored=old;
 for(const e of prior.edits.slice().reverse()){if(priorRestored.split(e.after).length-1!==e.count)throw Error("parent controller inverse count");priorRestored=priorRestored.split(e.after).join(e.before);}
 if(priorRestored!==parent.files["original-singlediv80-controller.py"].text)throw Error("whole complete parent controller");
 return {source:current,proof:{schema:"heptatorch.broadcast168.complete-native-controller-inverse.r158.v1",original:pin(old),effective:pin(current),basis:"original-singlemul80-controller.py",edits,whole_original_inverse:true,all_original_PID_stream_EOF_cleanup_and_reference_observation_predicates_preserved:true,old_controller_ancestor_inverse:pin(parent.files["controller-inverse.json"].text),runtime_configuration_pending:true,native_executed:false,Torch_executed:false}};
})