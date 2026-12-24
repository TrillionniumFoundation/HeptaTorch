const PROGRAM={
  "path": "continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/independent-header-review-v1/review_runtime_header.js",
  "blob_sha": "bd70688f9b621cf0888fddafeda06d659cb2bacf",
  "bytes": 41794,
  "sha256": "5a8f33e798d77bb2b27afcedcd2444afc497d7e6321dc998759cda7fe3d9b260"
};
const FINDING={
  "path": "continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/independent-header-review-v1/complete-finding.json",
  "blob_sha": "ac54dfcdc8f5202abfc861e98bb6b4e2b6563f60",
  "bytes": 361800,
  "sha256": "bd0461a657860637e5a97023c9c30e47571f78c5908287869ef7c1a7ce8378b9"
};
async function runRuntimeHeaderReviewEntry(IO,H){
 const programRaw=await IO.read(PROGRAM),expectedRaw=await IO.read(FINDING);
 const take=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 function canonical(x){return Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;}
 const eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 if(!eq(H.identity(programRaw),take(PROGRAM))||!eq(H.identity(expectedRaw),take(FINDING)))throw Error("complete entry input identity");
 const actual=await Function(programRaw+";return runRuntimeHeaderCompatibilityReview")()(IO,H);
 const raw=JSON.stringify(canonical(actual),null,2)+"\n";
 if(raw!==expectedRaw||!eq(H.identity(raw),take(FINDING)))throw Error("complete replay differs from sealed finding");
 return {schema:"heptatorch.owner-empty-page.header-review-entry.v1",status:"COMPLETE_REPLAY_BYTE_EQUAL",program:PROGRAM,finding:FINDING,complete_source:actual.complete_source,whole_input_count:actual.full_input_count,whole_input_bytes:actual.full_input_bytes,scanner_counts:actual.scanner_counts,authority:actual.authority,complete_finding:actual};
}
