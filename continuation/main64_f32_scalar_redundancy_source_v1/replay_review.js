"use strict";
return async function replayScalarRedundancy(IO,H) {
 const pins={"program":{"path":"continuation/main64_f32_scalar_redundancy_source_v1/review_source.js","blob_sha":"16d6ca50a13b6fa0d4c68a7dd2b83d26efdcfd7c","bytes":20479,"sha256":"d6e2181bff4178ce16c445be6e73efd0e36e07fe1f0b298f8810746597b20c4a"},"input":{"path":"continuation/main64_f32_scalar_redundancy_source_v1/input.json","blob_sha":"9e2e3e5ad2c77998eaf470c923076a74cd79c70b","bytes":22186,"sha256":"e3cedc7181a0299c66ec30f392edc5b50793bea9084586c5654a0078401e204a"},"expected":{"path":"continuation/main64_f32_scalar_redundancy_source_v1/findings.json","blob_sha":"dc229c4ca8506f713b0534fb55b05c1816bca22c","bytes":318103,"sha256":"0f7972938d99ff52fda869b00446238b4ea98f476ad0fcb1b0d5b52b95d808ef"}};
 const names=["program","input","expected"],responses=await Promise.allSettled(names.map(n=>IO.read(pins[n]))),raw={};
 for(let i=0;i<names.length;i++){const r=responses[i],n=names[i];if(r.status!=="fulfilled")throw r.reason;
  const got=H.identity(r.value);if(!["blob_sha","bytes","sha256"].every(k=>got[k]===pins[n][k]))throw Error("whole dependency "+n);raw[n]=r.value;}
 const result=await Function(raw.program)()(IO,H,JSON.parse(raw.input));
 if(JSON.stringify(result,null,2)+"\n"!==raw.expected)throw Error("complete nine-function SOURCE finding differs");
 return result;
};
