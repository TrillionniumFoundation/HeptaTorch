return async function replayBoundFinalOuterReview(IO,H) {
"use strict";
const PINS={
  "review": {
    "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/review_bound_input.js",
    "blob_sha": "d0dbb612599e07ed5aa6c5dc17e0a9dded90a602",
    "bytes": 36571,
    "sha256": "bf8704859cc96d1330a8130913a2bc4f4c92345671c481f978135c829e9bc96d"
  },
  "finding": {
    "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/complete-static-review.json",
    "blob_sha": "599a5e83aa5b3e4744be1955db7cb0b40dd01e5c",
    "bytes": 703522,
    "sha256": "02a0ec3e5e6c39640c07a901304ed7aa7c0651526afb80d2c8298a717f9d048a"
  }
};
const names=["review","finding"],reads=await Promise.allSettled(names.map(n=>IO.read(PINS[n]))),bodies={};
for(let i=0;i<names.length;i++){const n=names[i],r=reads[i],p=PINS[n];
 if(r.status!=="fulfilled"||typeof r.value!=="string")throw Error("whole "+n+" read");
 const h=H.identity(r.value);if(["blob_sha","bytes","sha256"].some(k=>h[k]!==p[k]))throw Error("whole "+n+" identity");
 bodies[n]=r.value;
}
const value=await Function(bodies.review+";return reviewBoundFinalMain64Outer")()(IO,H);
if(JSON.stringify(value,null,2)+"\n"!==bodies.finding)throw Error("entire sealed outer review result differs");
return value;
};
