return async function replayInstalledGzipEvidence(IO,H){
 "use strict";
 const FIXED={
  "input": {
    "path": "continuation/actual_installed_gzip_readback_v1/five-reader-three-case-review-v1/input.json",
    "blob_sha": "6c010cc7db26fa04480006f0c2167499cee6b488",
    "bytes": 7334,
    "sha256": "040004606dfc6b78ccd734f360efcad99806a7d72a95cc0d3fb28aa4b0c25982"
  },
  "review": {
    "path": "continuation/actual_installed_gzip_readback_v1/five-reader-three-case-review-v1/review.js",
    "blob_sha": "b89383aa2cfc1cc4750e13c84ac74e9c854a8c94",
    "bytes": 44301,
    "sha256": "8b018eff0d7d4c86b5dfb46ddfb321fbb1214f0305a0035467e37c37916a5d80"
  },
  "finding": {
    "path": "continuation/actual_installed_gzip_readback_v1/five-reader-three-case-review-v1/findings.json",
    "blob_sha": "b5a9e460b21682d72052efc511da02e4f07d9d52",
    "bytes": 260204,
    "sha256": "7fb85ce9a5cc81f41a1f679f5c15aee2700172ded1cbcf83d960a7cf25245dbf"
  }
};
 async function whole(pin){
  if(!pin||!Number.isSafeInteger(pin.bytes)||pin.bytes<0||pin.bytes>(1<<20))throw Error("only declared small immutable original blob reads");
  const raw=await IO.read(pin),got=H.identity(raw);
  if(["blob_sha","bytes","sha256"].some(key=>got[key]!==pin[key]))throw Error("whole input identity "+pin.path);
  return raw;
 }
 const input=JSON.parse(await whole(FIXED.input));
 const initial=[input.capture,input.transport,input.console_decoder,input.gzip_reader,input.strict_json,input.workflow_input,input.original_workflow_input,input.profile_input,input.terminal_manifest,...input.sources];
 const originals=new Map(initial.map(pin=>[pin.path,pin])),raws={};
 const results=await Promise.allSettled([...originals.values()].map(async pin=>({pin,raw:await whole(pin)})));
 for(const item of results){if(item.status!=="fulfilled")throw item.reason;raws[item.value.pin.path]=item.value.raw;}
 const capture=JSON.parse(raws[input.capture.path]);
 const parts=await Promise.allSettled(capture.terminal.parts.map(async row=>({pin:row.pin,raw:await whole(row.pin)})));
 for(const item of parts){if(item.status!=="fulfilled")throw item.reason;raws[item.value.pin.path]=item.value.raw;}
 const terminal=capture.terminal.parts.map(row=>raws[row.pin.path]).join("");
 const gzipReader=Function("return "+raws[input.gzip_reader.path])()(H);
 const decode=Function(raws[input.console_decoder.path]+";return decoderFactory")()(H,gzipReader);
 const decoded=decode.decode(terminal,"OWNED_LEAF");
 const alias=decoded.rows.find(row=>row.role==="common-readback-alias");
 const compressed=decoded.binary.find(row=>row.role==="common-profile-readback-gzip");
 if(!alias||!compressed)throw Error("both complete common carriers required");
 // This is the current successful job's common, never the old failed job.
 // One expansion is sufficient for the five byte-identical original readbacks.
 const common=gzipReader.verifyCommonReadback(alias.raw,compressed.base64);
 const review=Function("return "+await whole(FIXED.review))()(H);
 const result=review({input,raws,terminal,decoded,common});
 const raw=JSON.stringify(result,null,2)+"\n";
 if(raw!==await whole(FIXED.finding))throw Error("full replay result differs from sealed observation");
 return result;
};
