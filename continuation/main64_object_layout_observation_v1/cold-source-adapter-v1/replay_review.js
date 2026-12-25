return async function replay(IO,H){
 const REVIEW={"path":"continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/review_source.js","blob_sha":"a64a9b8c2552e6dbd03c0b19e32018af836e1298","bytes":20834,"sha256":"57cfd5f15330ee13808f92d1533c5b9a970e2b0b89d7103cd2b9997cbe62c836"};
 const FINDING={"path":"continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/findings.json","blob_sha":"64bf7d9958395494d2cc498f0397c2f46182284a","bytes":120065,"sha256":"f1f11e2b994d3a3605862b4659a032d9c123aea965c91c3fae39986ff1438ca3"};
 const review=await IO.read(REVIEW),sealed=await IO.read(FINDING);
 for(const [raw,pin] of [[review,REVIEW],[sealed,FINDING]]){
  const got=H.identity(raw);if(["blob_sha","bytes","sha256"].some(k=>got[k]!==pin[k]))throw Error("complete fixed Q adapter dependency");
 }
 const result=await Function(review)()(IO,H);
 if(JSON.stringify(result,null,2)+"\n"!==sealed)throw Error("complete independent Q adapter finding differs");
 return result;
};
