"use strict";
return async function reviewFixedMain4400StaticBinding(IO,H) {
  const REVIEW = {"path":"continuation/actual_main4400_cfg_reuse_source_cold_readback_v1/review_bound_interface.js","blob_sha":"989df3a894317197c8f60496c5725a5ce71efbee","bytes":12631,"sha256":"797d5f3d5661941638f0acc6540f5dec68fab998fda10d4c7d84961fad86c5d8"};
  const EXPECTED = {"path":"continuation/actual_main4400_cfg_reuse_source_cold_readback_v1/static-binding-review.json","blob_sha":"f76e4a9ab17d0d139dd98b9b3cc82aae8428010a","bytes":8863,"sha256":"56f90f1ebc1f7c0cd09c0bc0e669175f3e1161e239cde726be933334bd244bb7"};
  function requireValue(ok,message) {
    if(!ok) throw Error("fixed-main4400-static-entry: "+message);
  }
  async function whole(pin) {
    const raw=await IO.read(pin);
    const identity=H.identity(raw);
    requireValue(typeof raw==="string" &&
      identity.blob_sha===pin.blob_sha &&
      identity.bytes===pin.bytes &&
      identity.sha256===pin.sha256,"complete static source identity");
    return raw;
  }
  const reviewRaw=await whole(REVIEW);
  const expectedRaw=await whole(EXPECTED);
  // This reviewer only reads fixed source and metadata and syntax-compiles code.
  // It never invokes the actual reader, actual entry or any capture decoder.
  const finding=await Function(reviewRaw)()(IO,H);
  const findingRaw=JSON.stringify(finding,null,2)+"\n";
  requireValue(findingRaw===expectedRaw,"complete sealed static finding equality");
  requireValue(finding.actual_reader_invocations===0 &&
    finding.actual_entry_invocations===0 && finding.capture===null,
    "actual evidence remains unconsumed");
  return finding;
}
