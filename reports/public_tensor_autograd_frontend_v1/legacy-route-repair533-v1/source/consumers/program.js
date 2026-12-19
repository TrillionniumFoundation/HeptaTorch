function replayAutograd533LegacyConsumers(input,U) {
  const checks=[];
  function need(ok,name){checks.push({name,passed:!!ok});if(!ok)throw Error("legacy consumers: "+name);}
  const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),ns="tools/public_tensor_autograd_frontend_v1/",ts="tests/public_tensor_autograd_frontend_v1/",rs="tests/public_tensor_autograd_reference_v1/";
  need(input.schema==="heptatorch.public.autograd533.legacy-route-consumer-input.v1","exact schema");
  need(Object.keys(input.complete_before).length===6&&eq(Object.keys(input.complete_before),Object.keys(input.complete_after)),"six complete affected consumers");
  const complete_files={};
  for(const [path,before] of Object.entries(input.complete_before)){
    let raw=before;
    for(const e of input.complete_edits[path]){need(raw.slice(e.offset,e.offset+e.before.length)===e.before,path+" forward "+e.label);raw=raw.slice(0,e.offset)+e.after+raw.slice(e.offset+e.before.length);}
    need(raw===input.complete_after[path],path+" entire forward");
    let inverse=raw;
    for(const e of [...input.complete_edits[path]].reverse()){need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,path+" inverse "+e.label);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}
    need(inverse===before,path+" complete original restored");
    complete_files[path]=raw;
  }
  const controls=complete_files[ts+"ownership_controls.py"],old=input.complete_before[ts+"ownership_controls.py"];
  need(controls.replace(input.complete_non_native_addition,"")===old,"all ten previous controls byte-identical");
  need((controls.match(/class CanonicalMatmulFixture:/g)||[]).length===1,"one explicit non-native fixture");
  for(const snippet of ["api.Runtime._matmul(tracked, left, tracked.right)","api.Runtime._grad(tracked, left)","for unused in range(3):",
    "grad_acquires=False, matmul_operand=True","result._grad_acquires is not False or result._matmul_operand is not False",
    "type(error) is not NotImplementedError","plain.calls != before_calls","actual_Runtime_or_Session_created=False"]){
    need(controls.includes(snippet),"actual production-method control "+snippet);
  }
  need(!input.complete_non_native_addition.includes("api.Runtime(")&&!input.complete_non_native_addition.includes("Session(")&&!/\bsubprocess\.[A-Za-z_]\w*\s*\(/.test(input.complete_non_native_addition),"addition constructs no Runtime, Session or subprocess");
  const rb=complete_files[ts+"readback.py"];
  need(!rb.includes("pending_acquire")&&!rb.includes("selected = set()")&&!rb.includes("balance-selected-acquisition"),"no acquired-reference inference in current native reader");
  need(rb.includes("opcode == 57 and status in (2, 5, 10)")&&!rb.includes("status in (2, 5, 7)"),"exact three native backward refusal statuses, no union");
  need(rb.includes("wanted_refusals == [5, 2, 5, 2, 2, 10]"),"exact six fixture refusals");
  need(rb.includes('all(row["complete_gradient_acquire_balances"] == [] for row in sessions)'),"all three sessions require zero balances");
  need(rb.includes('active.pop(words[1])\n            released.append(words[1])\n            item["released_handle"] = words[1]'),"every public41 is accounted as a real release");
  need(rb.includes('len(released) == len(history) and set(released) == set(history)'),"whole generation/release census unchanged");
  for(const snippet of ["before == after","event[\"complete_Owner_equal\"] is True","bytes(actual) == wanted","len(captures) == len(expected_raw_captures) == 220",
    "native[\"returncode\"] == 0","native[\"cleanup\"][\"observed_echild\"] is True","c.canonical(result) == c.canonical(report[\"complete_readback\"][index])",
    "actual_complete_math_cases=64","actual_fixture_actions=816","actual_native_refusals=12"]){
    need(rb.includes(snippet),"original full readback predicate retained "+snippet);
  }
  need(rb.includes('controls["complete_cases"][8:10]')&&rb.includes(input.complete_non_native_reader_addition),"ten original plus two exact new control records");
  const check=complete_files[ts+"check.py"];
  for(const snippet of ['spec["autograd_contract"]["selected_matmul_DAG_not_admitted"] is True',
    'expected_bodies["history_original_partial_check_node"]','b"result._grad_acquires = False"',
    'b\'result._matmul_operand = fact["requires_grad"] == 1\'','route["complete_direct_edges"]',
    'previous_fixture["cases"] == autograd["cases"]','key == ("_matmul", 0)',
    'all original twenty-six cases','all complete original sixteen cases']){
    need(check.includes(snippet),"complete source admission "+snippet);
  }
  const ref=JSON.parse(complete_files[rs+"source-contract.json"]),oldref=JSON.parse(input.complete_before[rs+"source-contract.json"]);
  for(const field of ["complete_original_sources","pinned_Torch","reference_execution","finite_population","public_fields","allow_unverified_local"]){
    need(eq(ref[field],oldref[field]),"strict reference contract unchanged "+field);
  }
  for(const [path,pin] of Object.entries(oldref.complete_reference_files))if(!path.endsWith("/fixtures.json"))need(eq(ref.complete_reference_files[path],pin),"unchanged complete reference code "+path);
  need(ref.matmul_ownership_extension.selected_same_handle_acquires_balanced_per_native_side===0,"exact reference metadata for canonical native publication");
  need(complete_files[ts+"qualify.py"].includes("selected_gradient_acquire_balance_count=0"),"exact qualifier balance count");
  need(complete_files[ts+"qualify.py"].includes("actual_native_validation_refusals=[5, 2, 5, 2, 2, 10]")&&!complete_files[ts+"qualify.py"].includes("actual_native_validation_refusals=[5, 2, 5, 2, 2, 7]"),"qualifier full refusal report equals exact reader and fixture");
  need(input.actual_Python_executed===false,"no CPython execution invented");
  return {schema:"heptatorch.public.autograd533.legacy-route-consumer-result.v1",status:"PASS_COMPLETE_SOURCE_CONSUMER_DERIVATIONS_ONLY",
    complete_files,complete_edits:input.complete_edits,complete_checks:checks,checks:checks.length,
    actual_Python_executed:false,actual_HIA_or_native_executed:false,Torch_executed:false,
    original_32_cases_and_all_numerical_expected_values_preserved:true,
    original_failure_retained:true,full_frontend_qualified:false};
}
