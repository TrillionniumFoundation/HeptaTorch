async function replayMain3908OriginalReportWindows(packet,readBlob,onProgress){
 const bootstrap=await readBlob(packet.identity.blob_sha),U=new Function(bootstrap)(),reads=[],cache=new Map([[packet.identity.blob_sha,bootstrap]]);
 function pin(raw){return U.identity(raw);}
 function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 function need(ok,why){if(!ok)throw Error("3908 window full-source replay: "+why);}
 async function whole(p,label){
  need(p&&typeof p.blob_sha==="string"&&Number.isSafeInteger(p.bytes)&&typeof p.sha256==="string","complete locator "+label);
  let raw=cache.get(p.blob_sha);if(raw===undefined){raw=await readBlob(p.blob_sha);cache.set(p.blob_sha,raw);}
  need(typeof raw==="string"&&same(pin(raw),{bytes:p.bytes,sha256:p.sha256}),"whole immutable blob "+label);
  reads.push({ordinal:reads.length,label,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  if(onProgress)await onProgress({complete_readbacks:reads.length,unique_blobs:cache.size,last_label:label});
  return raw;
 }
 need(same(pin(bootstrap),{bytes:packet.identity.bytes,sha256:packet.identity.sha256}),"entire fixed identity helper");
 const inputRaw=await whole(packet.input,"complete generation input"),program=await whole(packet.generator,"complete generator");
 const input=JSON.parse(inputRaw),derive=new Function("return ("+program+");")();
 const result=derive(input,U),raw=JSON.stringify(result,null,2)+"\n";
 const expectedRaw=await whole(packet.expected_derivation,"entire expected generation output");
 need(raw===expectedRaw,"entire independent complete generation result byte-for-byte");
 const reviewSource=await whole(packet.reviewer,"whole finite source reviewer"),review=new Function("return ("+reviewSource+");")()(input,result,U);
 const reviewRaw=JSON.stringify(review,null,2)+"\n";
 need(reviewRaw===await whole(packet.expected_review,"whole expected finite source result"),"entire finite source report byte-for-byte");
 const rosterRaw=await whole(packet.production_roster,"whole complete production roster"),roster=JSON.parse(rosterRaw);
 need(roster.length===18&&new Set(roster.map(r=>r.path)).size===18&&Object.keys(result.complete_files).length===18,"entire exact eighteen production population");
 for(const row of roster){const actual=await whole(row,"production/"+row.path);need(actual===result.complete_files[row.path],"entire derived production file "+row.path);}
 for(const row of packet.complete_source_history)await whole(row,row.role);
 need(result.Python_executed===false&&review.Python_executed===false&&result.native_qualification===false&&review.native_qualification===false,"source-only historical and actual boundaries");
 return {schema:"heptatorch.main3908.original-report-window.full-source-replay.v1",status:"PASS_ENTIRE_GENERATOR_REVIEW_AND_EIGHTEEN_FILES_BYTE_EQUAL_SOURCE_ONLY",complete_readbacks:reads,unique_whole_blobs:cache.size,complete_generation_identity:pin(raw),complete_finite_source_review_identity:pin(reviewRaw),source_generation_checks:result.checks,finite_interface_checks:review.checks,complete_eighteen_production_identities:result.complete_file_identities,complete_fixed_window_plan:result.complete_fixed_windows,original_metadata_actual_receipt:input.metadata_actual_receipt,entire_generation_byte_equal:true,entire_finite_review_byte_equal:true,all_production_whole_bytes_equal:true,Python_executed:false,ZIP_gzip_or_TAR_decoded:false,original_reports_received:false,native_or_Torch_reexecuted:false,original_native_run_failure_preserved:true,native_qualification:false};
}