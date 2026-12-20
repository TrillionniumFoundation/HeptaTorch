function deriveCold50648097523(input,U,G){
  const checks=[], edits=[];
  const need=(ok,label)=>{if(!ok)throw new Error("COLD2 SOURCE: "+label);checks.push({label,status:"PASS",scope:"SOURCE"});};
  const id=raw=>U.identity(U.utf8(raw));
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const parsed=raw=>JSON.parse(raw);
  const json=x=>JSON.stringify(x,null,2)+"\n";
  const pin=raw=>({blob_sha:G(raw,U),...id(raw)});
  const clean=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const before=input.before_files, after={};
  function replace(file,text,old,replacement,label){
    const at=text.indexOf(old);
    need(old.length>0&&at>=0&&text.indexOf(old,at+old.length)===-1,"unique edit "+label);
    const result=text.slice(0,at)+replacement+text.slice(at+old.length);
    need(result.slice(at,at+replacement.length)===replacement,"coordinate after "+label);
    need(result.slice(0,at)+old+result.slice(at+replacement.length)===text,"whole inverse "+label);
    edits.push({file,label,at,before:old,after:replacement,before_source:id(text),after_source:id(result)});
    return result;
  }
  function fn(raw,name){const at=raw.indexOf("\ndef "+name+"(");need(at>=0,"complete original function "+name);const next=raw.indexOf("\ndef ",at+2);return raw.slice(at+1,next<0?raw.length:next);}
  need(input.schema==="heptatorch.original35.cold50648097523.receiver.source-derivation-input.v1","exact input schema");
  need(input.namespace==="tools/main3908_original35_cold_failure50648097523_receive_v1","separate producer namespace");
  need(input.workflow_path===".github/workflows/hia-main3908-original35-cold-failure50648097523-receive.yml","separate read-only workflow");
  for(const [name,row]of Object.entries(input.original_dependencies)){
    need(same(id(row.complete_raw),{bytes:row.pin.bytes,sha256:row.pin.sha256}),"whole old source "+name);
    need(G(row.complete_raw,U)===row.pin.blob_sha,"old Git blob "+name);
    need(before[name]===row.complete_raw,"before image "+name);
    after[name]=row.complete_raw;
  }
  for(const [name,row]of Object.entries(input.updated_dependencies)){
    need(same(id(row.complete_raw),{bytes:row.pin.bytes,sha256:row.pin.sha256}),"whole updated source "+name);
    need(G(row.complete_raw,U)===row.pin.blob_sha,"updated Git blob "+name);
    after[name]=row.complete_raw;
  }
  for(const role of ["run","jobs","artifacts"]){
    const row=input.official_captures[role],raw=row.complete_raw,capture=parsed(raw);
    need(same(id(raw),{bytes:row.pin.bytes,sha256:row.pin.sha256}),"entire original official capture "+role);
    need(capture.response.structuredContent.content===after["original-"+role+".json"],"exact unmodified official raw JSON "+role);
  }
  const run=parsed(after["original-run.json"]),jobs=parsed(after["original-jobs.json"]),arts=parsed(after["original-artifacts.json"]);
  need(run.id===50648097523&&run.head_sha==="cdc4c9832a891fffb0968a2240f0cbe3d5605cb2"&&run.run_attempt===1&&run.conclusion==="failure"&&run.status==="completed","fixed actual failed run");
  need(jobs.total_count===1&&jobs.jobs.length===1&&jobs.jobs[0].id===156283182264&&jobs.jobs[0].run_id===run.id&&jobs.jobs[0].head_sha===run.head_sha,"fixed actual failed child job");
  need(arts.total_count===1&&arts.artifacts.length===1,"entire artifact population");
  const artifact=arts.artifacts[0];
  need(artifact.id===17377183538&&artifact.name==="hia-main3908-original35-50648097523-1"&&artifact.size_in_bytes===37294586&&artifact.digest==="sha256:198df05770961bfd90fc7c4932a0f3a7c096c409ae5cccfbd474f5f34941a41a"&&!artifact.expired,"exact official ZIP not inner gzip");
  const original=parsed(before["contract.json"]),contract=parsed(before["contract.json"]);
  contract.schema="heptatorch.main3908.original35.cold-failure50648097523.receive-contract.v1";
  Object.assign(contract.original,{run_id:run.id,job_id:jobs.jobs[0].id,head:run.head_sha,attempt:1,workflow_id:run.workflow_id,path:run.path,event:run.event,conclusion:run.conclusion,
    complete_step_numbers:jobs.jobs[0].steps.map(x=>x.number),step_conclusions:Object.fromEntries(jobs.jobs[0].steps.map(x=>[String(x.number),x.conclusion]))});
  need(same(contract.original.complete_step_numbers,original.original.complete_step_numbers)&&same(contract.original.step_conclusions,original.original.step_conclusions),"all complete original step outcomes bound without reuse of old identity");
  Object.assign(contract,{artifact_id:artifact.id,artifact_name:artifact.name,zip:{bytes:artifact.size_in_bytes,sha256:artifact.digest.slice(7)}});
  contract.limits.whole_ZIP_bytes=artifact.size_in_bytes;
  contract.producer.publication=run.head_sha;
  contract.producer.workflow=clean(input.updated_dependencies["original-workflow.yml.txt"].pin);
  const labels={"original-public-catalog.json":"public_catalog","original-native-run.py.txt":"native_controller","original-native-common.py.txt":"native_common","original-native-source.py.txt":"native_source","original-native-stage.py.txt":"native_stage","original-native-contract.json":"native_contract","original-process-supervisor.py.txt":"native_supervisor"};
  for(const [file,key]of Object.entries(labels))contract.producer[key]=clean(input.updated_dependencies[file].pin);
  const catalog=parsed(after["original-public-catalog.json"]).profiles.main3908, native=parsed(after["original-native-contract.json"]);
  need(catalog.controller==="tools/current_runtime/main3884_call_forwarders_native_v1/run.py"&&catalog.contract==="tools/current_runtime/main3884_call_forwarders_native_v1/contract.json","real public CLI provider");
  need(same(catalog.source,contract.producer.candidate_source)&&same(catalog.native,contract.producer.candidate_image)&&same(native.candidate,catalog.source),"complete fixed source and image provenance; no new qualification");
  const nativeFiles={"original-native-run.py.txt":"run.py","original-native-common.py.txt":"common.py","original-native-source.py.txt":"source.py","original-native-stage.py.txt":"stage.py","original-native-contract.json":"contract.json"};
  for(const [file,name]of Object.entries(nativeFiles)){
    const path=catalog.producer_namespace+"/"+name;
    need(same(id(after[file]),catalog.fixed_controller_inputs[path]),"catalog pins full actual producer "+name);
    if(name!=="contract.json")need(same(id(after[file]),native.local_inputs[name]),"native contract pins complete "+name);
  }
  need(same(id(after["original-process-supervisor.py.txt"]),native.base_inputs["tests/current_runtime_process.py"]),"full original baseline supervisor identity");
  need(catalog.baseline_commit==="6c31c2b753f923276a2e9138709f6cb3974bcfda"&&input.updated_dependencies["original-process-supervisor.py.txt"].pin.ref===catalog.baseline_commit,"actual supervisor baseline");
  const nr=after["original-native-run.py.txt"],stage=after["original-native-stage.py.txt"],supervisor=after["original-process-supervisor.py.txt"];
  need(nr.includes('directory = root / "processes" / phase')&&nr.includes('supervisor.execute(argv, directory, timeout, cwd=base)')&&nr.includes('common.write_new(directory / "controller-failure.txt"'),'complete native controller diagnostic writer');
  need(stage.includes('common.write_new(output / "failure.txt"')&&stage.includes('save(output / "result.json", report)'),'complete native stage diagnostic writer');
  need(supervisor.includes("(directory / 'runner.stdout').open('xb')")&&supervisor.includes("(directory / 'runner.stderr').open('xb')")&&supervisor.includes("(directory / 'runner.json').write_text"),"whole original arbitrary process byte streams and receipt writer");
  need(after["original-native-source.py.txt"].includes('SUPERVISOR = "tests/current_runtime_process.py"')&&after["original-native-source.py.txt"].includes('supervisor = inputs.module(base / SUPERVISOR'),"exact native-to-original-supervisor import edge");
  need(catalog.phases.length===8,"eight complete producer phases");
  contract.native_phase_reports=catalog.phases.map(p=>({phase:p.name,path:"native/"+p.path,original_success_status:p.status}));
  for(const p of catalog.phases)need(nr.includes('"'+p.name+'": ("'+p.path+'", "'+p.status+'")'),"whole original report mapping "+p.name);
  contract.native_stage_failure_paths=["native/admission/failure.txt","native/linker-source/failure.txt","native/linker-bind/failure.txt","native/cold/failure.txt","native/custody/failure.txt"];
  contract.optional_original_paths=original.optional_original_paths.concat(contract.native_phase_reports.map(p=>p.path),contract.native_stage_failure_paths);
  contract.nested_process_selector={root:"native",complete_leaf_names:["runner.json","runner.stdout","runner.stderr","controller-failure.txt"]};
  need(new Set(contract.optional_original_paths).size===contract.optional_original_paths.length,"all exact optional diagnostic paths unique");
  contract.scope="Fixed failed run50648097523 only. Verify the entire exact official ZIP, every gzip/TAR header/member/mode/SHA/EOF and original physical integer. Retain the five unchanged mandatory outer receipts, all present exact original phase reports/failures, and every original native-subtree runner.json/runner.stdout/runner.stderr/controller-failure.txt. Arbitrary stream bytes remain unmodified. Every old selected-file/total/export cap remains; unavailable optional diagnostics are recorded, never invented. No archived source/native/Torch execution, no failure or numerical qualification reclassification.";
  contract.actual_selected_population=null;contract.actual_selected_bytes=null;
  for(const [k,v]of Object.entries(original.limits))need(contract.limits[k]===(k==="whole_ZIP_bytes"?37294586:v),"unchanged finite limit "+k);
  need(same(contract.required_original_paths,original.required_original_paths),"five mandatory original paths preserved");
  after["contract.json"]=json(contract);
  let receiver=before["receive.py"];
  receiver=replace("receive.py",receiver,'SCHEMA = "heptatorch.main3908.original35.cold-failure"','SCHEMA = "heptatorch.main3908.original35.cold-failure50648097523"',"independent fixed-run schema");
  receiver=replace("receive.py",receiver,fn(receiver,"selection"),input.selection_source.trimEnd()+"\n","only extend complete original diagnostic selector");
  receiver=replace("receive.py",receiver,'        child_stderr_path="original/" + prefix + "stderr.bin",\n        child_stderr_not_decoded_or_rewritten=True, underlying_failure_cause_inferred=False,',
    '        outer_wrapper_stderr_path="original/" + prefix + "stderr.bin",\n        original_stream_bytes_not_decoded_or_rewritten=True, underlying_failure_cause_inferred=False,\n        complete_nested_diagnostic_originals=[dict(path="original/" + name,\n            identity=manifest["complete_files"][name]["identity"]) for name in selected\n            if canonical_name(name).parts[0] == "native"],\n        complete_nested_process_paths=nested_process_paths(contract, manifest["complete_files"]),\n        original_phase_reports_are_not_assumed_successful=True,',"distinguish outer wrapper from complete inner diagnostic originals");
  receiver=replace("receive.py",receiver,'        required_paths=contract["required_original_paths"], optional_paths=contract["optional_original_paths"],',
    '        required_paths=contract["required_original_paths"], optional_paths=contract["optional_original_paths"],\n        native_phase_reports=contract["native_phase_reports"],\n        nested_process_selector=contract["nested_process_selector"],\n        nested_process_paths=nested_process_paths(contract, manifest["complete_files"]),',"save exact complete nested selector association");
  receiver=replace("receive.py",receiver,'"hia-main3908-original35-cold-failure-receipt"','"hia-main3908-original35-cold50648097523-receipt"',"separate actual receipt directory");
  receiver=replace("receive.py",receiver,'"hia-main3908-original35-cold-failure-cache"','"hia-main3908-original35-cold50648097523-cache"',"separate retained original ZIP directory");
  after["receive.py"]=receiver;
  let control=before["check_source.py"];
  const place='        for name in ("../escape", "/absolute", "double//slash", "trailing/", "back\\\\slash"):\n';
  control=replace("check_source.py",control,place,input.synthetic_control_insertion+place,"append focused NON_NATIVE nested selection controls");
  after["check_source.py"]=control;
  for(const name of ["original_controller.py","original_download.py","original_zip.py"])need(after[name]===before[name],"unchanged full strict helper "+name);
  for(const name of ["official","zip_names","original_row","archive_metadata","original_header","tar_receive"])need(fn(after["receive.py"],name)===fn(before["receive.py"],name),"unchanged complete original receiver predicate "+name);
  const classStart=before["receive.py"].indexOf("class GzipReader:"),classEnd=before["receive.py"].indexOf("\ndef tar_receive(");
  need(before["receive.py"].slice(classStart,classEnd)===after["receive.py"].slice(after["receive.py"].indexOf("class GzipReader:"),after["receive.py"].indexOf("\ndef tar_receive(")),"whole bounded gzip class unchanged");
  after["README.md"]="# Fixed Cold failure50648097523 diagnostic receiver\n\nSOURCE implementation only; actual selected population and child cause remain unknown until this workflow receives the original bytes. The original native run is never repeated.\n\nOriginal run:50648097523 / job156283182264 / headcdc4c9832a891fffb0968a2240f0cbe3d5605cb2. Original artifact17377183538 is37294586 bytes, SHA256198df05770961bfd90fc7c4932a0f3a7c096c409ae5cccfbd474f5f34941a41a. This is the outer ZIP identity, distinct from its gzip member.\n\nThe original two uploaded directories and all ZIP members are validated. The full TAR is streamed and every original header, mode, path, payload SHA, padding and EOF is checked. Only the original5 mandatory outer files, present17 optional phase/report files and fixed native-subtree process diagnostic leaves are retained. The original public catalog, native controller/stage/common/source/contract and baseline supervisor are whole pinned provenance; they are never executed by this receiver.\n\nThe original16MiB single selected member,64MiB selected aggregate,675000 raw part,1MiB stream,256 export files and4MiB encoded whole export limits remain. ZIP total expansion64MiB and TAR expansion8GiB remain. Any real refusal preserves all prior output, full traceback and the retained original ZIP/cache. The always export step includes the original failure; the always archive retains full unexported bytes.\n\nRun the fixed CPython3.12.3 -I -S -B source/controls/receive/export steps in the workflow. Both contents and actions permissions are read only. The six-step workflow does not run native, Torch or any archived program. Native/source/image/full qualification remain false. The prior receiver/run/source bytes are preserved by the complete before/after inverse source package.\n";
  const files={};
  for(const [name,raw]of Object.entries(after))files[name]=id(raw);
  const lock={schema:"heptatorch.main3908.original35.cold-failure50648097523.source-lock.v1",files};
  after["source-lock.json"]=json(lock);
  const workflow=parsed(before["workflow.yml"]), oldWF=parsed(before["workflow.yml"]);
  const oldNS=input.before_namespace,newNS=input.namespace;
  const oldLock=id(before["source-lock.json"]).sha256,newLock=id(after["source-lock.json"]).sha256;
  workflow.name="Receive fixed Original35 Cold50648097523 complete diagnostic originals";
  workflow.on.push.paths=[input.workflow_path,input.namespace+"/**"];
  workflow.jobs.receive.steps[0].with["sparse-checkout"]=input.namespace+"\n"+input.workflow_path;
  for(const step of workflow.jobs.receive.steps){
    if(step.run){
      step.run=step.run.split(oldNS).join(newNS).split(oldLock).join(newLock).split("hia-main3908-original35-cold-failure-").join("hia-main3908-original35-cold50648097523-");
    }
    if(step.uses?.startsWith("actions/upload-artifact@")){
      step.with.name=step.with.name.replace("cold-failure-","cold50648097523-");
      step.with.path=step.with.path.split("cold-failure-").join("cold50648097523-");
    }
  }
  const production={};
  for(const [name,raw]of Object.entries(after))production[newNS+"/"+name]=raw;
  const pinMap=Object.fromEntries(Object.entries(production).map(([name,raw])=>[name,id(raw)]));
  let binding=workflow.jobs.receive.steps[1].run;
  const pinLine=binding.match(/^PINS=.*$/m);
  need(pinLine&&pinLine.length===1,"one complete workflow source pin map");
  workflow.jobs.receive.steps[1].run=binding.replace(pinLine[0],"PINS="+JSON.stringify(pinMap));
  need(workflow.jobs.receive.steps.length===6&&same(workflow.permissions,oldWF.permissions)&&workflow.jobs.receive["timeout-minutes"]===20,"six original bounded read-only workflow steps");
  need(workflow.jobs.receive.steps[4].if==="always()"&&workflow.jobs.receive.steps[5].if==="always()","all failure export and archive steps retained");
  production[input.workflow_path]=json(workflow);
  for(const name of ["receive.py","check_source.py"]){
    let reversed=after[name];
    for(const e of edits.filter(x=>x.file===name).slice().reverse()){
      need(id(reversed).sha256===e.after_source.sha256&&reversed.slice(e.at,e.at+e.after.length)===e.after,"reverse exact state "+e.label);
      reversed=reversed.slice(0,e.at)+e.before+reversed.slice(e.at+e.after.length);
      need(same(id(reversed),e.before_source),"reverse full identity "+e.label);
    }
    need(reversed===before[name],"whole byte exact before image "+name);
  }
  const producerRows=Object.entries(production).map(([path,raw])=>({path,...pin(raw)}));
  need(producerRows.length===28,"complete28 new production files");
  return {schema:"heptatorch.original35.cold50648097523.receiver.source-result.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION_ONLY",
    source_checks:checks.length,complete_checks:checks,complete_before:before,complete_after:production,complete_text_edits:edits,
    complete_production_roster:producerRows,complete_contract:contract,complete_source_lock:lock,
    exact_whole_before_inverse:true,original_helpers_unchanged:true,all_original_limits_retained_except_fixed_actual_ZIP_identity:true,
    original_log_read:false,original_ZIP_read:false,original_archive_decoded:false,Python_executed:false,native_executed:false,Torch_executed:false,
    actual_selected_population:null,actual_selected_bytes:null,actual_child_cause:null,actual_CI_result:null,
    original_failure_reclassified:false,runtime_qualified:false,full_original_qualification:false};
}
