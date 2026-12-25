(async function replayCallerRepair(IO,H) {
 const program={
  "path": "continuation/installed_profile_source_context_v1/review_caller.js",
  "blob_sha": "65df262a4e179affa95f969c189e0d1a4e1a3388",
  "bytes": 12632,
  "sha256": "3f682d57fb4bec3dcc98764e493965bcdd6fe7a577cd6d58e986d6efcaefb606"
};
 const finding={
  "path": "continuation/installed_profile_source_context_v1/complete-static-review.json",
  "blob_sha": "e8d97f038d51c0f99277f84176ebe48df176bf1f",
  "bytes": 18264,
  "sha256": "653f94c31fa53317c48b0eda4ea07f340d03230272e2b90b2559a75b6df0a517"
};
 const raw=await IO.read(program),recorded=await IO.read(finding);
 const pin3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 if(JSON.stringify(H.identity(raw))!==JSON.stringify(pin3(program))||JSON.stringify(H.identity(recorded))!==JSON.stringify(pin3(finding)))throw Error('complete reviewer and sealed finding');
 const value=await Function('return '+raw)()(IO,H);
 if(JSON.stringify(value,null,2)+'\n'!==recorded)throw Error('complete caller repair review replay differs');
 return {status:'PASS_COMPLETE_CALLER_REPAIR_REPLAY',program,finding,checks:value.check_count,whole:value.whole_inputs.logical_count,bytes:value.whole_inputs.logical_bytes};
})
