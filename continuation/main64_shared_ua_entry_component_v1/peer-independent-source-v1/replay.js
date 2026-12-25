return async function replayIndependentSharedEntryPeer(IO,H) {
"use strict";
const reviewPin={
  "path": "continuation/main64_shared_ua_entry_component_v1/peer-independent-source-v1/review.js",
  "blob_sha": "0b244d5162ca6567fdb3dae99859e2eaa4fb38e7",
  "bytes": 30456,
  "sha256": "81c438959204e2896dc5b8843c97f4edc059aab587f9d454f3ef22ccd805fd88"
};
const findingPin={
  "path": "continuation/main64_shared_ua_entry_component_v1/peer-independent-source-v1/findings.json",
  "blob_sha": "6b5aa1f73be80a3316a86fa6d266ba7876418d01",
  "bytes": 89251,
  "sha256": "81c5d6db8a00bec100555543a257ee14ac9bc9f2fc9460e42820c2a738c5ea63"
};
const fixed=async pin=>{const raw=await IO.read(pin);const got=H.identity(raw);if(got.blob_sha!==pin.blob_sha||got.bytes!==pin.bytes||got.sha256!==pin.sha256)throw Error("whole peer input identity mismatch");return raw;};
const reviewRaw=await fixed(reviewPin);
const expectedRaw=await fixed(findingPin);
const actual=await Function(reviewRaw)()(IO,H);
const actualRaw=JSON.stringify(actual,null,2)+"\n";
if(actualRaw!==expectedRaw)throw Error("complete independent shared-entry peer finding differs");
return actual;
};
