return async function replayActualOuterPeer(IO,H) {
"use strict";
const REVIEW={"path":"continuation/main64_final_source_cold_v1/outer-source-adapter-v1/peer-held-actual-outer-review.js","blob_sha":"29521332aa33ede96167719c22e5729f43556158","bytes":36151,"sha256":"81dccca044de15e13e918ac13904380fe335b6da8e81cb5937fc3dcbfd259f38"};
const FINDING={"path":"continuation/main64_final_source_cold_v1/outer-source-adapter-v1/peer-held-actual-outer-review.json","blob_sha":"0392802b211575bfdee0a62221ea3edbdcefceb9","bytes":41577,"sha256":"d6b17bc2c5a481bee362f0f4af0c59e2231939a7eb973b9d5a9982d6f06f98bc"};
function exact(raw,pin){const id=H.identity(raw);if(id.blob_sha!==pin.blob_sha||id.bytes!==pin.bytes||id.sha256!==pin.sha256)throw new Error("Complete fixed peer source identity");}
const reviewRaw=await IO.read(REVIEW);exact(reviewRaw,REVIEW);
const result=await Function(reviewRaw)()(IO,H);
const actual=JSON.stringify(result,null,2)+"\n";
const expected=await IO.read(FINDING);exact(expected,FINDING);
if(actual!==expected)throw new Error("Entire actual outer peer finding differs");
return result;
}
