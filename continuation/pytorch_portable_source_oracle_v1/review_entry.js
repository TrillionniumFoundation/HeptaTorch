async function runPortableSourceOracleReview(IO,H){
  const REVIEW={"path":"continuation/pytorch_portable_source_oracle_v1/review.js","blob_sha":"53f5929d626692f408e263b54e12de849ff6adde","bytes":15913,"sha256":"6687c57032cf62ee7c3cf16158a654448e789448dc241d59183b1e25d456e782"};
  const INPUT={"path":"continuation/pytorch_portable_source_oracle_v1/review-input.json","blob_sha":"42191121a13fbb1f92e7af29d05b9a7f0ed1aa7e","bytes":870,"sha256":"47ee608657f24741b78410911e958fbc34e2a1f1197eb947b7b873b8df50edb9"};
  const FINDING={"path":"continuation/pytorch_portable_source_oracle_v1/complete-review.json","blob_sha":"d9bf94cac8b6ea8dbe35776d9b307c36ed1f2b37","bytes":67812,"sha256":"0a029131c536b240ef7d15a3bc66eb7378ff0a4aef296b786de5c80a399283ef"};
  const canonical=value=>Array.isArray(value)?value.map(canonical):value&&typeof value==="object"?Object.fromEntries(Object.keys(value).sort().map(key=>[key,canonical(value[key])])):value;
  const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  const three=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const raw=await IO.read(REVIEW),inputRaw=await IO.read(INPUT),expected=await IO.read(FINDING);
  if(!same(H.identity(raw),three(REVIEW))||!same(H.identity(inputRaw),three(INPUT))||!same(H.identity(expected),three(FINDING)))throw Error("complete fixed portable review inputs");
  const input=JSON.parse(inputRaw);
  if(!same(input.review,REVIEW))throw Error("exact review source pin");
  const result=await Function(raw+";return reviewPortableSourceOracle")()(IO,H,input);
  const actual=JSON.stringify(canonical(result),null,2)+"\n";
  if(actual!==expected||!same(H.identity(actual),three(FINDING)))throw Error("complete independent portable source finding differs");
  return result;
}
