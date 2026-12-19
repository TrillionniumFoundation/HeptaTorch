async function replayPublicDtypeFrontend(packet, readBlobRaw) {
  const U=new Function(packet.complete_identity_source)();
  const need=(ok,why)=>{if(!ok)throw Error("dtype frontend replay: "+why);};
  const reads=[],cache=new Map();
  async function get(ref) {
    if(cache.has(ref.blob_sha))return cache.get(ref.blob_sha);
    const raw=await readBlobRaw(ref.blob_sha);
    need(typeof raw==="string","complete UTF8 Git blob");
    need(JSON.stringify(U.identity(raw))===JSON.stringify({bytes:ref.bytes,sha256:ref.sha256}),"whole input "+ref.blob_sha);
    cache.set(ref.blob_sha,raw);reads.push({blob_sha:ref.blob_sha,...U.identity(raw)});return raw;
  }
  need(packet.schema==="heptatorch.public-dtype-frontend.replay-capsule.v1","capsule schema");
  const source=await get(packet.input), originalAssembly=await get(packet.assembly), originalReview=await get(packet.review_result);
  const generator=await get(packet.generator),reviewer=await get(packet.reviewer);
  need(generator===packet.complete_generator&&reviewer===packet.complete_reviewer,"whole replay source programs");
  const input=JSON.parse(source),current=new Function("return ("+generator+");")()(input,U);
  need(JSON.stringify(current,null,2)+"\n"===originalAssembly,"entire source assembly exactly reproduced");
  const reviewed=new Function("return ("+reviewer+");")()(input,current,U);
  need(JSON.stringify(reviewed,null,2)+"\n"===originalReview,"entire finite source review exactly reproduced");
  need(packet.complete_production_roster.length===Object.keys(current.complete_files).length,"all production files");
  for(const ref of packet.complete_production_roster){
    const raw=await get(ref);need(raw===current.complete_files[ref.path],"every complete final production blob "+ref.path);
  }
  return {schema:"heptatorch.public-dtype-frontend.complete-replay.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY",
    complete_blob_reads:reads,actual_complete_production_files:packet.complete_production_roster.length,
    complete_source_assembly_identity:U.identity(originalAssembly),complete_finite_review_identity:U.identity(originalReview),
    source_checks:reviewed.checks,complete_finite_review:reviewed,
    complete_workflow_derivation:current.complete_report.complete_workflow_derivation,
    profile_pending:true,actual_new_Python_executed:false,actual_new_native_executed:false,
    actual_new_Torch_executed:false,new_public_regression_actual:"PENDING_REAL_WORKFLOW",
    full_frontend_qualified:false,canonical_manifest_changed:false,acceptance_registry_changed:false};
}