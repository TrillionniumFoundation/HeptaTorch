return async function runInactiveObserverOuterReview(IO,H) {
"use strict";
const program={"path":"continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/review-outer-source.js","blob_sha":"5a754383f836191aace4ee65008efa971736bd20","bytes":19410,"sha256":"636a8d10c0e42cda656600bbac65e938f1568c6df54519586ba8fd153d866393"};
const input={"path":"continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/review-input.json","blob_sha":"6977c9e8c18f8293dadbf052a0cdfde031906bdd","bytes":9562,"sha256":"1eaacfe92a91358a01b41d7d5c74aef91f8eb9de58572be84b403cfebba029bf"};
const sealed={"path":"continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/complete-hosted-source-review.json","blob_sha":"e0206a77fe07fa45c9c89d212ac56d3bf9b70a68","bytes":332296,"sha256":"e0fa9adaef083c5c9b51820c84047edc249e2478f695d52cfe44806986c0fb52"};
function check(pin,raw) { const actual=H.identity(raw); for(const key of ["blob_sha","bytes","sha256"])if(actual[key]!==pin[key])throw Error("complete fixed entry identity "+key); }
const code=await IO.read(program);check(program,code);
const result=await Function(code+";return reviewInactiveObserverOuter")()(IO,H,input);
const original=await IO.read(sealed);check(sealed,original);
if(JSON.stringify(result,null,2)+"\n"!==original)throw Error("complete inactive outer sealed source finding differs");
return result;
};
