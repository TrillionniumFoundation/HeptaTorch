async function replayOriginal35ContinuationSource(packet,readBlobRawString) {
  "use strict";
  const need=(ok,label)=>{if(!ok)throw Error("original35 continuation fresh SOURCE replay: "+label);};
  need(packet&&packet.schema==="heptatorch.main3908.original35.continuation-source-replay-input.v1"&&
    packet.original402_qualification===null&&typeof readBlobRawString==="function",
    "fixed SOURCE input without a fabricated actual qualification");
  const cache=new Map(),rows=[];
  async function bootstrap(pin,role){
    need(pin&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&
      pin.bytes>=0&&pin.bytes<=1048576&&/^[0-9a-f]{64}$/.test(pin.sha256),"whole bounded source pin "+role);
    if(cache.has(pin.blob_sha))return cache.get(pin.blob_sha);
    const raw=await readBlobRawString(pin.blob_sha);need(typeof raw==="string","whole raw source "+role);
    cache.set(pin.blob_sha,raw);rows.push({role,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});return raw;
  }
  const u=packet.utilities;
  const ir=await bootstrap(u.identity,"identity utility"),tr=await bootstrap(u.utf8,"strict UTF8"),
    gr=await bootstrap(u.git_identity,"Git blob identity"),jr=await bootstrap(u.exact_json,"lossless JSON");
  const U=new Function(ir)(),T=new Function(tr+"\nreturn createStrictUtf8;")()(),
    G=new Function("return ("+gr+");")()(T),J=new Function(jr)(),git=raw=>G.gitBlob(T.encode(raw));
  function equal(a,b){
    if(a===b)return true;
    if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>equal(v,b[i]));
    if(!a||!b||typeof a!=="object"||typeof b!=="object")return false;
    const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
    return equal(ak,bk)&&ak.every(k=>equal(a[k],b[k]));
  }
  function verify(raw,pin,role){
    need(equal({blob_sha:git(raw),...U.identity(raw)},
      {blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}),"entire bytes/SHA/Git "+role);
  }
  for(const [raw,pin,role]of [[ir,u.identity,"identity"],[tr,u.utf8,"UTF8"],
    [gr,u.git_identity,"Git"],[jr,u.exact_json,"JSON"]])verify(raw,pin,role);
  async function read(pin,role){const raw=await bootstrap(pin,role);verify(raw,pin,role);return raw;}
  const inputRaw=await read(packet.complete_review_input,"full source review input");
  const declared=JSON.parse(inputRaw),complete={schema:declared.schema,
    actual_original402_qualification:declared.actual_original402_qualification,complete_sources:{}};
  need(declared.actual_original402_qualification===null,"review cannot enter any actual branch");
  for(const [name,pin]of Object.entries(declared.complete_sources))
    complete.complete_sources[name]={raw:await read(pin,"review source "+name),pin};
  const reviewerRaw=await read(packet.complete_reviewer,"whole finite reviewer");
  const expectedReview=await read(packet.complete_expected_review,"whole expected SOURCE review");
  const reviewer=new Function(reviewerRaw+"\nreturn reviewOriginal35SourceContinuation;")();
  const review=reviewer(complete,U,T,git,J),reviewRaw=JSON.stringify(review,null,2)+"\n";
  need(reviewRaw===expectedReview&&review.status==="PASS_SOURCE_AND_MISSING_RECEIPT_HOLD_ONLY"&&
    review.active_source_branch_executed===false,"complete finite SOURCE result byte-identical");
  const correctionRaw=await read(packet.complete_review_correction,"entire review-only correction and original failure");
  const correction=JSON.parse(correctionRaw);
  need(correction.complete_after===reviewerRaw&&correction.production_source_changed===false&&
    correction.original_field==="remote_IO_during_failure"&&correction.original_numeric_value===0&&
    correction.original_value_type==="number","review failure preserves the actual numeric zero history");
  verify(correction.complete_before,correction.before,"whole failed reviewer");
  verify(correction.complete_after,correction.after,"whole corrected reviewer");
  let restored=correction.complete_before;
  for(const e of correction.complete_edits){
    need(equal(U.identity(restored),e.complete_input)&&
      restored.slice(e.character_offset,e.character_offset+e.before.length)===e.before,"review exact before span");
    restored=restored.slice(0,e.character_offset)+e.after+restored.slice(e.character_offset+e.before.length);
    need(equal(U.identity(restored),e.complete_output),"review exact intermediate identity");
  }
  need(restored===reviewerRaw,"entire review correction forward");
  for(const e of correction.complete_edits.slice().reverse()){
    need(restored.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"review exact inverse span");
    restored=restored.slice(0,e.character_offset)+e.before+restored.slice(e.character_offset+e.after.length);
  }
  need(restored===correction.complete_before,"entire failed reviewer exactly recovered");
  const loaderRaw=await read(packet.complete_preparation_loader,"complete public preparation entry");
  const fixedRaw=await read(packet.complete_preparation_input,"complete fixed preparation input");
  const expectedPreparation=await read(packet.complete_expected_preparation,"whole expected fresh pending preparation");
  need(loaderRaw===complete.complete_sources.loader.raw&&
    fixedRaw===complete.complete_sources["loader-input"].raw,"same public entry and fixed inputs");
  const loader=new Function(loaderRaw+"\nreturn prepareOriginal35ExecutionContinuation;")();
  const prepared=await loader(JSON.parse(fixedRaw),async sha=>{
    need(cache.has(sha),"all public loader inputs already read and verified from immutable Git");
    return cache.get(sha);
  },null);
  const preparedRaw=JSON.stringify(prepared,null,2)+"\n";
  need(preparedRaw===expectedPreparation&&prepared.original402_qualification===null&&
    prepared.complete_source_result.complete_active_files===null,
    "entire public null-entry result byte-identical with no active source output");
  return {schema:"heptatorch.main3908.original35.continuation-fresh-source-replay.v1",
    status:"PASS_COMPLETE_SOURCE_AND_NULL_RECEIPT_HOLD_REPLAY_ONLY",
    complete_source_review:review,complete_source_review_identity:U.identity(reviewRaw),
    complete_preparation:prepared,complete_preparation_identity:U.identity(preparedRaw),
    complete_review_failure_correction:packet.complete_review_correction,
    complete_read_identities:rows,unique_whole_blobs_read:cache.size,
    complete_unique_input_bytes:rows.reduce((n,r)=>n+r.bytes,0),
    source_generation_null_calls:2,actual_original402_qualification:null,
    active_source_files:null,actual_original402_success_fixture_created:false,
    active_source_branch_executed:false,Python_executed:false,native_executed:false,
    Torch_executed:false,archive_decoded:false,refs_changed:false,workflow_dispatched:false,
    external_IO:"Complete immutable Git raw reads supplied by the caller; no mutation callback exists."};
}
