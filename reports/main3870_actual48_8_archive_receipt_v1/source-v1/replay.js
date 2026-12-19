async function replayMain3870CompleteApplicationRelaySource(ready,readBlobRawString){
 if(typeof readBlobRawString!=="function")throw Error("whole immutable Git blob reader is required");
 const identityRaw=await readBlobRawString(ready.complete_identity.blob_sha);
 if(typeof identityRaw!=="string")throw Error("complete identity raw string required");
 const U=new Function(identityRaw)(),cache=new Map();
 const samePin=(raw,pin)=>{const p=U.identity(raw);if(p.bytes!==pin.bytes||p.sha256!==pin.sha256)throw Error("complete source identity mismatch "+(pin.path||pin.blob_sha));};
 samePin(identityRaw,ready.complete_identity);cache.set(ready.complete_identity.blob_sha,identityRaw);
 const get=async pin=>{const sha=pin.blob_sha,bytes=pin.bytes,digest=pin.sha256;
  if(!/^[0-9a-f]{40}$/.test(sha)||!Number.isSafeInteger(bytes)||bytes<0||!/^[0-9a-f]{64}$/.test(digest))throw Error("complete fixed source locator required");
  let raw=cache.get(sha);if(raw===undefined){raw=await readBlobRawString(sha);if(typeof raw!=="string")throw Error("complete raw string required");samePin(raw,{blob_sha:sha,bytes,sha256:digest});cache.set(sha,raw);}else samePin(raw,{blob_sha:sha,bytes,sha256:digest});return raw;
 };
 const inputRaw=await get(ready.complete_review_input),input=JSON.parse(inputRaw);
 const generatorRaw=await get(ready.complete_generator),generatorInputRaw=await get(ready.complete_generator_input),generatorInput=JSON.parse(generatorInputRaw);
 const productionRaw=await get(ready.complete_production_map),production=JSON.parse(productionRaw);
 if(input.complete_generator!==generatorRaw||JSON.stringify(input.complete_generator_input)!==JSON.stringify(generatorInput)||JSON.stringify(input.complete_production)!==JSON.stringify(production))throw Error("complete generator/reviewer/source inputs are not identical");
 const generated=new Function("return ("+generatorRaw+");")()(generatorInput,U);
 if(JSON.stringify(generated,null,2)+"\n"!==productionRaw)throw Error("complete generated production differs");
 const program=await get(ready.complete_source_reviewer),expected=await get(ready.complete_source_review);
 const review=new Function("return ("+program+");")()(input,U);
 if(JSON.stringify(review,null,2)+"\n"!==expected)throw Error("whole finite source review differs");
 const correction=JSON.parse(await get(ready.preserved_reviewer_correction));
 if(correction.production_files_changed!==false||correction.archive_received!==false||correction.complete_after!==program)throw Error("reviewer correction scope differs");
 let corrected=correction.complete_before;
 for(const edit of correction.edits){if(corrected.split(edit.before).length-1!==edit.count)throw Error("reviewer correction multiplicity");const prior=corrected;corrected=corrected.split(edit.before).join(edit.after);if(corrected.split(edit.after).join(edit.before)!==prior)throw Error("reviewer correction complete inverse");}
 if(corrected!==program)throw Error("whole precise reviewer correction differs");
 const rows=ready.complete_production_files;
 if(rows.length!==27||Object.keys(production.files).length!==27||new Set(rows.map(x=>x.path)).size!==27)throw Error("complete twenty-seven production population");
 const checks=await Promise.allSettled(rows.map(async row=>{const raw=await get(row);if(raw!==production.files[row.path])throw Error("whole production file differs "+row.path);return row.path;}));
 for(const check of checks)if(check.status!=="fulfilled")throw check.reason;
 const roster=JSON.parse(await get(ready.complete_core_roster));
 for(const row of roster.files)await get(row);
 const result={schema:"heptatorch.main3870.complete-application-relay-source-replay.v1",status:"PASS_COMPLETE_SOURCE_GENERATION_AND_REVIEW_ONLY",original_run:50485801261,original_job:155777459816,original_artifact:17311350463,original_ZIP:{bytes:127450064,sha256:"d471b7e14845fd77a30c247f917c88c62f5d75c032c23d584ebc897e120114f0"},production_files:27,source_review_checks:review.checks,complete_production:U.identity(productionRaw),complete_review:U.identity(expected),required_original_paths:840,required_case_files:784,required_original_cases:112,logical_groups:9,actual_transport_window_count:null,actual_selected_bytes:null,whole_archive_received:false,Python_executed:false,native_executed:false,Torch_executed:false,original_comparators_executed:false,qualification:"SOURCE_ONLY; COMPLETE_ORIGINAL_RECEIPT_AND_SEMANTICS_PENDING"};
 if(ready.expected_complete_replay){const raw=await get(ready.expected_complete_replay);if(JSON.stringify(result,null,2)+"\n"!==raw)throw Error("complete source replay result differs");}
 return result;
}