async function replayActualProofBoundary50533530876(io, inputs) {
  if (!io || typeof io.read_text !== "function") throw Error("complete immutable blob reader required");
  const rawIdentity=await io.read_text(inputs.identity);
  const U=new Function(rawIdentity)();
  const eq=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
  if(!eq(U.identity(rawIdentity),inputs.identity))throw Error("whole identity source changed");
  const reads=[{blob_sha:inputs.identity.blob_sha,bytes:inputs.identity.bytes,sha256:inputs.identity.sha256}];
  async function take(loc){const raw=await io.read_text(loc);if(typeof raw!=="string"||!eq(U.identity(raw),loc))throw Error("whole immutable replay input "+loc.blob_sha);return raw;}
  const ordered=[["parser",inputs.lossless_JSON],["program",inputs.program],["report",inputs.complete_original_report],["expected",inputs.expected_result],
    ...Object.entries(inputs.originals).map(([n,l])=>["original:"+n,l]),...inputs.sources.map(l=>["source:"+l.path,l])];
  const settled=await Promise.allSettled(ordered.map(async([name,loc])=>({name,raw:await take(loc),loc})));
  const cache={};
  for(let i=0;i<settled.length;i++){const r=settled[i];if(r.status!=="fulfilled")throw r.reason;cache[r.value.name]=r.value.raw;reads.push({blob_sha:r.value.loc.blob_sha,bytes:r.value.loc.bytes,sha256:r.value.loc.sha256});}
  const subject={schema:"heptatorch.actual.proof-boundary.complete-input.v1",originals:{},complete_sources:{},complete_report_raw:cache.report};
  for(const[name,loc]of Object.entries(inputs.originals))subject.originals[name]={raw:cache["original:"+name],identity:{bytes:loc.bytes,sha256:loc.sha256}};
  for(const loc of inputs.sources)subject.complete_sources[loc.path]={raw:cache["source:"+loc.path],origin:{bytes:loc.bytes,sha256:loc.sha256}};
  const reader=new Function("return ("+cache.program+");")(),parser=new Function(cache.parser)();
  const result=reader(subject,U,parser),raw=JSON.stringify(result,null,2)+"\n";
  if(raw!==cache.expected)throw Error("entire actual semantic receipt not reproduced byte for byte");
  return {schema:"heptatorch.actual.proof-boundary.full-replay.v1",status:"PASS_ENTIRE_ACTUAL_PROOF_BOUNDARY_RECEIPT_REPLAY_ONLY",whole_reads:reads,complete_reproduced_result:U.identity(raw),complete_result:result,CPython_executed:false,native_executed:false,Torch_executed:false,archive_decoded:false};
}