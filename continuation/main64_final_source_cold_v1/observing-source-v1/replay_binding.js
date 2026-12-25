return async function replayFinalMBinding(IO,H) {
const fixed={
  "review": {
    "path": "continuation/main64_final_source_cold_v1/observing-source-v1/review_binding.js",
    "blob_sha": "c7cf9d11a996878fa858a2ab904df19382419588",
    "bytes": 15401,
    "sha256": "7969425ba11c1c9cf2aca773981a8480ff2223d036fa7e9d1b1f15307e06a0da"
  },
  "derivation": {
    "path": "continuation/main64_final_source_cold_v1/observing-source-v1/complete-binding-derivation.json",
    "blob_sha": "3a6907c2caa869a2ad7177675841b603d64717e4",
    "bytes": 558980,
    "sha256": "59109ec4c4cba25593b1d2ad486d9ec9bb934559bd1622fd27a9f67047acd528"
  },
  "finding": {
    "path": "continuation/main64_final_source_cold_v1/observing-source-v1/binding-findings.json",
    "blob_sha": "6037f5ce8c9dad14d922d8de6514c074d4bffd89",
    "bytes": 8660,
    "sha256": "db6437783f767b1385d7581905318ffdeb8dab62c1db026c84a1a3aa5429c9f2"
  }
};
function verify(raw,pin){const got=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])if(got[k]!==pin[k])throw Error("whole final M binding artifact identity");}
const code=await IO.read(fixed.review);verify(code,fixed.review);
const expected=await IO.read(fixed.finding);verify(expected,fixed.finding);
const result=await Function(code)()(IO,H,{derivation:fixed.derivation});
if(JSON.stringify(result,null,2)+"\n"!==expected)throw Error("whole final M binding finding differs");
return result;
};
