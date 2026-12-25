return async function replay4396ColdInterface(IO,H) {
  const reviewPin={"path":"continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/peer-production-interface-v1/review.js","blob_sha":"bf080aa139136a0a0c1260dc006cf43ed37fbd4e","bytes":34326,"sha256":"edf5970df9cac1b03c5d8604971eaa74b162f1cd55e5986f741da5ae1d7d2b3a"};
  const findingPin={"path":"continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/peer-production-interface-v1/findings.json","blob_sha":"ad1f68fced89223fa5bdba99dd013e0a13c19165","bytes":39127,"sha256":"edc7ee1dce291864aba5ca49bf19d07d4867c80bfa0c1b50cd9035bf1e736ec8"};
  function exact(raw,p){const a=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])if(a[k]!==p[k])throw new Error("Whole peer identity mismatch: "+p.path);}
  const reviewRaw=await IO.read(reviewPin);exact(reviewRaw,reviewPin);
  const result=await Function(reviewRaw)()(IO,H);
  const stored=await IO.read(findingPin);exact(stored,findingPin);
  const actual=JSON.stringify(result,null,2)+"\n";
  if(actual!==stored)throw new Error("4396 interface peer result differs from sealed findings");
  return result;
};
