async function replayFinal3777MatrixPeer(packet, readBlob) {
  if(packet.schema!=="heptatorch.main3777.matrix.final-peer-capsule.v1")throw Error("exact peer capsule schema");
  const repo=packet.repository, cache=new Map(), reads=[];
  const raw=async loc=>{if(!loc||!/^[a-f0-9]{40}$/.test(loc.blob_sha))throw Error("whole immutable blob locator");if(cache.has(loc.blob_sha))return cache.get(loc.blob_sha);const s=await readBlob(loc.blob_sha,repo);if(typeof s!=="string")throw Error("entire raw UTF8 response");cache.set(loc.blob_sha,s);reads.push({blob_sha:loc.blob_sha,bytes:loc.bytes,sha256:loc.sha256});return s;};
  const identityCode=await raw(packet.identity);
  const U=new Function(identityCode)();
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const checked=async loc=>{const s=await raw(loc);if(!same(U.identity(s),{bytes:loc.bytes,sha256:loc.sha256}))throw Error("whole immutable source identity "+loc.blob_sha);return s;};
  await checked(packet.identity);
  const manifest=JSON.parse(await checked(packet.inputs));
  if(manifest.repository!==repo||manifest.schema!=="heptatorch.main3777.matrix.independent-peer-inputs.v1")throw Error("exact input manifest");
  const input={roster_raw:await checked(manifest.roster),workflow_input_raw:await checked(manifest.workflow_input),complete_selected_files:{},complete_historical_files:{},complete_sourcecheck_template:await checked(manifest.sourcecheck_template),complete_historical_qualifier:await checked(manifest.historical_qualifier),actual_activation_raw:await checked(manifest.actual_activation)};
  for(const row of manifest.selected_files){if(Object.hasOwn(input.complete_selected_files,row.path))throw Error("duplicate selected path");input.complete_selected_files[row.path]=await checked(row);}
  for(const row of manifest.historical_files){if(Object.hasOwn(input.complete_historical_files,row.path))throw Error("duplicate historical path");input.complete_historical_files[row.path]=await checked(row);}
  const code=await checked(packet.program), expected=await checked(packet.expected_result), fixes=JSON.parse(await checked(packet.reader_corrections));
  const failedRaw=await checked(packet.first_reader_failure),failed=JSON.parse(failedRaw);
  let v=failed.complete_program;
  if(failed.error!=="Error: all earlier failures preserved"||failed.production_modified!==false)throw Error("original independent reader failure retained");
  for(const e of fixes.complete_edits){if(!same(U.identity(v),e.original)||v.indexOf(e.before)!==e.at||v.split(e.before).length!==2)throw Error("whole reader original edit");const next=v.replace(e.before,e.after);if(!same(U.identity(next),e.current)||next.replace(e.after,e.before)!==v)throw Error("whole exact reader forward/inverse");v=next;}
  if(v!==code)throw Error("entire final reviewer derived from preserved original failure");
  const review=new Function("return ("+code+");")(),result=review(input,U.identity),resultRaw=JSON.stringify(result,null,2)+"\n";
  if(resultRaw!==expected)throw Error("entire2312 independent source result did not reproduce byte for byte");
  return {schema:"heptatorch.main3777.matrix.final-independent-peer-replay.v1",status:"PASS_COMPLETE_INDEPENDENT_SOURCE_INTERFACE_REPLAY",checks:result.checks,complete_result:result,result_identity:U.identity(resultRaw),whole_result_byte_equal:true,immutable_input_reads:reads,full_production_paths_checked:manifest.selected_files.length,full_roster_paths:88,original_independent_reader_failure_preserved:true,production_modified:false,Python_executed:false,native_executed:false,Torch_executed:false,application_qualification:"HOLD"};
}