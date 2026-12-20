async function replayActionsQueueDiagnosis(ready, readBlobRawString, U) {
  const rows=[], cache=new Map();
  async function read(p,label) {
    if(cache.has(p.blob)) return cache.get(p.blob);
    const raw=await readBlobRawString(p.blob);
    if(typeof raw!=="string" || JSON.stringify(U.identity(raw))!==JSON.stringify({bytes:p.bytes,sha256:p.sha256})) throw Error("whole immutable input: "+label);
    cache.set(p.blob,raw);
    return raw;
  }
  const input=JSON.parse(await read(ready.input,"complete input"));
  const source=await read(ready.analyzer,"analyzer");
  const expected=await read(ready.expected,"whole expected result");
  const rawByKey={};
  for(const row of input.complete_evidence) {
    rawByKey[row.key]=await read(row.pin,row.key);
    rows.push({key:row.key,blob:row.pin.blob,bytes:row.pin.bytes,sha256:row.pin.sha256});
  }
  const result=new Function(source+";return analyzeGitHubActionsQueue;")()(input,rawByKey,U);
  const raw=JSON.stringify(result,null,2)+"\n";
  if(raw!==expected) throw Error("entire queue diagnosis replay differs");
  return {schema:"heptatorch.actions.queue-diagnosis.replay.v1",status:"PASS_READ_ONLY_SOURCE_AND_METADATA_REPLAY",complete_read_roster:rows,
    complete_result_identity:U.identity(raw),complete_result_raw:raw,queue_mutations:0,logs_read:0,archives_read:0};
}