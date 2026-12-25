return async function replayObjectInput(IO,H) {
 const fixed={
  "review": {
    "path": "continuation/main64_final_source_cold_v1/original-object-domain-v1/review_input.js",
    "blob_sha": "b99605e7615135556617ef8a0cf1777ed6d94941",
    "bytes": 16808,
    "sha256": "a20491831d305b22e84874b291f5a1a32b907b1fb7b8477cedb60e5a7bb1b730"
  },
  "derivation": {
    "path": "continuation/main64_final_source_cold_v1/original-object-domain-v1/complete-input-derivation.json",
    "blob_sha": "e309d2610a645cee3d46d74aeab1d1032b6ef5cc",
    "bytes": 114695,
    "sha256": "2e9d6277507f5b573cbfb683faff65b61e11f249cb095cfb9019b4292b1a2d40"
  },
  "finding": {
    "path": "continuation/main64_final_source_cold_v1/original-object-domain-v1/input-binding-findings.json",
    "blob_sha": "2073eff0b822778c6d7a02d614168b972d249f58",
    "bytes": 69262,
    "sha256": "c077cecc7d8a0c948e03de4f236023cc038a110e60410ad1ed4911827fc3bee3"
  }
};
 function verify(raw,pin){const got=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])if(got[k]!==pin[k])throw Error("complete object-binding artifact identity");}
 const raw=await IO.read(fixed.review);verify(raw,fixed.review);
 const sealed=await IO.read(fixed.finding);verify(sealed,fixed.finding);
 const result=await Function(raw)()(IO,H,{derivation:fixed.derivation});
 if(JSON.stringify(result,null,2)+"\n"!==sealed)throw Error("complete object input binding finding differs");
 return result;
};
