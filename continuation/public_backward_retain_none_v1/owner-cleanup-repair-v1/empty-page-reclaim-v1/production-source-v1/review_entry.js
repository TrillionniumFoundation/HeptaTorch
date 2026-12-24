async function runEmptyPageProductionEntry(IO,H) {
  const PROGRAM={"path":"continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/empty-page-reclaim-v1/production-source-v1/review_production.js","blob_sha":"7e48c161ed9e0269a779f70ba27f03e84ab17a11","bytes":18136,"sha256":"41ad826b796e98d7c76c4c7fd848da981363e8e1a4c0f92b7e44a057213ba886"};
  const FINDING={"path":"continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/empty-page-reclaim-v1/production-source-v1/hosted-production-review.json","blob_sha":"282366b0d5fd5e4bf66444456c5a93b6eca310f6","bytes":16198,"sha256":"ebce00e06501cb2c506097e13a3a32e5afc9c593d07fdc46d4ae6473eef99061"};
  const code=await IO.read(PROGRAM), expected=await IO.read(FINDING);
  const strip=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
  if(JSON.stringify(H.identity(code))!==JSON.stringify(strip(PROGRAM)) || JSON.stringify(H.identity(expected))!==JSON.stringify(strip(FINDING))) throw Error("complete review/finding identity");
  const result=await Function(code+";return runEmptyPageProductionReview")()(IO,H);
  const raw=JSON.stringify(canonical(result),null,2)+"\n";
  if(raw!==expected) throw Error("full independent production derivation differs from sealed finding");
  return {status:result.status,checks:result.checks,whole_inputs:result.whole_inputs,whole_input_bytes:result.whole_input_bytes,finding:FINDING,complete_finding_equal:true,actual_CPython:false,actual_HIA_compilation:false,actual_HIA_execution:false,compatibility_qualification:false};
}
