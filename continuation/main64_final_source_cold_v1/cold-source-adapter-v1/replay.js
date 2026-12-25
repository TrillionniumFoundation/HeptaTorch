return async function replayBoundFinalQReview(IO,H) {
"use strict";
const PINS={
  "review": {
    "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/review_bound_input.js",
    "blob_sha": "90cc543213d26fc77107e923b2c08455d59582ff",
    "bytes": 32167,
    "sha256": "371e7254e806856537198453c2d4032344d57d392e0ffdfac91ec25106f79734"
  },
  "finding": {
    "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/complete-static-review.json",
    "blob_sha": "277dbce9654cf01f8ace24574b21f4195867f53b",
    "bytes": 370176,
    "sha256": "08b810bc291baba417c59ab4e102366d7cb4f833539e6c199c4f8999adf9f8c2"
  }
};
const names=["review","finding"],reads=await Promise.allSettled(names.map(n=>IO.read(PINS[n]))),bodies={};
for(let i=0;i<names.length;i++){const n=names[i],r=reads[i],p=PINS[n];
 if(r.status!=="fulfilled"||typeof r.value!=="string")throw Error("whole "+n+" read");
 const h=H.identity(r.value);if(["blob_sha","bytes","sha256"].some(k=>h[k]!==p[k]))throw Error("whole "+n+" identity");
 bodies[n]=r.value;
}
const value=await Function(bodies.review+";return reviewBoundFinalQ")()(IO,H);
if(JSON.stringify(value,null,2)+"\n"!==bodies.finding)throw Error("entire sealed Q review result differs");
return value;
};
