"use strict";
function reviewCombined22NegativeAtomicity(input, identity){
 const checks=[]; const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function need(ok,label,detail=null){checks.push({label,pass:!!ok,detail});if(!ok)throw new Error("combined22 negative source review: "+label);}
 function equal(a,b,label){need(eq(a,b),label,{actual:a,expected:b});}
 equal(identity.identity(JSON.stringify(input,null,2)+"\n"),{"bytes":1724654,"sha256":"1336115f61bee3e72f386f2a9e1015ec6a119a43f177a0be71f00a6cb95b1bc6"},"entire fixed source input");
 equal(input.commit,"665af54df3d146bd48b41fa6cb0774b9f5b0d05e","original failed application head");
 for(const [name,x] of Object.entries(input.files))equal(identity.identity(x.content),{bytes:x.bytes,sha256:x.sha256},"entire actual-head source "+name);
 for(const [name,x] of Object.entries(input.dependency_files))equal(identity.identity(x.content),{bytes:x.bytes,sha256:x.sha256},"entire fixed predecessor or official source "+name);
 const files=input.files,d=input.dependency_files;
 const prov=JSON.parse(files["source-provenance.json"].content),fixture=JSON.parse(files["fixtures.json"].content),contract=JSON.parse(files["contract.json"].content);
 const w=JSON.parse(input.workflow.raw),steps=Object.values(w.jobs)[0].steps;
 equal(identity.identity(input.workflow.raw),{bytes:input.workflow.bytes,sha256:input.workflow.sha256},"entire actual workflow");
 const sourceStep=steps.find(x=>x.name==="Verify every complete unchanged22 application source and original custody file");
 need(!!sourceStep,"actual source-pin step retained");
 const sourceMatch=sourceStep.run.match(/expected = (\{[^\n]+\})\nfields = /);
 need(!!sourceMatch,"exact complete workflow expected input table");
 const expected=JSON.parse(sourceMatch[1]);
 for(const[name,x]of Object.entries(files))equal(expected[x.path],identity.identity(x.content),"actual workflow-bound source "+name);
 const deriv=prov.whole_source_derivations.find(x=>x.file==="torch_case.py");
 equal(deriv.complete_original,d.original3424_torch_case.content,"original3424 full body independently rereceived");
 let s=deriv.complete_original;const stages=[];
 for(const [i,e]of deriv.ledger.edits.entries()){
  equal(identity.identity(s),e.original,"before whole ledger "+i);
  need(s.slice(e.at,e.at+e.before.length)===e.before,"exact coordinate old text "+i);
  need(s.split(e.before).length===2,"unique whole old text "+i);
  const before=s;s=s.slice(0,e.at)+e.after+s.slice(e.at+e.before.length);
  equal(identity.identity(s),e.current,"after whole ledger "+i);
  need(s.split(e.after).length===2,"unique whole new text "+i);
  need(s.replace(e.after,e.before)===before,"global whole inverse "+i);
  need(s.slice(0,e.at)+e.before+s.slice(e.at+e.after.length)===before,"coordinate whole inverse "+i);
  stages.push({index:i,label:e.label,before:e.original,after:e.current});
  if(i===1)equal(s,d.previous3434_torch_case.content,"complete39a intermediate independently rereceived");
 }
 equal(s,files["torch_case.py"].content,"exact entire current Torch adapter from four original edits");
 function fn(text,name){
  const re=new RegExp("^def "+name+"\\(","m"),m=re.exec(text);need(!!m,"whole Python definition "+name);const tail=text.slice(m.index),next=/\n(?:def |class |if __name__)/.exec(tail.slice(1));return next?tail.slice(0,next.index+1):tail;
 }
 const oldTrajectory=fn(d.original3424_torch_case.content,"trajectory"),currentTrajectory=fn(s,"trajectory");
 equal(identity.identity(oldTrajectory),identity.identity(currentTrajectory),"complete numerical trajectory and all negatives byte identical");
 need(oldTrajectory===currentTrajectory,"all original trajectory bytes unchanged");
 const oldCompare=fn(d.original3424_torch_case.content,"compare_trajectory"),currentCompare=fn(s,"compare_trajectory");
 need(oldCompare.includes('need(event["actual_all_leaf_gradients_none"] is True,'),"original unconditional negative all-none compatibility assertion");
 need(currentCompare.includes("# Any partial Torch gradient accumulation stays visible as a real\n            # compatibility failure; never clear it to fit the native result."),"original intentional partial-gradient incompatibility comment retained");
 const n0=currentTrajectory.indexOf("    def negative("),n1=currentTrajectory.indexOf("\n    for name, row in recipe[",n0),negative=currentTrajectory.slice(n0,n1);
 need(n0>=0&&n1>n0,"complete local negative helper");
 need(negative.includes("actual_leaf_gradients_before=before, actual_leaf_gradients_after=after"),"whole before and after gradients are recorded");
 need(negative.includes("actual_all_leaf_gradients_none=all(v is None for v in after.values())"),"all-none is derived from actual after state");
 need(negative.includes("except RuntimeError as error:"),"only actual RuntimeError is semantic refusal");
 need(!negative.includes(".grad = None")&&!negative.includes(".zero_"),"negative capture never erases actual side effects");
 need(currentTrajectory.includes('for name in required:\n                tensors[name].grad = None\n            negative("after-freed-ordinary57",'),"all required gradients cleared before third backward");
 need(currentTrajectory.includes('negative("wrong-seed-atomic-refusal"')&&currentTrajectory.includes('negative("backward-first-retained"'),"wrong-seed and Saved failure events retained");
 const cases=files["cases.py"].content;
 need(cases.includes('if expected:\n            need(current == before and not replies, "entire native refusal preserves Owner/pointer/live")'),"every expected native refusal enforces complete atomic Owner");
 need(cases.includes('need(one(call([91, tokens[name]], "refused-backward-zero-gradient:" + name))["value"] == 0,\n                         "failed backward commits no leaf gradient")'),"Saved-failure native branch explicitly requires each leaf gradient absent");
 need(cases.includes('call([57, root, seed, 0], "after-freed-ordinary57", recipe["freed_backward_expected_error"])'),"third native backward preserves original recipe error");
 need(cases.includes('need(one(call([92, tokens[name], 0], "clear-second-binding:" + name))["value"] == 1,'),"native second leaf bindings cleared normally before freed refusal");
 const fields=["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset_elements","version","requires_grad","is_leaf","is_view","logical_bytes","logical_bytes_hex","storage_bytes_hex"];
 const q=files["qualify.py"].content,match=q.match(/TENSOR_FIELDS = \(([\s\S]*?)\)\n/);
 need(!!match,"original complete Tensor field tuple");
 equal([...match[1].matchAll(/"([^"]+)"/g)].map(x=>x[1]),fields,"all fourteen original fields");
 need(q.includes('actual["grad_fn"] is not None')&&q.includes('reference["device"] == "cpu"'),"history presence and actual CPU device remain");
 need(q.includes('a = adapter.compare_trajectory(left, target, item, tensor_equal)')&&q.includes('b = adapter.compare_trajectory(right, target, item, tensor_equal)'),"both actual cold trajectories use entire semantic comparator");
 need(q.includes('left == right')&&q.includes('before == after and G.identity(before)'),"complete paired trajectories and Owner bytes remain required");
 const ref=files["reference.py"].content;
 need(ref.includes('result["trajectories"].append(observed)')&&ref.includes('actual_semantic == 29 and actual_wire == 0'),"reference preserves twenty-nine actual exceptions");
 need(ref.includes('G.dump(output / "report.json", result)')&&ref.includes("finally:"),"reference full report persisted on normal or exceptional return");
 equal(fixture.cases.length,22,"entire original twenty-two cases");
 equal(identity.identity(files["fixtures.json"].content),prov.previous_current3434_application.complete_local_input_pins["fixtures.json"],"whole fixture unchanged from previous actual3434 application");
 const eventRows=[];let observations=0,frames=0,owners=0,refusals=0,wrong=0,saved=0,freed=0;
 for(const[i,item]of fixture.cases.entries()){
  const r=item.recipe,p=item.plan,required=Object.entries(r.inputs).filter(([,x])=>x.requires).map(([name])=>name);
  need(!("forward_refusal" in r),"positive forward recipe retained "+i);
  const expectedNeg=[];
  if("wrong_seed"in r){expectedNeg.push({label:"wrong-seed-atomic-refusal",error:r.wrong_seed_expected_error});wrong++;}
  if(r.backward_expected_error){expectedNeg.push({label:"backward-first-retained",error:r.backward_expected_error});saved++;}else{expectedNeg.push({label:"after-freed-ordinary57",error:r.freed_backward_expected_error});freed++;}
  const actualPlan=p.complete_noninitial_event_templates.filter(x=>expectedNeg.some(y=>y.label===x.label)).map(x=>({label:x.label,error:x.expected_status}));
  equal(actualPlan,expectedNeg,"all negative event order and statuses "+i);
  need(p.complete_tensor_observation_labels.length===p.tensors,"whole observation population "+i);
  observations+=p.tensors;frames+=p.public_frames;owners+=p.owner_observations;refusals+=p.refusals;
  eventRows.push({index:i,name:r.name,required_leaves:required,operations:r.operations,negative_events:expectedNeg,mutation:r.pre_backward_mutation??null,expected_negative_binding_precondition:"Every required leaf is unbound before this negative call by construction or explicit original clear. Actual reference retains all before/after fields.",reference_effects_actual:null,native_failure_contract:"entire Owner/pointer/live unchanged; no leaf-gradient commit"});
 }
 equal({wrong,saved,freed,total:wrong+saved+freed},{wrong:7,saved:2,freed:20,total:29},"complete negative boundary partition");
 equal({observations,frames,owners,refusals},{observations:449,frames:2115,owners:2685,refusals:285},"whole original single-cold census retained");
 equal(contract.supervision_seconds,{private_venv:120,each_original_installation_or_materialization:900,cold_binding:900,actual_reference:300,actual_native:1800,pure_replay:900,qualification:900},"all original supervisor budgets retained");
 const engine=d["official:torch/csrc/autograd/engine.cpp"].content,acc=d["official:torch/csrc/autograd/functions/accumulate_grad.cpp"].content,sv=d["official:torch/csrc/autograd/saved_variable.cpp"].content,aut=d["official:torch/autograd/__init__.py"].content;
 for(const [label,text,needles]of [
 ["engine",engine,["if (task.fn_ && !local_graph_task->has_error_.load())","thread_on_exception(local_graph_task, task.fn_, e);","graph_task->set_exception(std::current_exception(), fn);","if (!has_error_.exchange(true))","future_result_->setError(std::move(eptr));","auto outputs = call_function(graph_task, func, inputs);","fn.release_variables();","} else if (--it->second == 0)"]],
 ["leaf accumulator",acc,["Node(/*sequence_nr=*/UINT64_MAX)","at::Tensor& variable_grad = variable.mutable_grad();","variable_grad = std::move(grad_update);","AccumulateGrad::accumulateGrad("]],
 ["Saved validation",sv,["Variable SavedVariable::unpack(","TORCH_CHECK(hooks_, ERR_BACKWARD_TWICE);","if (saved_version_ != current_version)","TORCH_CHECK(false, std::move(message).str());"]],
 ["Python backward",aut,['"Mismatch in shape: grad_output["',"_make_grads(tensors, grad_tensors_, is_grads_batched=False)","accumulate_grad=True"]]
 ])for(const needle of needles)need(text.includes(needle),"fixed official complete source evidence "+label+": "+needle);
 const backward=fn(aut,"backward");
 need(backward.indexOf("_make_grads(tensors")<backward.indexOf("_engine_run_backward("),"wrong-shape normalization rejects before autograd engine");
 const exceptionStart=engine.indexOf("void Engine::thread_on_exception("),exceptionEnd=engine.indexOf("\nnamespace {",exceptionStart);
 const exceptionBody=engine.slice(exceptionStart,exceptionEnd);
 need(!exceptionBody.includes("mutable_grad")&&!exceptionBody.includes("reset"),"official thread exception handler propagates error without leaf restoration");
 const setStart=engine.indexOf("void GraphTask::set_exception_without_signal("),setEnd=engine.indexOf("\nstatic variable_list",setStart);
 const setBody=engine.slice(setStart,setEnd);
 need(!setBody.includes("mutable_grad")&&!setBody.includes("reset"),"official GraphTask exception path marks error and future without leaf restoration");
 return {schema:"heptatorch.combined22-negative-atomicity.source-review.v1",status:"PASS_ORIGINAL_NEGATIVE_CONTRACT_AND_FIXED_TORCH_SOURCE_AUDIT_ONLY",check_count:checks.length,complete_checks:checks,source:contract.source,complete_Torch_adapter_derivation:stages,complete_original_numerical_trajectory:identity.identity(currentTrajectory),complete_negative_helper:negative,complete_event_matrix:eventRows,complete_original_fields:fields,original_budgets:contract.supervision_seconds,official_error_handler:{thread_on_exception:exceptionBody,GraphTask_exception:setBody},conclusions:{assertion_newly_introduced:false,reference_negative_state_cleared_by_adapter:false,old_gate_requires_complete_native_atomicity:true,fixed_Torch_has_global_leaf_gradient_rollback:false,preengine_wrong_shape_error_remains_distinct:true,actual_first_case:null,actual_first_negative_label:null,actual_changed_leaf_bindings:null,missing_evidence:"Complete original application/reference/native/pure/qualification reports; first failing case and exact before/after remain unknown to this source review.",source_risk_examples:[{case_index:13,name:fixture.cases[13].recipe.name},{case_index:21,name:fixture.cases[21].recipe.name}],source_risk_is_not_actual_diagnosis:true,old22_expected_values_or_failure_changed:false,native_or_Torch_executed_by_review:false,qualification_transferred:false}};
}
