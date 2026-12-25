return async function replayFinalObservingDraft(IO,H) {
  const pins={
  "reviewer": {
    "path": "continuation/main64_final_source_cold_v1/observing-source-v1/draft-interface-v1/review_interface.js",
    "blob_sha": "4e898221ed3705d2473c2a98fd2e9b7172a7ab9c",
    "bytes": 15907,
    "sha256": "74e943bf1a6a617097e8fe8c6492227b113c231615b36b6d39e55759d54560db"
  },
  "finding": {
    "path": "continuation/main64_final_source_cold_v1/observing-source-v1/draft-interface-v1/interface-review.json",
    "blob_sha": "c5319c04246ef173a2b9038225d7ff1465f9f061",
    "bytes": 72503,
    "sha256": "481d5381090981af6f937d7b2166d06b5478df60b5e1fecd32fe6a1111afe75c"
  },
  "derivation": {
    "path": "continuation/main64_final_source_cold_v1/observing-source-v1/draft-interface-v1/interface-derivation.json",
    "blob_sha": "8af738f6c945e339bfa26d6574acc6a153c25cc7",
    "bytes": 75945,
    "sha256": "c76028360df1a4eca72650e79ef6ae77949193e5132a7f03e5003b766896e0d6"
  }
};
  function need(ok,label) { if(!ok) throw Error(label); }
  function verify(raw,pin) { const got=H.identity(raw); need(got.blob_sha===pin.blob_sha&&got.bytes===pin.bytes&&got.sha256===pin.sha256,"complete sealed entry input"); }
  const reviewRaw=await IO.read(pins.reviewer); verify(reviewRaw,pins.reviewer);
  const value=await Function(reviewRaw)()(IO,H,{derivation:pins.derivation});
  const sealed=await IO.read(pins.finding); verify(sealed,pins.finding);
  need(JSON.stringify(value,null,2)+"\n"===sealed,"whole limited draft finding exactly equals sealed original");
  return value;
};
