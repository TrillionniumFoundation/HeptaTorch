return async function runMain4393TwoColdReview(IO,H) {
  const REVIEW = {"path":"continuation/main_f32_current86_source_union_v1/cold-workflow-v1/review-complete-workflow.js","blob_sha":"44aed434c75cceae62313ab14e22510df06a0d36","bytes":22043,"sha256":"db76b76083f4be41c34cf9c89951c991da25e4b827dc63051eac20e460de09ba"};
  const FINDING = {"path":"continuation/main_f32_current86_source_union_v1/cold-workflow-v1/complete-hosted-review.json","blob_sha":"527e066e80c2b7f3a933e19065d60e0a43dfa27a","bytes":343265,"sha256":"aea5d6824706ca8b713144ed4ba5de3c8e5360e92539d21c4ba6660fd02cc3de"};
  function identity(raw,pin) { const a=H.identity(raw); if(a.blob_sha!==pin.blob_sha||a.bytes!==pin.bytes||a.sha256!==pin.sha256) throw Error("whole fixed review identity: "+pin.path); }
  function sorted(value) { if(Array.isArray(value))return value.map(sorted); if(value&&typeof value==="object")return Object.fromEntries(Object.keys(value).sort().map(key=>[key,sorted(value[key])])); return value; }
  const resultRaw=await IO.read(REVIEW),raw=typeof resultRaw==="string"?resultRaw:resultRaw.raw;
  identity(raw,REVIEW);
  const result=await Function("return "+raw)()(IO,H);
  const expectedRaw=await IO.read(FINDING),expected=typeof expectedRaw==="string"?expectedRaw:expectedRaw.raw;
  identity(expected,FINDING);
  if(JSON.stringify(sorted(result),null,2)+"\n"!==expected)throw Error("whole main4393 static finding differs");
  return result;
}
