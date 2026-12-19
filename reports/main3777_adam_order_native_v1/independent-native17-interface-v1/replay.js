function replayAdamNative17Peer(packet,readBlobRawString) {
 return (async()=>{
  const log=[],cache=new Map();
  async function unverified(pin){const raw=await readBlobRawString(pin.blob_sha);if(typeof raw!=="string")throw new Error("complete raw Git blob required "+pin.blob_sha);return raw;}
  const idraw=await unverified(packet.identity),U=new Function(idraw)();
  function match(raw,pin){const v=U.identity(raw);if(v.bytes!==pin.bytes||v.sha256!==pin.sha256)throw new Error("whole bytes/SHA mismatch "+pin.blob_sha);return v;}
  match(idraw,packet.identity);cache.set(packet.identity.blob_sha,idraw);log.push({blob_sha:packet.identity.blob_sha,...match(idraw,packet.identity)});
  async function fetch(pin){if(cache.has(pin.blob_sha)){const raw=cache.get(pin.blob_sha);match(raw,pin);return raw;}const raw=await unverified(pin);const actual=match(raw,pin);cache.set(pin.blob_sha,raw);log.push({blob_sha:pin.blob_sha,...actual});return raw;}
  const input=JSON.parse(await fetch(packet.inputs)),deps={};
  if(JSON.stringify(input.complete_dependencies.identity)!==JSON.stringify(packet.identity))throw new Error("exact identity utility input");
  for(const[k,p]of Object.entries(input.complete_dependencies))if(k!=="identity")deps[k]=JSON.parse(await fetch(p));
  const stage1=deps.stage1,fix=deps.correction,received={};
  for(const row of input.complete_final_files)received[row.path]=await fetch(row);
  const correction_inputs={...fix.complete_old_changed_files,
    current_plan:stage1.complete_input.plan_files["complete-plan.json"],
    source_contract:stage1.complete_input.source_contract,
    producer:stage1.complete_input.preflight_files["tools/current_runtime/main3777_adam_order_source_v1/prepare.py"],
    parent_plan:cache.get(input.complete_dependencies.parent_plan.blob_sha),
    hosted_report:cache.get(input.complete_dependencies.hosted_report.blob_sha)};
  for(const[k,p]of Object.entries(input.complete_correction_input_pins))match(correction_inputs[k],p);
  const code=await fetch(packet.program),fn=new Function("return ("+code+");")();
  const result=fn({stage1,correction:fix,original_ready:deps.original_ready,original_roster:deps.original_roster,received_current_files:received,correction_inputs},U);
  const raw=JSON.stringify(result,null,2)+"\n",expected=await fetch(packet.expected_result);
  if(raw!==expected)throw new Error("entire independent source interface result not reproduced byte for byte");
  return{schema:"heptatorch.main3777-adam-order.independent-native17-peer-entire-replay.v1",status:"PASS_ENTIRE_FIXED_SOURCE_PEER_REPLAY",
   complete_result:result,complete_result_identity:U.identity(raw),entire_result_byte_equal:true,
   whole_source_blob_reads:log.length,complete_remote_whole_blob_readbacks:log,
   Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,ref_written:false,qualification:"HOLD"};
 })();
}