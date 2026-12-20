async function replayAutogradActualFailureRepairPeer(ready,readBlob,U) {
  const readRows=[];
  async function read(row,label) {
    const raw=await readBlob(row.blob_sha);
    if(typeof raw!=="string")throw new Error(label+": complete raw string required");
    const got=U.identity(raw);
    if(got.bytes!==row.bytes||got.sha256!==row.sha256)throw new Error(label+": whole bytes/SHA mismatch");
    readRows.push({label,blob_sha:row.blob_sha,identity:got});
    return raw;
  }
  if(ready.schema!=="heptatorch.public.autograd.failure-repair-independent-peer-ready.v1")
    throw new Error("unexpected peer Ready schema");
  const inputRaw=await read(ready.complete_input,"complete_input");
  const programRaw=await read(ready.complete_reviewer,"complete_reviewer");
  const expectedRaw=await read(ready.complete_result,"complete_result");
  const input=JSON.parse(inputRaw);
  const review=new Function(programRaw+";return reviewAutogradActualFailureRepair;")();
  const result=review(input,U),actualRaw=JSON.stringify(result,null,2)+"\n";
  if(actualRaw!==expectedRaw)throw new Error("complete independent SOURCE result differs");
  return {
    schema:"heptatorch.public.autograd.failure-repair-independent-peer-replay.v1",
    status:"PASS_FRESH_COMPLETE_SOURCE_PEER_REPLAY_ONLY",
    complete_read_roster:readRows,complete_result:result,
    expected_result_identity:U.identity(expectedRaw),actual_result_identity:U.identity(actualRaw),
    actual_CPython_executed:false,native_executed:false,Torch_executed:false,refs_written:false
  };
}