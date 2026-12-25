return async function(IO,H) {
"use strict";
const pins={
  "reviewer": {
    "path": "continuation/main64_normalization_affine_tail_component_v1/review_component.js",
    "blob_sha": "962f8b24230badf61878761337ff9ace7bbde183",
    "bytes": 10187,
    "sha256": "efe500b18b1d06a10742fbeba95369af460986cbc723c327f0d9555bf8457141"
  },
  "input": {
    "path": "continuation/main64_normalization_affine_tail_component_v1/input.json",
    "blob_sha": "6a4af26a6152b22997a0023f6eb67152b2a6845b",
    "bytes": 18966,
    "sha256": "39423447cd0b650b47d2cdd771f2336594a49df677da8f0cc072ef2bd76ce913"
  },
  "derivation": {
    "path": "continuation/main64_normalization_affine_tail_component_v1/complete-unit-derivation.json",
    "blob_sha": "95e30e9a502476d7e41e71bae020e3af7092da1d",
    "bytes": 146027,
    "sha256": "71f26ea84e1920038974b87968bd7a13a26ea780eba04fa3213be62d403dded8"
  },
  "finding": {
    "path": "continuation/main64_normalization_affine_tail_component_v1/component-findings.json",
    "blob_sha": "a866beab6450a157242c219b07ac99d2e69f46cc",
    "bytes": 23009,
    "sha256": "566d2192b889bfb3f52cbb371061e537e270a386854bc588dfa0c0e4a1b647a3"
  }
};
function verify(raw,p){const a=H.identity(raw);if(a.blob_sha!==p.blob_sha||a.bytes!==p.bytes||a.sha256!==p.sha256)throw Error('complete entry identity '+p.path);}
const raw=await IO.read(pins.reviewer);verify(raw,pins.reviewer);
const review=Function(raw+';return reviewAffineTailUnit')();
const result=await review(IO,H,pins.input,pins.derivation);
const sealed=await IO.read(pins.finding);verify(sealed,pins.finding);
if(JSON.stringify(result,null,2)+'\n'!==sealed)throw Error('complete affine finding differs');
return result;
};
