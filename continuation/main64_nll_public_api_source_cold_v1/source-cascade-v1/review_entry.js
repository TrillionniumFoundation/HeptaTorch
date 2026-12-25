return async function readNewNLLBatchBinding(IO,H){
  const reviewerPin = {"path":"continuation/main64_nll_public_api_source_cold_v1/source-cascade-v1/review_binding.js","blob_sha":"16c8be6aa5ab7e53fe415cf8d1bffde63a4b7013","bytes":19193,"sha256":"3cc0bcf557d13bec3dbc7c77b2cc927c198dbf72b02dac1ca5394cb7c3979259"};
  const inputPin = {"path":"continuation/main64_nll_public_api_source_cold_v1/source-cascade-v1/review-input.json","blob_sha":"fd4567764ae872f8cc94b3c899736931312821de","bytes":8387,"sha256":"00ff81270095bc7791cf1fd048bc9ccd155ac1a62eac48c951b5d7b9f8f79f9b"};
  function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
  function p3(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  const code=await IO.read(reviewerPin), raw=await IO.read(inputPin);
  if(!eq(H.identity(code),p3(reviewerPin))||!eq(H.identity(raw),p3(inputPin)))throw Error("complete new finite Batch reviewer/input");
  const review=Function(code+";return reviewNLLBatchBinding;")();
  return review(IO,H,JSON.parse(raw));
};
