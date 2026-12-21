"use strict";
async function replayUnified3960CompleteParentInverse(input,readRaw,capture) {
  if(typeof readRaw!=="function"||typeof capture!=="function")throw Error("complete SOURCE read and capture callbacks required");
  const rows=[];
  const blocked=new Set(input.forbidden_logical_GETs);
  async function initial(pin,role){
    if(blocked.has(pin.blob_sha))throw Error("logical aggregate GET refused: "+role);
    const raw=await readRaw(pin);if(typeof raw!=="string")throw Error("complete SOURCE string required: "+role);
    rows.push({ordinal:rows.length,role,pin:{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}});
    return raw;
  }
  const uraw=await initial(input.identity_factory,"identity factory");
  const graw=await initial(input.git_identity,"Git identity factory");
  const U=new Function(uraw)();
  const Git=new Function(graw+";return gitBlobSha;")();
  function identity(raw){const q=U.identity(raw);return {blob_sha:Git(raw,U),bytes:q.bytes,sha256:q.sha256};}
  function verify(raw,pin){const q=identity(raw);if(q.blob_sha!==pin.blob_sha||q.bytes!==pin.bytes||q.sha256!==pin.sha256)throw Error("whole SOURCE identity: "+pin.blob_sha);return q;}
  verify(uraw,input.identity_factory);verify(graw,input.git_identity);
  async function read(pin,role){const raw=await initial(pin,role);verify(raw,pin);return raw;}
  const source=await read(input.reviewer,"complete semantic-inverse reviewer");
  const fixed=JSON.parse(await read(input.fixed_input,"fixed semantic-inverse input"));
  const reviewer=new Function(source+";return createUnified3960CompleteParentInversePeer;")()(U,Git);
  const actual=await reviewer.review(fixed,p=>read(p,"review SOURCE callback"),capture);
  const actualIdentity=verify(actual,input.expected_complete_result);
  const manifest=JSON.parse(await read(input.expected_storage,"complete expected result storage manifest"));
  if(manifest.schema!=="heptatorch.unified3960.complete-parent-inverse-peer.complete-result-storage.v1"||
     manifest.logical_aggregate_created!==false||manifest.maximum_part_bytes!==750000||
     manifest.logical_output.blob_sha!==actualIdentity.blob_sha||
     manifest.logical_output.bytes!==actualIdentity.bytes||
     manifest.logical_output.sha256!==actualIdentity.sha256)throw Error("exact complete result storage schema and identity");
  let offset=0;const partChecks=[];
  for(let ordinal=0;ordinal<manifest.ordered_parts.length;ordinal++){
    const pin=manifest.ordered_parts[ordinal];
    if(pin.ordinal!==ordinal||pin.byte_offset!==offset||pin.character_offset!==offset||pin.bytes>750000||pin.bytes<1)throw Error("complete expected part order/range");
    const raw=await read(pin,"complete expected result part "+ordinal);
    if(raw.length!==pin.bytes||/[^\x00-\x7f]/.test(raw)||actual.slice(offset,offset+pin.bytes)!==raw)throw Error("complete expected result part differs");
    partChecks.push({ordinal,offset,bytes:pin.bytes,blob_sha:pin.blob_sha,sha256:pin.sha256,complete_byte_equal:true});
    offset+=pin.bytes;
  }
  if(offset!==actualIdentity.bytes||actual.length!==offset||manifest.ordered_parts.length!==18)throw Error("complete expected result EOF");
  const result={
    schema:"heptatorch.unified3960.complete-parent-inverse-peer.fresh-replay.v1",
    status:"PASS_COMPLETE_SOURCE_RESULT_BYTE_EQUAL",
    complete_actual_result:actualIdentity,
    expected_storage:input.expected_storage,
    complete_expected_parts:partChecks,
    complete_callback_reads:rows,
    complete_callback_count:rows.length,
    complete_callback_bytes:rows.reduce((n,p)=>n+p.pin.bytes,0),
    complete_result_captured_before_expected_comparison:true,
    expected_logical_aggregate_GET:false,
    actual_native:false,actual_CPython:false,actual_Torch:false,
    whole64_graph_reexecuted:false,refs_written:false,old_UNKNOWN_actual_reexecuted:false,
    scope:"Exact full SOURCE semantic result replay; expected13.44MB result compared in18 bounded pieces."
  };
  const final=JSON.stringify(result,null,2)+"\n";
  await capture("complete_fresh_replay_return",final);
  return final;
}
