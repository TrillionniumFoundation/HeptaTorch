async function replay(IO,H) {
  const REVIEW={"path":"continuation/main64_source_batch_aggregate_parse_reuse_v1/review_source.js","blob_sha":"de27e8b2254044f1e25c229d38f11359bda8f760","bytes":15462,"sha256":"5a0fbe924d80c367ffe5bf02586b94d758473f5b633fee44997afdeba991a59e"};
  const FINDING={"path":"continuation/main64_source_batch_aggregate_parse_reuse_v1/findings.json","blob_sha":"af6c1508de86ccf616937a7e47ee13f1789d0200","bytes":6593,"sha256":"0172c2b007d90e1be648dd5fcd2115db86e452b90ab4308a36ac770d1a8a2119"};
  async function whole(p) {
    const raw=await IO.read(p),fact=H.identity(raw);
    for(const key of ["blob_sha","bytes","sha256"])
      if(fact[key]!==p[key])throw Error("complete independent review input differs: "+p.path+" "+key);
    return raw;
  }
  const reviewer=await whole(REVIEW);
  const expected=await whole(FINDING);
  const result=await Function("return ("+reviewer+"\n)")()(IO,H);
  if(JSON.stringify(result,null,2)+"\n"!==expected)
    throw Error("complete aggregate parse SOURCE finding differs");
  return result;
}
