return async function(IO,H){
"use strict";
const r={"path":"continuation/main_f32_current86_conv_pair_v1/peer-production-interface-v1/review.js","blob_sha":"701ce0630d3cffc07afdca2d7db18ebb79e11a87","bytes":22828,"sha256":"ab93acb5865a290da54368b33cae7b4c28aee71be7a19239b4ae8fe4470b750a"},f={"path":"continuation/main_f32_current86_conv_pair_v1/peer-production-interface-v1/findings.json","blob_sha":"16c55f53a8a48c6f9b5b0fe90eb2e18e0240b517","bytes":27890,"sha256":"28f2f7f0e65c45fe02d27e7b86e4b74cd96774a3344de73b1502cf68768c9d9e"};
const same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
const source=await IO.read(r);if(!same(H.identity(source),r))throw Error("whole Conv peer program");
const expected=await IO.read(f);if(!same(H.identity(expected),f))throw Error("whole Conv peer finding");
const value=await Function(source)()(IO,H);if(JSON.stringify(value,null,2)+"\n"!==expected)throw Error("complete Conv interface replay differs");
return value;
};
