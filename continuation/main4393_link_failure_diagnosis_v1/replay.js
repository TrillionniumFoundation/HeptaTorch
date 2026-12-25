return async function replayMain4393LinkFailure(IO,H) {
 const review={"path":"continuation/main4393_link_failure_diagnosis_v1/review.js","blob_sha":"e5c1be75580263f18626f3a693f80cb763dd1ed4","bytes":29423,"sha256":"e257bc7c352488142f3b8c2ec31f86c0dc8cd5aa378bd4e2a054b0289c9eec62"};
 const sealed={"path":"continuation/main4393_link_failure_diagnosis_v1/findings.json","blob_sha":"e5d4474df55328760e9210e05980582f00acd834","bytes":171472,"sha256":"666732ff5c7502bf36a655845ceff1784cb99f015cda248043216ab8447d228d"};
 const whole=async p=>{
  const v=await IO.read(p),raw=typeof v==="string"?v:v.raw;
  const id=H.identity(raw);
  if(id.blob_sha!==p.blob_sha||id.bytes!==p.bytes||id.sha256!==p.sha256)throw Error("complete original diagnosis input identity");
  return raw;
 };
 const raw=await whole(review),expected=await whole(sealed);
 const observed=await Function(raw)()(IO,H);
 if(JSON.stringify(observed,null,2)+"\n"!==expected)throw Error("complete diagnosis sealed finding differs");
 return observed;
};
