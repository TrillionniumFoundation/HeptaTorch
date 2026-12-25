async function runOperatorProfileReview(IO,H) {
  const program={"path":"continuation/current_operator_profile_v1/review.js","blob_sha":"1136aa5324bd5c8bc0cdd2c7d50c730c78eb4a19","bytes":19162,"sha256":"6740eaa5d62399f031f7df348b1f6ceb8042a19a512ee6279446b713b6f220ad"};
  const input={"path":"continuation/current_operator_profile_v1/review-input.json","blob_sha":"ce43d52eb0cbe66ec2f42f40dc89aa36fedcc087","bytes":1955,"sha256":"61e839069f83f98bae4ca4b877bc309c79a2293817c5852edb5fb28dcea43e0b"};
  const expected={"path":"continuation/current_operator_profile_v1/hosted-complete-finding.json","blob_sha":"a5b6b0169e786cb7afa80d44b85eacfa709fc8fb","bytes":70501,"sha256":"560d460b220ff2a19b4e7e40b1585a8c72e57e5be05d31d6f3f87a2e50e2a1bf"};
  const only=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const raw=await IO.read(program),data=await IO.read(input);
  if(!same(H.identity(raw),only(program))||!same(H.identity(data),only(input)))throw Error("complete review program/input identity");
  const actual=await Function(raw+";return reviewOperatorProfile;")()(IO,H,JSON.parse(data));
  const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
  const bytes=JSON.stringify(canonical(actual),null,2)+"\n";
  const sealed=await IO.read(expected);
  if(bytes!==sealed||!same(H.identity(bytes),only(expected)))throw Error("complete replay finding differs from sealed original");
  return actual;
}
