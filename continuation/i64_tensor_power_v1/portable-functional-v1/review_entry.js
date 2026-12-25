async function runPortablePowerFunctionalReview(IO,H){
 const spec={
  "review": {
    "path": "continuation/i64_tensor_power_v1/portable-functional-v1/review.js",
    "blob_sha": "ed2ff228caad32af9f866d648d48a28beb16227f",
    "bytes": 14309,
    "sha256": "3c7df4de64741b1beb03e43a1be48c47c18a90c4e1258362344d42ecbe957820"
  },
  "input": {
    "path": "continuation/i64_tensor_power_v1/portable-functional-v1/review-input.json",
    "blob_sha": "2195017ca0b482a9f4dfa5edab18943fbf278395",
    "bytes": 2333,
    "sha256": "216514728f4afc4b41ed3f37fd3f543afcb96c4e92a3862a0dc4429a1ba5d20c"
  },
  "finding": {
    "path": "continuation/i64_tensor_power_v1/portable-functional-v1/complete-hosted-finding.json",
    "blob_sha": "3e83e2ffb2f7dd33d8ce5b4bdc44c60765f6b8e4",
    "bytes": 71794,
    "sha256": "bc5367bf467eed3f433f8ee1b40bf3fe651012a7518d674600ed8e824e61fb09"
  }
};
 const reviewRaw=await IO.read(spec.review),inputRaw=await IO.read(spec.input);
 for(const [raw,p] of [[reviewRaw,spec.review],[inputRaw,spec.input]]){
  const id=H.identity(raw);
  if(id.blob_sha!==p.blob_sha||id.bytes!==p.bytes||id.sha256!==p.sha256)throw Error("complete fixed portable pow review input");
 }
 const result=await Function(reviewRaw+";return reviewPortablePowerFunctional")()(IO,H,JSON.parse(inputRaw));
 function canonical(v){if(Array.isArray(v))return v.map(canonical);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])]));return v;}
 const actual=JSON.stringify(canonical(result),null,2)+"\n";
 const sealed=await IO.read(spec.finding),id=H.identity(actual);
 if(actual!==sealed||id.blob_sha!==spec.finding.blob_sha||id.bytes!==spec.finding.bytes||id.sha256!==spec.finding.sha256)throw Error("complete independent portable power finding differs");
 return {status:result.status,predicates:result.predicates,whole_file_count:result.whole_file_count,whole_file_bytes:result.whole_file_bytes,finding:spec.finding,result};
}
