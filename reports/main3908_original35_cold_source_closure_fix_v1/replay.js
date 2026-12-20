async function replayOriginal35ColdSourceClosure(input, readRaw) {
  if(input.schema!=="heptatorch.original35.cold-source-closure.replay-input.v1")throw Error("fixed source replay input required");
  const records=[],cache=new Map();
  async function initial(pin){
    if(cache.has(pin.blob_sha))return cache.get(pin.blob_sha);
    const raw=await readRaw(pin.blob_sha);if(typeof raw!=="string")throw Error("entire immutable SOURCE text required");
    cache.set(pin.blob_sha,raw);records.push({blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});return raw;
  }
  const identityRaw=await initial(input.utilities.identity),utf8Raw=await initial(input.utilities.utf8),gitRaw=await initial(input.utilities.git),jsonRaw=await initial(input.utilities.lossless_json);
  const U=new Function(identityRaw)(),T=new Function(utf8Raw+";return createStrictUtf8();")(),G=new Function(gitRaw+";return createReceiptGitBlobIdentity;")()(T),J=new Function(jsonRaw)();
  function verify(raw,pin){const observed=U.identity(raw);if(observed.bytes!==pin.bytes||observed.sha256!==pin.sha256||G.gitBlob(T.encode(raw))!==pin.blob_sha)throw Error("whole immutable SOURCE pin mismatch "+pin.blob_sha);}
  for(const pin of Object.values(input.utilities))verify(cache.get(pin.blob_sha),pin);
  async function read(pin){const raw=await initial(pin);verify(raw,pin);return raw;}
  const fixed=JSON.parse(await read(input.fixed_input)),program=await read(input.reviewer);
  const allow=new Map(Object.values(fixed.sources).map(p=>[p.blob_sha,p]));
  const execute=new Function(program+";return reviewOriginal35ColdSourceClosure;")();
  const result=await execute(fixed,async sha=>{const pin=allow.get(sha);if(!pin)throw Error("unlisted SOURCE read");return read(pin);},U,T,G,J);
  const raw=JSON.stringify(result,null,2)+"\n",expected=await read(input.complete_expected_result);
  if(raw!==expected)throw Error("entire SOURCE replay output differs");
  return {schema:"heptatorch.original35.cold-source-closure.fresh-replay.v1",status:"PASS_COMPLETE_IMMUTABLE_SOURCE_REPLAY_ONLY",
    complete_result:result,result_identity:{blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)},
    complete_reads:records,read_count:records.length,read_bytes:records.reduce((a,r)=>a+r.bytes,0),
    checks:result.checks,entire_result_byte_equal:true,Python_executed:false,native_executed:false,
    Torch_executed:false,archive_decoded:false,job_log_API_called:false,refs_written:false};
}
