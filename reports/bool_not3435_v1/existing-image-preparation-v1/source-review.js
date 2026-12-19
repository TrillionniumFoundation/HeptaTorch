function reviewPreparedBool25ExistingImages(input, builderCode, U) {
  const checks=[],need=(ok,why)=>{if(!ok)throw Error("Bool25 existing-images preparation review: "+why);checks.push(why);};
  const api=new Function(builderCode+"\nreturn {prepare:prepareBool25ExistingImagesApplication,finalize:finalizeBool25ExistingImagesApplication};")();
  const prepared=api.prepare(input,U), files=prepared.complete_prepared_files,original=input.complete_original_files;
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=raw=>U.identity(raw);
  need(prepared.final_contract_emitted===false&&prepared.actual_receiver_inputs_supplied===false,"no unknown actual receipt materialized");
  need(same(prepared.required_missing_runtime_files,["receipt-admission.json","original-diagnostic.json"]),"two exact complete actual inputs remain missing");
  need(Object.keys(files).length===26&&prepared.complete_unchanged_original_files.length===15,"complete prepared source population and preserved files");
  for(const row of prepared.complete_unchanged_original_files)need(files[row.name]===original[row.name].content,"whole unchanged original implementation "+row.name);
  function definition(raw,name){
    const match=new RegExp("^def "+name+"\\([^\\n]*\\n[\\s\\S]*?(?=^def |^class |^if __name__|$(?![\\s\\S]))","m").exec(raw);
    need(!!match,"full Python definition present "+name);return match[0];
  }
  for(const name of ["tensor_equal","compare","reference_scope","private_environment"])
    need(definition(files["qualify.py"],name)===definition(original["qualify.py"].content,name),"all original qualifier predicates unchanged "+name);
  const fields=/^TENSOR_FIELDS = \([\s\S]*?\)\n/m.exec(files["qualify.py"])?.[0];
  need(fields===/^TENSOR_FIELDS = \([\s\S]*?\)\n/m.exec(original["qualify.py"].content)?.[0],"all fourteen exact compared fields unchanged");
  const priorTensor=definition(original["reference.py"].content,"tensor"),newTensor=definition(files["reference.py"],"tensor");
  const before='    logical = bytes(value.detach().contiguous().reshape(-1).view(torch.uint8).tolist())';
  const after='    logical = (bytes(value.detach().view(torch.uint8).contiguous().reshape(-1).tolist())\n               if value.dtype == torch.bool else\n               bytes(value.detach().contiguous().reshape(-1).view(torch.uint8).tolist()))';
  need(priorTensor.replace(before,after).trimEnd()===newTensor.trimEnd(),"only Bool logical-byte observation changes, every metadata field and non-Bool expression remain exact");
  need(files["original-reference.py"]===original["reference.py"].content,"entire original failed observer retained without edits");
  const oldContract=JSON.parse(input.original_contract),c=prepared.complete_contract_template;
  for(const name of ["source","source_functions","original69_ABI","planned_population","reference","supervision_seconds","source_gate_timeout_seconds","archive","original_stage_inputs"])
    need(same(c[name],oldContract[name]),"entire original contract field retained "+name);
  need(c.native_gate.cold_builds===2&&c.native_gate.compiler_linker_children===126&&same(c.native_gate.original_limits,oldContract.native_gate.original_limits),"original image build ancestry and every original budget unchanged");
  const run=files["run.py"];
  for(const value of [
    '("receipt-root", "source-file", "private-root", "output")',
    'str(HERE / "image_binding.py")',
    '"--receipt-root", str(args.receipt_root.resolve(strict=True))',
    '"--source-file", str(args.source_file.resolve(strict=True))',
    'existing_original3435_images_reused=True',
    'original_failed_application_run=50411623228'
  ])need(run.includes(value),"new controller exact interface "+value);
  need(!run.includes('args.producer_root')&&!run.includes('args.native_baseline')&&!run.includes('args.upstream'),"controller no longer requires an unexecuted new cold build");
  const materialize=files["receipt_materialize.py"],binding=files["image_binding.py"];
  for(const value of [
    'P.whole_zip(raw, names, required, MAX_MEMBER, output)',
    'source_proof["status"] == "PASS_FIXED_ORIGINAL_BOOL_ARCHIVE_RECEIVER_SOURCE_ONLY"',
    'source_proof["complete_source_lock"]',
    'artifact["digest"] == "sha256:" + spec["zip"]["sha256"]',
    'run["status"] == "completed" and run["conclusion"] == "success"',
    'G.need(before == after',
    'MAX_MEMBER = 64 << 20',
    'MAX_EXPANDED = 512 << 20',
    'MAX_FILES = 1024'
  ])need(materialize.includes(value),"bounded actual receipt interface "+value);
  for(const value of [
    'image_raw == (json.dumps(receipt["native_build"], sort_keys=True, indent=2,',
    '"whole original canonical image-binding bytes derive from the independently pinned receipt report"',
    'current_transport_mode=stat.S_IMODE(old["st_mode"]), restored_original_mode=mode',
    'prior["source"] == rows[source_name]["identity"] == FIXED_SOURCE',
    'prior["identity"]["bytes"] <= 16777216',
    'and (old["st_dev"], old["st_ino"]) != (current["st_dev"], current["st_ino"])',
    'materialization["complete_ZIP"]["ZIP"] == admission["receipt_artifact"]["zip"]',
    'normal == old["complete_current_source_binding"]',
    '== old["complete_bool_not25_contract_source"]',
    'historical_physical_records_not_relabelled_as_current=True'
  ])need(binding.includes(value),"whole original image/source and fresh physical binding "+value);
  need(!binding.includes('admission["image_binding"]'),"no unpublished image-binding identity guessed; whole pinned report supplies exact canonical object");
  need(files["receipt_zip_reader.py"]===input.receipt_transport["original_zip_receiver.py"].content&&files["receipt_download.py"]===input.receipt_transport["original_download_codec.py"].content,"original full transport helpers unchanged");
  const scope=JSON.parse(files["source-provenance.json"]);
  need(scope.original_reference_tensor_function_unchanged===false&&scope.exact_original_reference_preserved_as==="original-reference.py","changed observer is explicitly distinguished from original preserved observer");
  for(const name of ["reference.py","qualify.py","run.py","stage.py"]){
    const old=JSON.parse(original["source-provenance.json"].content).complete_source_derivations[name],fresh=scope.complete_source_derivations[name];
    need(fresh.length===old.length+1&&same(fresh.slice(0,-1),old),"all complete historical derivations kept before new whole inverse "+name);
  }
  let missing=null;try{api.finalize(prepared,null,U);}catch(error){missing=String(error);}
  need(missing?.includes("both complete real runtime inputs are required"),"missing actual receipt cannot finalize the application");
  return {schema:"heptatorch.bool25.existing-images.preparation-source-review.v1",
    status:"PASS_PREPARED_SOURCE_INTERFACES_ONLY",
    builder:id(builderCode),input:id(JSON.stringify(input,null,2)+"\n"),
    complete_prepared_files:Object.entries(files).map(([name,raw])=>({name,...id(raw)})),
    complete_contract_template:id(JSON.stringify(c,null,2)+"\n"),
    complete_new_derivation_counts:Object.fromEntries(Object.entries(prepared.complete_source_derivations).map(([name,ledger])=>[name,ledger.edits.length])),
    checks,check_count:checks.length,missing_actual_input_refusal:missing,
    full_old_controls_reexecuted:false,Python_executed:false,
    receiver_called:false,native_executed:false,Torch_executed:false,
    workflow_created:false,actual_diagnostic_received:false,qualification:"HOLD"};
}
