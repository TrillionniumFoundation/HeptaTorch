async function replayOriginal35ExecutionSource(ready,readBlobRawString) {
  "use strict";
  if(!ready||ready.schema!=="heptatorch.main3908.original35.execution-source-ready.v1"||
     typeof readBlobRawString!=="function")throw Error("fixed original35 source Ready and raw reader required");
  const cache=new Map(),reads=[];
  async function initial(pin){
    if(cache.has(pin.blob_sha))return cache.get(pin.blob_sha);
    const raw=await readBlobRawString(pin.blob_sha);
    if(typeof raw!=="string")throw Error("complete raw string required: "+pin.blob_sha);
    cache.set(pin.blob_sha,raw);reads.push({blob_sha:pin.blob_sha,declared_bytes:pin.bytes});
    return raw;
  }
  const identityRaw=await initial(ready.identity_factory),utf8Raw=await initial(ready.strict_utf8),
    gitRaw=await initial(ready.git_identity_factory);
  const U=new Function(identityRaw)(),UTF8=new Function(utf8Raw+"\nreturn createStrictUtf8;")()(),
    G=new Function("return ("+gitRaw+");")()(UTF8),git=raw=>G.gitBlob(UTF8.encode(raw));
  function check(raw,pin){
    const actual=U.identity(raw);
    if(actual.bytes!==pin.bytes||actual.sha256!==pin.sha256||git(raw)!==pin.blob_sha)
      throw Error("complete bytes/SHA256/Git mismatch: "+pin.blob_sha);
  }
  for(const [raw,pin]of [[identityRaw,ready.identity_factory],[utf8Raw,ready.strict_utf8],[gitRaw,ready.git_identity_factory]])check(raw,pin);
  async function read(pin){const raw=await initial(pin);check(raw,pin);return raw;}
  const input=JSON.parse(await read(ready.complete_review_input)),reviewer=await read(ready.complete_reviewer),
    expectedRaw=await read(ready.complete_expected_result);
  const originals={};
  for(const [role,pin]of Object.entries(input.roles))originals[role]=await read(pin);
  const review=new Function(reviewer+"\nreturn reviewOriginal35ExecutionSource;")();
  const result=review(input,originals,U,git),raw=JSON.stringify(result,null,2)+"\n";
  if(result.status!=="PASS_COMPLETE_DISABLED_EXECUTION_SOURCE_INTERFACES_ONLY"||result.failed_checks!==0)
    throw Error("complete source review did not pass: "+JSON.stringify(result.error));
  if(raw!==expectedRaw)throw Error("entire source-review result is not byte-identical");
  for(const pin of ready.complete_reader_failure_history)await read(pin);
  for(const pin of ready.complete_reader_source_corrections){
    const row=JSON.parse(await read(pin));let text=row.complete_before;
    for(const e of row.complete_edits){
      if(text.slice(e.character_offset,e.character_offset+e.before.length)!==e.before||
        U.identity(text).sha256!==e.complete_input.sha256)throw Error("reviewer correction original span");
      text=text.slice(0,e.character_offset)+e.after+text.slice(e.character_offset+e.before.length);
      if(U.identity(text).sha256!==e.complete_output.sha256)throw Error("reviewer correction whole forward");
    }
    if(text!==row.complete_after)throw Error("reviewer correction complete result");
    for(const e of row.complete_edits.slice().reverse()){
      if(text.slice(e.character_offset,e.character_offset+e.after.length)!==e.after)throw Error("reviewer correction inverse span");
      text=text.slice(0,e.character_offset)+e.before+text.slice(e.character_offset+e.after.length);
    }
    if(text!==row.complete_before)throw Error("reviewer correction whole inverse");
  }
  return {schema:"heptatorch.main3908.original35.execution-source-replay.v1",
    status:"PASS_COMPLETE_DISABLED_EXECUTION_SOURCE_REPLAY_ONLY",
    complete_review_identity:U.identity(raw),complete_review_git_blob:git(raw),
    complete_result:result,unique_whole_blobs_read:reads.length,
    complete_read_identities:reads.map(row=>({blob_sha:row.blob_sha,...U.identity(cache.get(row.blob_sha))})),
    result_byte_equal:true,source_only:true,Python_executed:false,native_executed:false,
    Torch_executed:false,archive_decoded:false,workflow_dispatched:false,refs_changed:false};
}
