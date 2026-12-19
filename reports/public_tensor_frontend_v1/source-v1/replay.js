async function replayPublicTensorFrontendSource(readBlob, pins){
 const repository="TrillionniumFoundation/HeptaTorch";
 if(typeof readBlob!=="function"||pins.schema!=="heptatorch.public.tensor-entire-replay-inputs.v1")throw Error("complete replay API/schema");
 const records=[];
 async function rawRead(pin){
  if(!pin||!/^[0-9a-f]{40}$/.test(pin.blob_sha)||!Number.isInteger(pin.bytes)||pin.bytes<0||pin.bytes>3000000||!/^[0-9a-f]{64}$/.test(pin.sha256))throw Error("complete fixed blob pin");
  const raw=await readBlob(pin.blob_sha,repository);
  if(typeof raw!=="string")throw Error("readBlob must return complete UTF8 text");
  return raw;
 }
 const identityRaw=await rawRead(pins.identity);
 const U=new Function(identityRaw)();
 function verify(raw,pin,label){
  const got=U.identity(raw);
  if(got.bytes!==pin.bytes||got.sha256!==pin.sha256)throw Error("whole identity differs: "+label);
  records.push({label,blob_sha:pin.blob_sha,bytes:got.bytes,sha256:got.sha256});
  return raw;
 }
 verify(identityRaw,pins.identity,"complete original identity source");
 const program=verify(await rawRead(pins.reviewer),pins.reviewer,"complete source-review program");
 const inputRaw=verify(await rawRead(pins.input),pins.input,"complete original/new source input");
 const expectedRaw=verify(await rawRead(pins.expected_result),pins.expected_result,"complete expected source-review result");
 const rosterRaw=verify(await rawRead(pins.production_roster),pins.production_roster,"complete production roster");
 const input=JSON.parse(inputRaw),roster=JSON.parse(rosterRaw);
 if(roster.schema!=="heptatorch.public.tensor-production-roster.v1"||roster.files!==17||roster.complete_files.length!==17)throw Error("whole seventeen-file production roster");
 const seen=new Set();
 for(const row of roster.complete_files){
  if(seen.has(row.path)||typeof input.complete_files[row.path]!=="string")throw Error("unique complete production path");
  seen.add(row.path);
  const raw=verify(await rawRead(row),row,"complete production "+row.path);
  if(raw!==input.complete_files[row.path])throw Error("whole production/input byte mismatch: "+row.path);
 }
 if(seen.size!==Object.keys(input.complete_files).length)throw Error("complete production input coverage");
 const review=new Function("return ("+program+");")();
 const actual=review(input,U),actualRaw=JSON.stringify(actual,null,2)+"\n";
 if(actualRaw!==expectedRaw)throw Error("entire finite source review did not reproduce byte for byte");
 if(actual.status!=="PASS_FINITE_SOURCE_INTERFACE_AND_WHOLE_WORKFLOW_REPLAY_ONLY"||actual.checks!==453||actual.whole_workflow_checks!==209)throw Error("exact finite source review scope");
 return{schema:"heptatorch.public.tensor-entire-replay-result.v1",status:"PASS_COMPLETE_SAME_SOURCE_AND_ALL_SEVENTEEN_BLOBS_REPLAY_ONLY",complete_source_review:actual,complete_source_review_identity:U.identity(actualRaw),complete_whole_blob_reads:records,whole_blob_read_count:records.length,complete_production_files_compared:seen.size,all_whole_production_bytes_equal:true,all_original_dtype_source_files_unchanged:true,CPython_executed:false,native_or_HIA_VM_executed:false,new_Tensor_CI_result_received:false,canonical_default_or_acceptance_registry_changed:false,global_coverage_counts_changed:false};
}
