async function runInstalledHeavisideWorkflowReview(IO,H) {
  const program={"path":"continuation/public_heaviside_i64_v1/functional-workflow-v1/review.js","blob_sha":"501e53831c83c73f8bdccd0eddb265470ecc6a46","bytes":18065,"sha256":"84d8670b7e267c411fc5efdb53d2f8e8e1662880d6489df4578066a8a33a4578"};
  const input={"path":"continuation/public_heaviside_i64_v1/functional-workflow-v1/review-input.json","blob_sha":"6791aeca1d7e63e46f982af640cbdc9b32f3fc1c","bytes":1522,"sha256":"8ba3ae15da257ae717b021d8a38d1290a42b62d1e5a76ff8e4ae026e6c3b42eb"};
  const sealed={"path":"continuation/public_heaviside_i64_v1/functional-workflow-v1/hosted-complete-finding.json","blob_sha":"4b2477a0429ad2e0e89e2d8919e06fa335471cd1","bytes":41247,"sha256":"82fd7a8d97ea5916e9f0d16827dbc12cec1d6997fcfa370aa4abe47b1736d628"};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const wanted=p=>Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,p[k]]));
  const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?
    Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
  async function whole(p) {
    const raw=await IO.read(p);
    if(!same(canonical(H.identity(raw)),canonical(wanted(p))))throw Error("whole review input "+p.path);
    return raw;
  }
  const source=await whole(program),declared=JSON.parse(await whole(input));
  const value=await Function(source+"\nreturn reviewInstalledHeavisideWorkflow;")()(IO,H,declared);
  const raw=JSON.stringify(canonical(value),null,2)+"\n";
  if(raw!==await whole(sealed))throw Error("entire independent workflow finding differs");
  return value;
}
