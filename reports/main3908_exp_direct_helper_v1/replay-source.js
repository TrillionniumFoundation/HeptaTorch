async function replayExpSameImageHelperSource(fixedRaw, readRaw) {
 const fixed=JSON.parse(fixedRaw),seen=[];
 const read=async pin=>{
  const raw=await readRaw(pin);
  if(typeof raw!=="string")throw new Error("whole replay input unavailable "+pin.path);
  seen.push({pin,raw});
  return raw;
 };
 const helperRaw=await read(fixed.helper);
 const helper=JSON.parse(helperRaw),U=new Function(helper.identity_source)();
 const G=new Function("return ("+helper.git_blob_identity_source+");")();
 const exact=(raw,pin)=>{
  const id=U.identity(raw);
  if(id.bytes!==pin.bytes||id.sha256!==pin.sha256||G(raw,U)!==pin.blob_sha)throw new Error("whole replay identity "+pin.path);
 };
 exact(helperRaw,fixed.helper);
 const programRaw=await read(fixed.program);exact(programRaw,fixed.program);
 const inputRaw=await read(fixed.input);exact(inputRaw,fixed.input);
 const expected=await read(fixed.expected);exact(expected,fixed.expected);
 const map=new Map(JSON.parse(inputRaw).inputs.map(p=>[p.repository+":"+p.blob_sha,p]));
 const result=await new Function("return ("+programRaw+");")()(inputRaw,async pin=>{
  const prior=map.get(pin.repository+":"+pin.blob_sha);
  if(!prior||JSON.stringify(prior)!==JSON.stringify(pin))throw new Error("fixed source-only read");
  const raw=await readRaw(pin);exact(raw,pin);return raw;
 },U,G);
 const actual=JSON.stringify(result,null,2)+"\n";
 const entire_equal=actual===expected;
 return {schema:"heptatorch.exp.direct-helper-fresh-source-replay.v1",
  status:entire_equal?"PASS_FRESH_COMPLETE_SOURCE_RESULT_BYTES_EQUAL":"FAIL_COMPLETE_SOURCE_RESULT_DIFFERS",
  entire_result_bytes_equal:entire_equal,
  whole_result_identity:U.identity(actual),complete_source_result:result,
  complete_replay_input_roster:seen.map(r=>r.pin),
  source_reads:result.complete_read_roster.length,
  source_bytes:result.complete_read_roster.reduce((n,r)=>n+r.bytes,0),
  CPython_executed:false,native_executed:false,actual_image_read:false,actual_log_read:false,
  execution_started:false,overall:"HOLD"};
}
