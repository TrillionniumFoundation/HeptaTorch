function runBoundedBundleNegativeControls(make,identity,codec,parseJSON,sha,preparation,part){
 const reader=make(identity,codec,parseJSON,sha),clone=x=>JSON.parse(JSON.stringify(x)),cases=[];
 function reject(name,run){let message=null;try{run();}catch(e){message=String(e.message||e);}if(message===null)throw Error("negative accepted: "+name);cases.push({name,rejected:true,message});}
 function editLog(log,predicate,edit){
  let found=false;
  const out=log.split("\n").map(line=>{
   const raw=line.replace(/^[0-9]{4}-[0-9]{2}-[0-9]{2}T\S+Z /,"");
   if(!raw.startsWith("{"))return line;
   const value=parseJSON(raw).value;
   if(!found&&predicate(value)){found=true;return line.slice(0,line.length-raw.length)+JSON.stringify(edit(clone(value)));}
   return line;
  }).join("\n");
  if(!found)throw Error("control target missing");return out;
 }
 const chunk=x=>x.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK";
 const first=x=>chunk(x)&&x.chunk_index===0;
 function partChange(name,edit){reject(name,()=>{const a=clone(part);edit(a);reader.receivePart(a);});}
 for(const [name,edit]of [
  ["wrong-run-id",a=>a.run.id++],["wrong-run-attempt",a=>a.run.run_attempt++],
  ["wrong-run-head",a=>a.run.head_sha="1".repeat(40)],["wrong-workflow",a=>a.run.path+=".other"],
  ["wrong-job-run",a=>a.job.run_id++],["wrong-job-head",a=>a.job.head_sha="1".repeat(40)],
  ["missing-full-job-head",a=>delete a.job.head_sha],["missing-full-job-attempt",a=>delete a.job.run_attempt],
  ["wrong-job-attempt",a=>a.job.run_attempt++],["wrong-job-name",a=>a.job.name+="-wrong"],
  ["failed-job",a=>a.job.conclusion="failure"],["incomplete-job",a=>a.job.status="in_progress"],
  ["expired-artifact",a=>a.artifact.expired=true],["wrong-artifact-digest",a=>a.artifact.digest="sha256:"+"0".repeat(64)],
  ["wrong-artifact-name",a=>a.artifact.name+="-wrong"],["wrong-artifact-run",a=>a.artifact.workflow_run.id++],
  ["wrong-artifact-head",a=>a.artifact.workflow_run.head_sha="1".repeat(40)],
  ["missing-artifact-run",a=>delete a.artifact.workflow_run],["zero-artifact-extent",a=>a.artifact.size_in_bytes=0],
  ["changed-complete-contract",a=>a.contractRaw+=" "],["out-of-bounds-index",a=>a.index=192]
 ])partChange(name,edit);
 const updates=[
  ["wrong-chunk-index","chunk_index",1],["wrong-chunk-count","chunk_count",0],["wrong-text-offset","text_offset",1],
  ["wrong-chunk-role","role","wrong"],["wrong-original-member","original_member","undeclared.bin"],
  ["wrong-encoding","encoding","hex"],["wrong-chunk-text-sha","chunk_text_sha256","0".repeat(64)],
  ["false-roundtrip","complete_zlib_EOF_and_byte_roundtrip",false],["wrong-part-index","part_index",1],
  ["wrong-part-count","part_count",1],["wrong-part-offset","part_offset",1],
  ["wrong-bundle-index","bundle_index",1],["wrong-bundle-count","bundle_count",1],
  ["wrong-bundle-member","bundle_member","other.bin"],["wrong-bundle-local-index","bundle_part_index",1],
  ["wrong-bundle-offset","bundle_offset",1],["undeclared-chunk-field","extra","unexpected"]
 ];
 for(const [name,key,value]of updates)partChange(name,a=>a.log=editLog(a.log,first,r=>({...r,[key]:value})));
 for(const key of ["complete_identity","compressed_identity","whole_payload_identity","manifest_identity","part_identity","bundle_identity"])
  partChange("wrong-whole-"+key,a=>a.log=editLog(a.log,first,r=>({...r,[key]:{...r[key],sha256:"0".repeat(64)}})));
 partChange("short-original-chunk",a=>a.log=editLog(a.log,first,r=>({...r,encoded:r.encoded.slice(0,-4)})));
 partChange("wrong-native-source-pin",a=>a.log=editLog(a.log,x=>x.status===reader.profiles.short32v2.pinStatus,r=>({...r,native_executed:true})));
 partChange("missing-source-pin-file",a=>a.log=editLog(a.log,x=>x.status===reader.profiles.short32v2.pinStatus,r=>({...r,complete_files:r.complete_files-1})));
 partChange("wrong-complete-part-receipt",a=>a.log=editLog(a.log,x=>x.status===reader.profiles.short32v2.partStatus,r=>({...r,part:{...r.part,offset:r.part.offset+1}})));
 partChange("wrong-complete-file-census",a=>a.log=editLog(a.log,x=>x.status===reader.profiles.short32v2.partStatus,r=>({...r,complete_files:r.complete_files+1})));
 partChange("unfinalized-original-artifact",a=>a.log=editLog(a.log,x=>x.status==="COMPLETE_REPORT_PART_EVIDENCE_UPLOAD_FINALIZED",r=>({...r,status:"UNFINALIZED"})));
 partChange("duplicate-complete-original-chunk",a=>{const row=reader.records(a.log).find(x=>first(x.value));a.log+="\n"+JSON.stringify(row.value)+"\n";});
 partChange("extra-undeclared-compressed-member",a=>{const row=reader.records(a.log).find(x=>first(x.value));a.log+="\n"+JSON.stringify({...row.value,original_member:"undeclared.bin"})+"\n";});
 partChange("missing-entire-original-chunk",a=>{
  let removed=false;a.log=a.log.split("\n").filter(line=>{
   const raw=line.replace(/^[0-9]{4}-[0-9]{2}-[0-9]{2}T\S+Z /,"");
   if(!removed&&raw.startsWith("{")&&first(parseJSON(raw).value)){removed=true;return false;}return true;
  }).join("\n");if(!removed)throw Error("missing target");
 });
 const original=clone(JSON.parse(preparation.log?reader.receivePreparation(preparation).manifest.raw:part.manifestRaw));
 function manifestChange(name,edit){reject("manifest-"+name,()=>{const value=clone(original);edit(value);reader.validateManifest({profile:part.profile,contractRaw:part.contractRaw,manifestRaw:JSON.stringify(value)});});}
 for(const [name,edit]of [
  ["wrong-source-run",m=>m.source_run++],["wrong-source-job",m=>m.source_job++],
  ["wrong-source-head",m=>m.source_head="1".repeat(40)],["wrong-source-artifact",m=>m.source_artifact++],
  ["wrong-source-ZIP",m=>m.source_zip.sha256="0".repeat(64)],
  ["false-original-scope",m=>m.original_failure_reclassified=true],
  ["invented-poststate",m=>m.failed_poststate_inferred=true],
  ["native-qualification",m=>m.native_or_Torch_executed=true],
  ["wrong-layout",m=>m.complete_payload.layout="v1"],["wrong-part-size",m=>m.complete_payload.part_bytes=2],
  ["wrong-global-part-count",m=>m.complete_payload.part_count--],
  ["missing-entire-bundle",m=>m.complete_payload.bundles.pop()],
  ["reordered-complete-bundles",m=>m.complete_payload.bundles.reverse()],
  ["wrong-bundle-name",m=>m.complete_payload.bundles[0].member="other.bin"],
  ["wrong-bundle-offset",m=>m.complete_payload.bundles[1].offset++],
  ["short-preceding-bundle",m=>m.complete_payload.bundles[0].identity.bytes--],
  ["wrong-bundle-part-count",m=>m.complete_payload.bundles[1].part_count--],
  ["wrong-flat-part",m=>m.complete_payload.parts[0].sha256="0".repeat(64)],
  ["wrong-local-part",m=>m.complete_payload.bundles[0].parts[0].sha256="0".repeat(64)],
  ["missing-entire-file",m=>m.complete_payload.files.shift()],
  ["overlapping-file-interval",m=>m.complete_payload.files[1].bundle_offset--],
  ["trailing-file-byte",m=>m.complete_payload.files.at(-1).identity.bytes++],
  ["duplicate-file-path",m=>m.complete_payload.files[1].path=m.complete_payload.files[0].path],
  ["unsafe-file-path",m=>m.complete_payload.files[0].path="../outside"],
  ["missing-inventory-file",m=>delete m.complete_artifact_payloads[m.complete_payload.files[0].path]],
  ["changed-inventory-file",m=>m.complete_artifact_payloads[m.complete_payload.files[0].path].sha256="0".repeat(64)],
  ["unexpected-self-index",m=>m.complete_artifact_payloads["payload-plan.json"]={bytes:1,sha256:"0".repeat(64)}],
  ["wrong-complete-source-helper",m=>{const f=m.complete_payload.files.find(f=>f.path==="recovered/reader-source.py");f.identity.sha256="0".repeat(64);m.complete_artifact_payloads[f.path].sha256=f.identity.sha256;}],
  ["wrong-required-population",m=>m.expected_complete_population.complete_required_paths.pop()],
  ["wrong-original-inner-stream",m=>m.whole_original_failure_scope.complete_inner_process_records[0].complete_original_record.stdout_sha256="0".repeat(64)],
  ["wrong-original-report-binding",m=>m.whole_original_failure_scope.complete_child_diagnostics.sha256="0".repeat(64)]
 ])manifestChange(name,edit);
 return{schema:"heptatorch.bounded-bundle-host.complete-negative-controls.v1",
  actual_baseline_preparation_log:identity(preparation.log),actual_baseline_part_log:identity(part.log),
  baseline_profile:part.profile,complete_control_rows:cases,all_invalid_inputs_rejected:true,
  mutations_are_control_inputs_only:true,new_native_or_Torch_execution:false,original_failure_reclassified:false};
}