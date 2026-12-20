async function replayAutogradReferenceImportRepair(packet, readBlobRawString) {
  const U=new Function(packet.complete_identity_source)();
  const cache=new Map(),reads=[],checks=[];
  const encode=x=>JSON.stringify(x,null,2)+"\n";
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  function need(ok,label){checks.push({label,passed:!!ok});if(!ok)throw new Error(label);}
  async function read(pin,label){
    need(pin&&typeof pin.blob_sha==="string"&&/^[0-9a-f]{40}$/.test(pin.blob_sha),label+" complete blob pin");
    if(!cache.has(pin.blob_sha)){
      const raw=await readBlobRawString(pin.blob_sha);
      need(typeof raw==="string",label+" complete raw string");
      const measured=U.identity(raw);
      need(measured.bytes===pin.bytes&&measured.sha256===pin.sha256,label+" complete bytes and SHA256");
      cache.set(pin.blob_sha,raw);reads.push({label,...pin});
    }else{
      const measured=U.identity(cache.get(pin.blob_sha));
      need(measured.bytes===pin.bytes&&measured.sha256===pin.sha256,label+" shared complete blob identity");
    }
    return cache.get(pin.blob_sha);
  }
  const manifest=JSON.parse(await read(packet.complete_repair_input_manifest,"original source manifest"));
  const original={};
  for(const [path,pin] of Object.entries(manifest.complete_original_files))
    original[path]=await read(pin,"original "+path);
  const repairCode=await read(packet.complete_repair_generator,"complete repair generator");
  const stageCode=await read(packet.complete_preflight_generator,"complete preflight generator");
  const checker=await read(packet.complete_preflight_check,"complete actual CPython checker");
  const sourceInput={source_head:manifest.source_head,complete_original_files:original,
    complete_original_pins:manifest.complete_original_files};
  const repair=new Function(repairCode+"\nreturn generateAutogradReferenceHelperPinRepair;")()(sourceInput,U);
  need(encode(repair.source_review)===await read(packet.complete_repair_source_review,"complete repair source review"),"entire repair source review byte equality");
  need(encode(repair.complete_derivation_ledger)===await read(packet.complete_repair_ledger,"complete seven-file source ledger"),"entire source edits and both inverse ledger byte equality");
  need(Object.keys(repair.files).length===7&&packet.future_production_files.length===7,"exact seven future production candidates");
  for(const row of packet.future_production_files)
    need(repair.files[row.path]===await read(row,"future production "+row.path),"complete generated future source "+row.path);
  const stage=new Function(stageCode+"\nreturn generateAutogradReferenceImportPreflight;")()({
    repair_source_input:sourceInput,repair,production_pins:packet.future_production_files,
    complete_check_source:checker},U);
  need(encode(stage.source_review)===await read(packet.complete_preflight_source_review,"complete preflight source review"),"entire preflight source review byte equality");
  need(Object.keys(stage.files).length===17&&packet.preflight_production_files.length===17,"exact seventeen immediate publication files");
  for(const row of packet.preflight_production_files)
    need(stage.files[row.path]===await read(row,"preflight source "+row.path),"complete generated short preflight source "+row.path);
  const history=JSON.parse(await read(packet.complete_author_draft_history,"complete author source draft history"));
  for(const item of history.complete_source_drafts){
    let forward=item.before;
    for(const edit of item.edits){
      need(forward.slice(edit.offset,edit.offset+edit.before.length)===edit.before,"source draft exact before "+edit.label);
      forward=forward.slice(0,edit.offset)+edit.after+forward.slice(edit.offset+edit.before.length);
    }
    need(forward===item.after,"whole draft forward "+item.name);
    let inverse=item.after;
    for(const edit of [...item.edits].reverse()){
      need(inverse.slice(edit.offset,edit.offset+edit.after.length)===edit.after,"source draft exact after "+edit.label);
      inverse=inverse.slice(0,edit.offset)+edit.before+inverse.slice(edit.offset+edit.after.length);
    }
    need(inverse===item.before,"whole draft inverse "+item.name);
  }
  const candidateRoot=stage.source_lock.candidate_root;
  for(const row of packet.future_production_files){
    need(stage.files[candidateRoot+"/"+row.path]===repair.files[row.path],"same whole bytes future target "+row.path);
    need(!stage.first_publication_paths.includes(row.path),"future active production remains unpublished "+row.path);
  }
  need(history.production_executed_from_discarded_drafts===false,"discarded author drafts were not production execution");
  return {schema:"heptatorch.autograd-reference-helper-repair.complete-source-replay.v1",
    status:"PASS_COMPLETE_SOURCE_REPLAY_ACTUAL_CPYTHON_PENDING",
    checks:checks.length,complete_checks:checks,complete_reads:reads,unique_blob_count:cache.size,
    unique_bytes:reads.reduce((sum,row)=>sum+row.bytes,0),
    repair_checks:repair.source_review.checks,preflight_source_checks:stage.source_review.check_count,
    seven_future_production_files:packet.future_production_files,
    seventeen_preflight_files:packet.preflight_production_files,
    complete_fixture:stage.source_lock.candidate_files["tests/public_tensor_autograd_reference_v1/fixtures.json"],
    original_failed_run:50547036279,actual_CPython_executed:false,native_executed:false,Torch_executed:false,
    numerical_qualification:false,long_workflow_may_publish_only_after_complete_actual_preflight:true};
}
