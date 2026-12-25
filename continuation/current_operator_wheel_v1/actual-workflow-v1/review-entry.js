async function runOperatorWheelWorkflowReview(IO,H) {
  const program={"path":"continuation/current_operator_wheel_v1/actual-workflow-v1/review.js","blob_sha":"f4c2a4e7c41f40680a575172e2974aa4b4ed7642","bytes":20231,"sha256":"a311b5fe2d630047f337fd29a904b95a635c23b65f6c3182bf25335819c143cf"};
  const input={"path":"continuation/current_operator_wheel_v1/actual-workflow-v1/review-input.json","blob_sha":"da4f2e717865726856556e2eb3bc98689c756608","bytes":1472,"sha256":"f6e45dbe6c4e95941b096f5e7cd489b4f23f2c88cd563403b9128f8e3f709d6a"};
  const sealed={"path":"continuation/current_operator_wheel_v1/actual-workflow-v1/hosted-complete-finding.json","blob_sha":"fa2b7f9f564e711adb50d9a6dd5095dcc72114b8","bytes":83368,"sha256":"41deeb96a3c2713e2843ae724b12aa353f8949b3e4095d308233ef1366a46909"};
  const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?
    Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
  const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  async function whole(p) {
    const raw=await IO.read(p);
    const wanted=Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,p[k]]));
    if(!same(H.identity(raw),wanted))throw Error("whole exact review input "+p.path);
    return raw;
  }
  const source=await whole(program),RI=JSON.parse(await whole(input));
  const result=await Function(source+"\nreturn reviewOperatorWheelWorkflow;")()(IO,H,RI);
  const raw=JSON.stringify(canonical(result),null,2)+"\n";
  if(raw!==await whole(sealed))throw Error("complete independent wheel workflow finding differs");
  return result;
}
