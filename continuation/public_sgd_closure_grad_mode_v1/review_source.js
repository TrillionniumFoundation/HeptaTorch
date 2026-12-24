async function reviewSGDClosureSource(H, IO, inputPin, workflowPin) {
  const checks=[], files=[];
  function need(value,name,detail=null){if(!value)throw Error(name);checks.push({name,passed:true,detail});}
  async function read(pin){const raw=await IO.read(pin);need(H.identity(raw).blob_sha===pin.blob_sha&&H.identity(raw).bytes===pin.bytes&&H.identity(raw).sha256===pin.sha256,"whole input three identities",pin);files.push(pin);return raw;}
  const input=JSON.parse(await read(inputPin));
  need(input.schema==="heptatorch.sgd-closure-grad-mode.inputs.v1","exact input schema");
  const bodies=new Map();
  for(const pin of input.files){need(!bodies.has(pin.path),"unique source path",pin.path);bodies.set(pin.path,{pin,raw:await read(pin)});}
  const get=p=>{const f=bodies.get(p.path);need(!!f&&JSON.stringify(f.pin)===JSON.stringify(p),"exact bound descriptor",p.path);return f.raw;};
  const derivation=JSON.parse(get(input.programs.derivation));
  need(derivation.variants.length===2,"two explicitly separate optimizer domains");
  for(const row of derivation.variants){
    const before=get(row.before),after=get(row.after);
    need(before===row.before_source&&after===row.after_source,"entire published optimizer bodies",row.name);
    need(row.ordered_literal_edits.length===2,"only import and closure scope edits",row.name);
    let text=before;
    for(const edit of row.ordered_literal_edits){
      need(text.split(edit.old).length-1===edit.count&&edit.count===1,"exact forward replacement",row.name);
      text=text.replace(edit.old,edit.new);
    }
    need(text===after,"complete optimizer forward derivation",row.name);
    for(const edit of [...row.ordered_literal_edits].reverse()){
      need(text.split(edit.new).length-1===edit.count,"exact reverse replacement",row.name);
      text=text.replace(edit.new,edit.old);
    }
    need(text===before,"complete optimizer reverse derivation",row.name);
    need(after.includes("            if closure is not None:\n                with enable_grad():\n                    loss = closure()\n            groups = self._snapshot()"),"mode scope ends before unchanged update validation",row.name);
    need(after.includes('            raise TypeError("closure must be callable")\n        with self._session._gate:\n'),"callable guard and original lock boundary",row.name);
  }
  const ancestry=derivation.current_r46_reconstruction;
  let current=get(ancestry.base);
  for(const row of ancestry.ordered_complete_function_edits){
    need(get(row.before)===row.old&&get(row.after)===row.new,"whole original r46 function fragments",row.role);
    need(current.split(row.old).length-1===1,"r46 forward cardinality",row.role);
    current=current.replace(row.old,row.new);
  }
  need(current===get(ancestry.after),"entire latest r46 optimizer matches current source");
  const contract=JSON.parse(get(ancestry.current_contract));
  const observed=H.identity(current),expected=contract.expected_client14["heptatorch/optim.py"];
  need(observed.bytes===20596&&observed.bytes===expected.bytes&&observed.sha256===expected.sha256,"current r46 contract identity");
  for(const row of [...ancestry.ordered_complete_function_edits].reverse()){
    need(current.split(row.new).length-1===1,"r46 reverse cardinality",row.role);
    current=current.replace(row.new,row.old);
  }
  need(current===get(ancestry.base),"entire r46 predecessor restored");
  const origin=new Map(derivation.original_client14.map(p=>[p.path.split("/").pop(),p]));
  const candidate=new Map(derivation.candidate_client14.map(p=>[p.path.split("/").pop(),p]));
  need(origin.size===14&&candidate.size===14,"complete main client population");
  for(const [name,pin]of origin){need(candidate.has(name),"same main module membership",name);if(name!=="optim.py")need(get(pin)===get(candidate.get(name)),"other complete main module unchanged",name);}
  const grad=get(origin.get("_grad_mode.py")),wire=get(origin.get("_native.py"));
  need(grad.includes("class enable_grad")&&grad.includes("class no_grad")&&grad.includes("threading.local()"),"existing real thread-local gradient-mode implementation");
  need(wire.includes("from ._grad_mode import is_grad_enabled")&&wire.includes("if is_grad_enabled():")&&wire.includes("set_native_mode(False)")&&wire.includes("set_native_mode(True)"),"actual HIA request mode consumes original gradient-mode state");
  const controls=get(input.programs.source_controls);
  need(controls.includes("before.SGD")&&controls.includes("after.SGD")&&controls.includes("def concurrent(")&&controls.includes("def nested_optimizer("),"SOURCE executes complete original and repaired step interfaces");
  need(controls.includes("actual_native_processes=0")&&controls.includes("numerical_HIA_qualification=False"),"SOURCE scope explicitly excludes native numerical execution");
  need(input.source_controls.candidate===34&&input.source_controls.published_defect_observations===2,"declared planned executable SOURCE population");
  need(get(input.programs.emitter).length===16093&&input.programs.emitter.sha256==="337c3e7d3a3abf478b73aef1b91417fa8d243474f0e5489a9439eaa9f48c2e72","entire unchanged original bounded emitter");
  const wf=await read(workflowPin);
  need(!wf.includes("    env:\n"),"no job-level runner context expression");
  need(wf.includes('SGD_CLOSURE_SCOPE="$RUNNER_TEMP/heptatorch-sgd-closure-source-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"')&&wf.includes('printf \'SGD_CLOSURE_SCOPE=%s\\n\' "$SGD_CLOSURE_SCOPE" >>"$GITHUB_ENV"'),"runner-local scope exported for subsequent steps");
  need(wf.includes("timeout-minutes: 5")&&wf.includes("contents: read")&&!wf.includes("contents: write")&&!wf.includes("GITHUB_TOKEN"),"bounded SOURCE workflow minimal read-only permission");
  need(wf.includes("--input-sha256 "+inputPin.sha256)&&wf.includes("python3.12 -I -S -B "+input.programs.source_controls.path),"exact actual SOURCE invocation");
  need(wf.includes('--output "$SGD_CLOSURE_SCOPE/controls"')&&wf.includes('>"$SGD_CLOSURE_SCOPE/source.stdout" 2>"$SGD_CLOSURE_SCOPE/source.stderr"')&&wf.includes('exit "$code"'),"whole stdout stderr and original nonzero exit preserved");
  need(wf.includes("compression-level: 0")&&wf.includes("if-no-files-found: error"),"complete output artifact retention");
  return {schema:"heptatorch.sgd-closure-grad-mode.hosted-source-review.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION_REVIEW_ONLY",
    checks,check_count:checks.length,whole_read_files:files,total_whole_read_bytes:files.reduce((a,p)=>a+p.bytes,0),
    actual_CPython_executed:false,actual_native_executed:false,fresh_HIA_compilation:false,full_PyTorch_complete:false};
}
