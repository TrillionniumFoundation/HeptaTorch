async function replayOriginal597Current64(packet,readWhole){
  if(packet.schema!=="heptatorch.original597.current64.fresh-replay-input.v1")throw Error("fixed current64 replay scope");
  const ledger=[];let U,G;
  const utilities=[];
  for(const name of ["identity","git"]){const pin=packet.utilities[name];if(!/^[0-9a-f]{40}$/.test(pin.blob_sha))throw Error("exact utility Git pin");utilities.push({name,pin,raw:await readWhole(pin)});}
  U=new Function(utilities[0].raw)();G=new Function(utilities[1].raw+";return gitBlobSha;")();
  function bind(raw,pin,role){
    if(typeof raw!=="string"||U.identity(raw).bytes!==pin.bytes||U.identity(raw).sha256!==pin.sha256||G(raw,U)!==pin.blob_sha)throw Error("complete replay input "+role);
    ledger.push({index:ledger.length,role,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});
    return raw;
  }
  for(const row of utilities)bind(row.raw,row.pin,"utility:"+row.name);
  const code=bind(await readWhole(packet.program),packet.program,"complete-source-review-program");
  const inputRaw=bind(await readWhole(packet.input),packet.input,"complete-fixed-input");
  const input=JSON.parse(inputRaw);
  if(JSON.stringify(input.utilities)!==JSON.stringify(packet.utilities))throw Error("same complete utility dependencies");
  const review=new Function(code+";return reviewOriginal597Current64;")();
  const actual=await review(input,async pin=>bind(await readWhole(pin),pin,"whole-source:"+ledger.length),U,G);
  const actualRaw=JSON.stringify(actual,null,2)+"\n";
  const expected=bind(await readWhole(packet.expected),packet.expected,"entire-expected-result");
  if(actualRaw!==expected)throw Object.assign(new Error("entire source result differs"),{complete_actual_result:actualRaw,complete_expected_identity:packet.expected});
  if(actual.status!=="PASS_COMPLETE_CURRENT64_ORIGINAL597_SOURCE_INTEGRATION_ONLY"||actual.check_count!==6144||actual.Python_executed!==false||actual.Torch_executed!==false||actual.native_executed!==false)throw Error("complete source scope and result");
  return {schema:"heptatorch.original597.current64.fresh-source-replay.v1",status:"PASS_FRESH_COMPLETE_CURRENT64_SOURCE_REPLAY_ONLY",
    entire_result_equal:true,complete_result:actual,complete_result_identity:U.identity(actualRaw),
    complete_callback_inputs:ledger,complete_callbacks:ledger.length,
    callback_bytes:ledger.reduce((n,p)=>n+p.bytes,0),
    original597_numeric_qualified:false,CPython_executed:false,Torch_executed:false,native_executed:false,archive_decoded:false,logical_aggregate_GET:false};
}
