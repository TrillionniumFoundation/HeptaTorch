async function replayAdam16ArchiveBindingFix(ready,readBlobRawString){
 if(typeof readBlobRawString!=="function")throw Error("whole Git blob reader is required");
 const identityRaw=await readBlobRawString(ready.complete_identity.blob_sha);
 if(typeof identityRaw!=="string")throw Error("identity is not a whole raw string");
 const U=new Function(identityRaw)(),seen=new Map([[ready.complete_identity.blob_sha,identityRaw]]);
 const samePin=(raw,pin)=>{const got=U.identity(raw);if(got.bytes!==pin.bytes||got.sha256!==pin.sha256)throw Error("complete blob identity mismatch "+(pin.path||pin.blob_sha));};
 samePin(identityRaw,ready.complete_identity);
 const get=async pin=>{const sha=pin.blob_sha,bytes=pin.bytes,digest=pin.sha256;
  if(!/^[0-9a-f]{40}$/.test(sha)||!Number.isSafeInteger(bytes)||bytes<0||!/^[0-9a-f]{64}$/.test(digest))throw Error("complete fixed locator required");
  let raw=seen.get(sha);if(raw===undefined){raw=await readBlobRawString(sha);if(typeof raw!=="string")throw Error("whole raw UTF-8 string required "+sha);samePin(raw,{blob_sha:sha,bytes,sha256:digest});seen.set(sha,raw);}else samePin(raw,{blob_sha:sha,bytes,sha256:digest});return raw;
 };
 const input=JSON.parse(await get(ready.complete_inputs));
 const derivationRaw=await get(ready.complete_derivation),derived=JSON.parse(derivationRaw);
 const generatorRaw=await get(ready.complete_generator);
 const diagnosticRaw=await get(ready.complete_diagnostic_program),diagnosisRaw=await get(ready.complete_diagnosis),diagnosis=JSON.parse(diagnosisRaw);
 const reviewRaw=await get(ready.complete_source_reviewer),reviewResultRaw=await get(ready.complete_source_review);
 const originals=input.complete_original_sources;
 const sourceChecks=await Promise.allSettled(Object.values(originals).map(async row=>{const raw=await get(row);if(raw!==row.raw)throw Error("complete original source body differs "+row.path);return row.path;}));
 for(const item of sourceChecks)if(item.status!=="fulfilled")throw item.reason;
 const official={};const officialChecks=await Promise.allSettled(Object.entries(input.complete_official_inputs).map(async([name,pin])=>{official[name]=await get(pin);return name;}));
 for(const item of officialChecks)if(item.status!=="fulfilled")throw item.reason;
 const diagnosticInput={...official,contract:originals["contract.json"].raw,cases:originals["cases.json"].raw,archive:originals["archive.py"].raw,build_admission:originals["build_admission.py"].raw,controller:originals["controller.py"].raw,native_archive:originals["native_archive.py"].raw};
 const actual=new Function("return ("+diagnosticRaw+");")()(diagnosticInput,U);
 if(JSON.stringify(actual,null,2)+"\n"!==diagnosisRaw)throw Error("complete actual failed-run diagnosis differs");
 const generated=new Function("return ("+generatorRaw+");")()(input.complete_generator_input,U);
 if(JSON.stringify(generated,null,2)+"\n"!==derivationRaw)throw Error("complete exact three-file source derivation differs");
 const review=new Function("return ("+reviewRaw+");")()(input,generatorRaw,derived,diagnosis,U);
 if(JSON.stringify(review,null,2)+"\n"!==reviewResultRaw)throw Error("complete finite source review differs");
 const productions=await Promise.allSettled(ready.complete_production_files.map(async row=>{const raw=await get(row);if(raw!==generated.files[row.path])throw Error("complete production body differs "+row.path);return row.path;}));
 for(const item of productions)if(item.status!=="fulfilled")throw item.reason;
 const roster=JSON.parse(await get(ready.complete_publication_roster));
 for(const row of roster.files)await get(row);
 const output={schema:"heptatorch.main3777-adam16.actual50492067279.archive-binding-full-replay.v1",status:"PASS_COMPLETE_FAILED_RUN_AND_EXACT_ARCHIVE_SOURCE_REPLAY_ONLY",original_run:50492067279,original_job:155796647099,original_head:"b8019f2040c0902b457d20ef266fa64ae16a77cf",original_attempt:1,complete_original_sources:sourceChecks.length,complete_official_files:Object.keys(official).length,complete_production_files:productions.length,publication_files:roster.files.length,actual_log_diagnosis_checks:actual.checks,source_binding_checks:review.checks,complete_diagnosis:U.identity(diagnosisRaw),complete_derivation:U.identity(derivationRaw),complete_source_review:U.identity(reviewResultRaw),exact_all_serialized_results:true,native_TAR_downloaded:false,individual_case_reports_received:false,case_numerical_failure_reason:"UNKNOWN_WITHOUT_ORIGINAL_CASE_REPORTS_AND_WIRE",original_failure_requalified:false,Python_executed:false,native_executed:false,Torch_executed:false,archive_executed:false,qualification:"SOURCE_AND_PRESERVED_ORIGINAL_FAILURE_ONLY"};
 if(ready.expected_complete_replay){const expectedRaw=await get(ready.expected_complete_replay);if(JSON.stringify(output,null,2)+"\n"!==expectedRaw)throw Error("whole published replay output differs");}
 return output;
}