"use strict";
return async function newNllPublicApiRootReadbackEntry(IO,H,onProgress) {
 const PROGRAM={"path":"continuation/main64_nll_public_api_source_v1/root-review-v1/review_source.js","blob_sha":"3eb8917b1ca5cb6a3c00a6f57e46412930853cc3","bytes":12077,"sha256":"26940aabc94bfb8033457c10b9a83b15fe89befd96a640251707a63e9c375e7c"},INPUT={"path":"continuation/main64_nll_public_api_source_v1/root-review-v1/input.json","blob_sha":"f3c49e9374681aee771a9ae04ebac04f4284e923","bytes":2713,"sha256":"e3597359ef6e21a89c6325408487b2cac53b99bcb93e93f32120549e84ae803b"};
 const raw=await IO.read(PROGRAM),fact=H.identity(raw);
 if(fact.blob_sha!==PROGRAM.blob_sha||fact.bytes!==PROGRAM.bytes||fact.sha256!==PROGRAM.sha256)throw Error("complete new root reviewer identity");
 const review=Function(raw+";return createNllPublicApiRootSourceReadback;")()();
 return await review(IO,H,INPUT,onProgress);
};
