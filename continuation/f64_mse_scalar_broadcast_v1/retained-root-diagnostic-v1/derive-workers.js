function deriveRetainedRootDiagnosticWorkers(input,H){
  const checks=[],need=(v,s)=>{if(!v)throw Error(s);checks.push(s);};
  const clone=x=>JSON.parse(JSON.stringify(x));
  const parentWorker=input.worker,parentRun=input.supervisor;
  need(parentWorker.pin.blob_sha==="07f07038887131683550b2d2ff42f44f39054fcd"&&parentRun.pin.blob_sha==="be904a3ce16922336e8cf74e89b28a985c1b1376","fixed complete scalar worker and supervisor");
  for(const r of [parentWorker,parentRun])need(JSON.stringify(H.identity(r.raw))===JSON.stringify({bytes:r.pin.bytes,sha256:r.pin.sha256}),"whole parent identity "+r.pin.blob_sha);
  const ROOT="tests/public_tensor_mse_scalar_broadcast_cases_v1/";
  const DPATH="tools/public_tensor_mse_scalar_broadcast_cases_v1/retained-root-diagnostic-execution.json";
  const common=String.raw`def diagnostic_inputs(spec, inputs, execution, expected):
    """Bind this separate diagnostic without modifying the scalar61 authority."""
    path = ROOT / "tools/public_tensor_mse_scalar_broadcast_cases_v1/retained-root-diagnostic-execution.json"
    raw = inputs.read(path)
    C.need(type(expected) is str and len(expected) == 64
        and all(c in "0123456789abcdef" for c in expected)
        and C.identity(raw)["sha256"] == expected, "complete explicit diagnostic declaration")
    D = C.decode(raw)
    C.need(D["schema"] == "heptatorch.f64-mse.retained-root-Saved.execution-source.v1"
        and D["status"] == "SOURCE_ONLY_INDEPENDENT_DIAGNOSTIC_PENDING"
        and D["numeric_qualified"] is False and D["full_PyTorch_qualified"] is False
        and D["included_in_core61"] is False and D["old_populations_replaced"] is False
        and D["old_image_qualification_transferred"] is False
        and D["process_seconds"] == 600
        and D["counts"] == dict(reference_cases=1,native_per_cold=1,comparisons=2,processes=3),
        "one independent diagnostic, never population or numerical qualification")
    C.need(set(D["production_files"]) == {"worker","supervisor"}
        and set(D["basis_files"]) == {"failure_supplement","failure_reference_profile"},
        "exact separate executable and unchanged diagnostic roles")
    ep = D["parent_scalar_execution"]
    C.need(ep["path"] == "tools/public_tensor_mse_scalar_broadcast_cases_v1/execution.json"
        and D["public_installation_contract"] == execution["public_installation_contract"]
        and D["candidate_source"] == execution["candidate_source"] == spec["candidate_source"]
        and D["native_contract"] == execution["native_contract"] == spec["native_contract"]
        and D["runtime_profile"] == execution["runtime_profile"] == spec["f64_mse_scalar_broadcast"],
        "exact same-image public, scalar execution and independent diagnostic")
    eraw = inputs.read(C.relative(ROOT,ep["path"]),ep)
    C.need(C.decode(eraw) == execution, "the complete unchanged scalar execution declaration")
    op = execution["basis_files"]["observer_contract"]
    C.need(D["observers_contract"] == op, "exact original observer authority")
    O = C.decode(inputs.read(C.relative(ROOT,op["path"]),op))
    for role,pin in D["basis_files"].items():
        C.need(pin == O["production_files"][role], "original complete diagnostic implementation "+role)
    wanted = dict(worker="retained_root_saved_worker.py",supervisor="retained_root_saved_run.py")
    for role,pin in D["production_files"].items():
        C.need(pin["path"] == "tests/public_tensor_mse_scalar_broadcast_cases_v1/"+wanted[role],
               "fixed independent executable role "+role)
    for group in ("production_files","basis_files"):
        for role,pin in D[group].items():
            body = inputs.read(C.relative(ROOT,pin["path"]),pin)
            C.need(hashlib.sha1(b"blob "+str(len(body)).encode("ascii")+b"\0"+body).hexdigest()
                == pin["blob_sha"], "full Git identity of diagnostic "+role)
    return D


`;
  function edit(state,before,after,label){
    need(typeof before==="string"&&before&&state.raw.split(before).length===2,label+" unique before");
    const offset=state.raw.indexOf(before);
    state.raw=state.raw.replace(before,after);state.edits.push({label,offset,before,after});
  }
  function all(state,before,after,label){
    const n=state.raw.split(before).length-1;need(n>0,label+" occurrences");
    for(let i=0;i<n;i++)edit(state,before,after,label+" "+i);
  }
  function exactAll(state,before,after,label){
    const n=state.raw.split(before).length-1;need(n>0,label+" occurrences");
    const positions=[];let at=0;while((at=state.raw.indexOf(before,at))>=0){positions.push(at);at+=before.length;}
    state.raw=state.raw.split(before).join(after);state.edits.push({label,before,after,occurrences:n,positions});
  }
  function finish(state,path,parent){
    let f=parent.raw;
    for(const e of state.edits){if(e.occurrences){need(f.split(e.before).length-1===e.occurrences,"full forward occurrence "+e.label);for(const p of e.positions.slice().reverse()){need(f.slice(p,p+e.before.length)===e.before,"forward located literal "+e.label);f=f.slice(0,p)+e.after+f.slice(p+e.before.length);}}else{need(f.slice(e.offset,e.offset+e.before.length)===e.before,"complete forward position "+e.label);f=f.slice(0,e.offset)+e.after+f.slice(e.offset+e.before.length);}}
    need(f===state.raw,"entire forward "+path);
    let b=state.raw;
    for(const e of state.edits.slice().reverse()){if(e.occurrences){for(const p of e.positions.map((x,i)=>x+i*(e.after.length-e.before.length)).reverse()){need(b.slice(p,p+e.after.length)===e.after,"inverse located literal "+e.label);b=b.slice(0,p)+e.before+b.slice(p+e.after.length);}}else{need(b.slice(e.offset,e.offset+e.after.length)===e.after,"complete inverse position "+e.label);b=b.slice(0,e.offset)+e.before+b.slice(e.offset+e.after.length);}}
    need(b===parent.raw,"entire inverse "+path);
    return {path,complete_before:{...parent.pin,complete_utf8:parent.raw},complete_after:{...H.identity(state.raw),complete_utf8:state.raw},edits:state.edits};
  }
  const w={raw:parentWorker.raw,edits:[]},r={raw:parentRun.raw,edits:[]};
  edit(w,'"""One actual fresh worker for all independent scalar-broadcast cases."""','"""One isolated retained-root/Saved diagnostic; no acceptance population is changed."""',"worker purpose");
  edit(w,"def complete_error(error):",common+"def complete_error(error):","worker strict diagnostic loader");
  edit(w,'    p.add_argument("--execution-sha256",required=True)\n','    p.add_argument("--execution-sha256",required=True)\n    p.add_argument("--diagnostic-sha256",required=True)\n',"worker explicit diagnostic SHA");
  edit(w,'    spec,inputs,execution=source_inputs(a.contract_sha256,a.backend=="reference",a.execution_sha256)\n','    spec,inputs,execution=source_inputs(a.contract_sha256,a.backend=="reference",a.execution_sha256)\n    diagnostic=diagnostic_inputs(spec,inputs,execution,a.diagnostic_sha256)\n',"worker explicit source binding");
  edit(w,'C.need(execution["production_files"]["worker"]["path"]','C.need(diagnostic["production_files"]["worker"]["path"]',"worker own role");
  edit(w,'        population=prepared.population\n        C.need(population["case_count"]==61, "all sixty-one complete independent scalar scenarios")\n',
'        dp=diagnostic["basis_files"]["failure_supplement"]\n        supplement=inputs.module(C.relative(ROOT,dp["path"]),dp,"retained_root_saved_supplement")\n        C.need(supplement.CASE==diagnostic["complete_case"],"one complete retained-root/Saved diagnostic")\n        report["diagnostic_contract"]=C.identity(inputs.read(ROOT/"'+DPATH+'"))\n',"worker exact original one-case implementation");
  edit(w,'value=prepared.collect_native(ht,backend.runtime,provenance,binding,','value=supplement.collect_native(prepared,ht,backend.runtime,provenance,binding,',"worker native diagnostic");
  edit(w,'value=prepared.collect_reference(torch,provenance,','value=supplement.collect_reference(prepared,torch,provenance,',"worker fixed reference diagnostic");
  exactAll(w,'"scalar61"','"retained-root-saved"',"worker independent population literal");
  exactAll(w,'"heptatorch.f64-mse.scalar61.actual-worker.v1"','"heptatorch.f64-mse.retained-root-Saved.actual-worker.v1"',"worker report schema");
  edit(w,'report.update(status="PASS_COMPLETE_SCALAR61_"+a.backend.upper(),','report.update(status="COMPLETE_DIAGNOSTIC_OBSERVATION_"+a.backend.upper(),',"worker honest terminal label");
  edit(w,'        primary_present=False,secondary=[],actual_native_executed=False,actual_Torch_executed=False,','        numeric_qualified=False,included_in_core61=False,full_PyTorch_qualified=False,\n        primary_present=False,secondary=[],actual_native_executed=False,actual_Torch_executed=False,',"worker never qualifies");
  edit(r,'"""Supervise scalar61 only after all original same-image population gates."""','"""Independent retained-root/Saved diagnostic with original process and Owner custody."""',"supervisor purpose");
  edit(r,"def complete_error(error):",common+"def complete_error(error):","supervisor same strict diagnostic loader");
  edit(r,'                           contract_sha256,execution_sha256,installation,build,dtype_runtime,','                           contract_sha256,execution_sha256,diagnostic_sha256,installation,build,dtype_runtime,',"custody exact diagnostic argument");
  edit(r,'            and normalized_absolute(str(reference_python)),','            and type(diagnostic_sha256) is str and len(diagnostic_sha256)==64\n            and all(ch in "0123456789abcdef" for ch in diagnostic_sha256)\n            and normalized_absolute(str(reference_python)),',"custody SHA format");
  edit(r,'    repo,out,execution=map(Path,(repository,directory,execution));capsule=out/\'reference-custody\'',
'    require(sha(bind(Path(repository)/"'+DPATH+'"))\n            ==diagnostic_sha256,"complete separate diagnostic declaration")\n    repo,out,execution=map(Path,(repository,directory,execution));capsule=out/\'reference-custody\'',"custody whole diagnostic binding");
  edit(r,"        '--contract-sha256',contract_sha256,'--execution-sha256',execution_sha256,","        '--contract-sha256',contract_sha256,'--execution-sha256',execution_sha256,\n        '--diagnostic-sha256',diagnostic_sha256,","custody actual child argv");
  // Remove only the uncalled original-population join readers. They remain unchanged in their canonical source.
  const priorStart=r.raw.indexOf("def read_complete_directory("),priorEnd=r.raw.indexOf("def read_worker(");
  need(priorStart>0&&priorEnd>priorStart,"complete predecessor reader span");
  edit(r,r.raw.slice(priorStart,priorEnd),"","independent diagnostic does not replay predecessor populations");
  edit(r,"def read_worker(inputs, child, backend, side, public_pin, execution_pin, prepared, binding):","def read_worker(inputs, child, backend, side, public_pin, execution_pin, diagnostic_pin, prepared, binding):","worker readback diagnostic identity");
  edit(r,'        and value["execution_contract"]==execution_pin','        and value["execution_contract"]==execution_pin\n        and value["diagnostic_contract"]==diagnostic_pin\n        and value["numeric_qualified"] is False and value["included_in_core61"] is False\n        and value["full_PyTorch_qualified"] is False',"worker readback exact diagnostic");
  edit(r,'    p.add_argument("--execution-sha256",required=True)\n','    p.add_argument("--execution-sha256",required=True)\n    p.add_argument("--diagnostic-sha256",required=True)\n',"supervisor explicit diagnostic SHA");
  edit(r,'    for name in ("installation","build","dtype-runtime","repository","reference-python",\n                 "original135","typed126","original-mse","original19","output"):','    for name in ("installation","build","dtype-runtime","repository","reference-python","output"):',"no prerequisite success substituted");
  edit(r,'    spec,inputs,execution=source_inputs(a.contract_sha256,False,a.execution_sha256)\n','    spec,inputs,execution=source_inputs(a.contract_sha256,False,a.execution_sha256)\n    diagnostic=diagnostic_inputs(spec,inputs,execution,a.diagnostic_sha256)\n',"supervisor full diagnostic binding");
  edit(r,'C.need(execution["production_files"]["supervisor"]["path"]','C.need(diagnostic["production_files"]["supervisor"]["path"]',"supervisor own role");
  edit(r,'    for name in ("installation","build","dtype_runtime","repository","reference_python",\n                 "original135","typed126","original_mse","original19"):','    for name in ("installation","build","dtype_runtime","repository","reference_python"):',"exact diagnostic input roots");
  edit(r,'    report=dict(schema="heptatorch.f64-mse.scalar61.actual-join.v1",status="FAIL",','    diagnostic_pin=C.identity(inputs.read(ROOT/"'+DPATH+'"))\n    report=dict(schema="heptatorch.f64-mse.retained-root-Saved.actual-join.v1",status="FAIL",',"diagnostic report schema");
  edit(r,'        execution_contract=execution_pin)','        execution_contract=execution_pin,diagnostic_contract=diagnostic_pin,\n        included_in_core61=False,numeric_qualified=False,original_gates_executed_by_this_diagnostic=False)',"diagnostic independent qualification");
  edit(r,'        C.need(prepared.population["case_count"]==61,"the complete independent sixty-one-case population")',
'        dp=diagnostic["basis_files"]["failure_supplement"]\n        supplement=inputs.module(C.relative(ROOT,dp["path"]),dp,"retained_root_saved_supplement")\n        C.need(supplement.CASE==diagnostic["complete_case"],"complete single diagnostic case")',"supervisor one actual diagnostic");
  edit(r,'        report["complete_original_population_prerequisites"]=prior_populations(\n            inputs,execution,a.original135,a.typed126,a.original_mse,proof)\n        prior=report["complete_original_population_prerequisites"]\n        report["complete_original_reductions19_prerequisite"]=prior_reductions19(\n            inputs,execution,a.original19,proof,prior,spec)\n',"","no unrelated population gate execution");
  edit(r,'        common=["--contract-sha256",a.contract_sha256,"--execution-sha256",a.execution_sha256,','        common=["--contract-sha256",a.contract_sha256,"--execution-sha256",a.execution_sha256,\n            "--diagnostic-sha256",a.diagnostic_sha256,',"actual diagnostic child argv");
  edit(r,'                              execution_pin,prepared,binding)','                              execution_pin,diagnostic_pin,prepared,binding)',"readback same diagnostic declaration");
  edit(r,'                    contract_sha256=a.contract_sha256,execution_sha256=a.execution_sha256,','                    contract_sha256=a.contract_sha256,execution_sha256=a.execution_sha256,\n                    diagnostic_sha256=a.diagnostic_sha256,',"real custody diagnostic SHA");
  edit(r,'                readback=prepared.read_native(C,inputs,J,W,owner_root,','                readback=supplement.read_native(prepared,C,inputs,J,W,owner_root,',"unchanged complete Owner/Saved reader");
  edit(r,'        compared=prepared.compare(reference,*cold,binding,report["complete_comparison_retention"])','        compared=supplement.compare(prepared,reference,*cold,binding,report["complete_comparison_retention"])',"actual diagnostic comparison");
  const cmpStart=r.raw.indexOf('        C.need(compared["counts"]=='),cmpEnd=r.raw.indexOf('        value={key:item for key,item in family.items()',cmpStart);
  need(cmpStart>0&&cmpEnd>cmpStart,"exact scalar comparison gate span");
  edit(r,r.raw.slice(cmpStart,cmpEnd),
'        C.need(compared["schema"]=="heptatorch.f64-mse.retained-root-Saved.diagnostic-comparison.v1"\n            and compared["complete"] is True\n            and compared["status"] in ("MATCH_OBSERVED_DIAGNOSTIC_ONLY","SEMANTIC_DIFFERENCE_OBSERVED")\n            and compared["numeric_qualified"] is False and compared["included_in_core61"] is False\n            and compared["full_PyTorch_qualified"] is False\n            and [row["side"] for row in compared["complete_checks"]]==["a","b"]\n            and all(type(row["equal"]) is bool for row in compared["complete_checks"])\n            and (compared["status"]=="MATCH_OBSERVED_DIAGNOSTIC_ONLY")\n                ==all(row["equal"] for row in compared["complete_checks"]),\n            "two complete real diagnostic comparisons with honest match or difference status")\n        report["actual_comparisons"]=2\n        family["status"]=compared["status"]\n',"diagnostic difference is evidence, not population success");
  const finStart=r.raw.indexOf('        report.update(status="PASS_FINITE_SCALAR61_TWO_COLD_FIXED_REFERENCE",'),finEnd=r.raw.indexOf('            complete_inputs_after=inputs.recheck())',finStart);
  need(finStart>0&&finEnd>finStart,"exact qualification report span");
  edit(r,r.raw.slice(finStart,finEnd),
'        report.update(status=compared["status"],\n            actual_diagnostic_native_complete=True,actual_diagnostic_Torch_complete=True,\n            complete_new_image_admission_after=after,\n            complete_source_owned_counts=dict(reference_cases=1,native_per_cold=1,comparisons=2),\n',"only independent diagnostic completion");
  exactAll(r,'"scalar61"','"retained-root-saved"',"independent diagnostic population");
  exactAll(r,'scalar_worker.py','retained_root_saved_worker.py',"exact worker physical role");
  exactAll(r,'scalar_run.py','retained_root_saved_run.py',"exact supervisor physical role");
  exactAll(r,'"heptatorch.f64-mse.scalar61.actual-worker.v1"','"heptatorch.f64-mse.retained-root-Saved.actual-worker.v1"',"readback worker schema");
  edit(r,'value["status"]=="PASS_COMPLETE_SCALAR61_"+backend.upper()','value["status"]=="COMPLETE_DIAGNOSTIC_OBSERVATION_"+backend.upper()',"readback worker terminal status");
  edit(r,'"heptatorch.f64-mse.scalar61.complete-actual-custody.v1"','"heptatorch.f64-mse.retained-root-Saved.complete-actual-custody.v1"',"diagnostic complete custody schema");
  edit(r,'out/"population-results"/"scalar61.json"','out/"population-results"/"retained-root-saved.json"',"distinct diagnostic output role");
  edit(r,"        actual_joint_native_complete=False,actual_joint_Torch_complete=False,","        actual_diagnostic_native_complete=False,actual_diagnostic_Torch_complete=False,","independent completion initialization");
  const files=[finish(w,ROOT+"retained_root_saved_worker.py",parentWorker),finish(r,ROOT+"retained_root_saved_run.py",parentRun)];
  return {schema:"heptatorch.f64-mse.retained-root-Saved.executable-derivation.v1",SOURCE_only:true,files,checks:checks.length,complete_checks:checks,original_parent_bodies_unchanged:true,original_diagnostic_implementation_unchanged:true,actual_CPython:false,actual_native:false,actual_Torch:false,qualification_granted:false};
}
