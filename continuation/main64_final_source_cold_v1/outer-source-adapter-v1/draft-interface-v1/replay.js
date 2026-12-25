return async function replayFinalOuterUnboundReview(IO,H) {
"use strict";
const PINS={
  "review": {
    "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/draft-interface-v1/review_unbound_outer.js",
    "blob_sha": "a82a682acf9f54badbd2657908ccd622de053e01",
    "bytes": 29476,
    "sha256": "53f94c38f102d7a00d8a17fde1e4b3c5b450b0b03bd261201a6152377935a2b3"
  },
  "finding": {
    "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/draft-interface-v1/complete-static-review.json",
    "blob_sha": "3d248adeeed89c34569bce197cd0d8f7e4ad3652",
    "bytes": 23161,
    "sha256": "a04bebfa5fd55508cbdbf7e0d06582ff281cff15e5a5250555cb46918afe95f0"
  }
};
const keys=["review","finding"],results=await Promise.allSettled(keys.map(key=>IO.read(PINS[key]))),bodies={};
for(let i=0;i<keys.length;i++){
 const key=keys[i],result=results[i],pin=PINS[key];
 if(result.status!=="fulfilled"||typeof result.value!=="string")throw Error("complete "+key+" read");
 const actual=H.identity(result.value);
 if(["blob_sha","bytes","sha256"].some(name=>actual[name]!==pin[name]))throw Error("complete "+key+" identity");
 bodies[key]=result.value;
}
const value=await Function(bodies.review+";return reviewFinalOuterDraft")()(IO,H);
if(JSON.stringify(value,null,2)+"\n"!==bodies.finding)throw Error("entire deterministic review result differs");
return value;
};
